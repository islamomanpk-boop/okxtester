"""Strict, read-only parsers for OKX public paper-market data messages.

This module does not connect to OKX, create orders, infer fills, or persist data.
Only confirmed 1m candles are exposed to downstream execution code.
"""
import math


CANDLE_CHANNEL = "candle1m"
MARK_PRICE_CHANNEL = "mark-price"
MINUTE_MS = 60_000


def _exchange_timestamp_ms(value, field="ts"):
    if isinstance(value, bool):
        raise ValueError(f"{field} must be an integer millisecond timestamp")
    if isinstance(value, int):
        timestamp = value
    elif isinstance(value, str) and value.isdigit():
        timestamp = int(value)
    else:
        raise ValueError(f"{field} must be an integer millisecond timestamp")
    if timestamp <= 0:
        raise ValueError(f"{field} must be positive")
    return timestamp


def _finite_number(value, field, *, positive=False, nonnegative=False):
    if isinstance(value, bool):
        raise ValueError(f"{field} must be numeric")
    try:
        number = float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{field} must be numeric") from exc
    if not math.isfinite(number):
        raise ValueError(f"{field} must be finite")
    if positive and number <= 0:
        raise ValueError(f"{field} must be positive")
    if nonnegative and number < 0:
        raise ValueError(f"{field} cannot be negative")
    return number


def _instrument_id(payload, expected_channel):
    if not isinstance(payload, dict):
        raise ValueError("WebSocket message must be an object")
    arg = payload.get("arg")
    if not isinstance(arg, dict) or arg.get("channel") != expected_channel:
        raise ValueError(f"Expected OKX {expected_channel} channel message")
    inst_id = arg.get("instId")
    if not isinstance(inst_id, str) or not inst_id.strip():
        raise ValueError("Message is missing arg.instId")
    return inst_id


def parse_confirmed_candle1m_message(payload):
    """Parse confirmed OKX candle1m rows; discard confirm=0 partial candles.

    Returned candle timestamps are candle-open Unix milliseconds, matching
    execution_engine's 1m bar contract. No forward-fill or gap repair occurs.
    """
    inst_id = _instrument_id(payload, CANDLE_CHANNEL)
    rows = payload.get("data")
    if not isinstance(rows, list):
        raise ValueError("Candle message data must be a list")

    parsed = []
    for row in rows:
        if not isinstance(row, (list, tuple)) or len(row) < 9:
            raise ValueError("OKX candle row must contain at least 9 fields")
        confirm = str(row[8])
        if confirm == "0":
            continue
        if confirm != "1":
            raise ValueError("Candle confirm must be '0' or '1'")

        timestamp = _exchange_timestamp_ms(row[0], "candle ts")
        open_price = _finite_number(row[1], "open", positive=True)
        high_price = _finite_number(row[2], "high", positive=True)
        low_price = _finite_number(row[3], "low", positive=True)
        close_price = _finite_number(row[4], "close", positive=True)
        volume = _finite_number(row[5], "volume", nonnegative=True)
        volume_currency = _finite_number(row[6], "volume_currency", nonnegative=True)
        volume_quote = _finite_number(row[7], "volume_quote", nonnegative=True)

        if timestamp % MINUTE_MS:
            raise ValueError("1m candle timestamp is not minute-aligned")
        if low_price > high_price:
            raise ValueError("Candle low exceeds high")
        if high_price < max(open_price, close_price):
            raise ValueError("Candle high is below open or close")
        if low_price > min(open_price, close_price):
            raise ValueError("Candle low is above open or close")

        parsed.append({
            "inst_id": inst_id,
            "ts": timestamp,
            "open": open_price,
            "high": high_price,
            "low": low_price,
            "close": close_price,
            "vol": volume,
            "vol_ccy": volume_currency,
            "vol_ccy_quote": volume_quote,
            "confirm": 1,
        })
    return parsed


class ConfirmedCandle1mStream:
    """Fail-closed continuity guard for confirmed 1m candles per instrument.

    A duplicate, out-of-order candle, or missing minute raises without
    advancing state. Recovery requires an external REST backfill/reconcile
    and a newly initialized stream; this class never invents missing bars.
    """

    def __init__(self):
        self._last_timestamp_by_instrument = {}

    def last_timestamp(self, inst_id):
        return self._last_timestamp_by_instrument.get(inst_id)

    def ingest(self, payload):
        candles = parse_confirmed_candle1m_message(payload)
        pending_last = dict(self._last_timestamp_by_instrument)
        previous_in_batch = {}

        for candle in candles:
            inst_id = candle["inst_id"]
            timestamp = candle["ts"]
            previous = previous_in_batch.get(
                inst_id, pending_last.get(inst_id)
            )
            if previous is not None:
                delta = timestamp - previous
                if delta == 0:
                    raise ValueError(f"Duplicate 1m candle for {inst_id}")
                if delta < 0:
                    raise ValueError(f"Out-of-order 1m candle for {inst_id}")
                if delta != MINUTE_MS:
                    raise ValueError(f"Missing 1m candle interval for {inst_id}")
            previous_in_batch[inst_id] = timestamp

        self._last_timestamp_by_instrument.update(previous_in_batch)
        return candles


def parse_mark_price_message(payload):
    """Return gateway-compatible mark quotes keyed by OKX instrument ID."""
    inst_id = _instrument_id(payload, MARK_PRICE_CHANNEL)
    rows = payload.get("data")
    if not isinstance(rows, list) or not rows:
        raise ValueError("Mark-price message data must be a non-empty list")

    quotes = {}
    for row in rows:
        if not isinstance(row, dict):
            raise ValueError("Mark-price row must be an object")
        price = _finite_number(row.get("markPx"), "markPx", positive=True)
        timestamp_ms = _exchange_timestamp_ms(row.get("ts"), "mark ts")
        quote = {"price": price, "timestamp": timestamp_ms / 1000.0}
        existing = quotes.get(inst_id)
        if existing is None or quote["timestamp"] > existing["timestamp"]:
            quotes[inst_id] = quote
    return quotes


TIMEFRAME_INTERVALS_MS = {
    "15m": 15 * 60_000,
    "4h": 4 * 60 * 60_000,
    "1d": 24 * 60 * 60_000,
}


class ConfirmedHigherTimeframeBuilder:
    """Build UTC-aligned 15m/4h/1d candles from confirmed contiguous 1m bars.

    A timeframe bucket is emitted only when every constituent 1m candle is
    present and the final constituent candle has closed. If the builder is
    first started mid-bucket, that partial bucket is discarded. No gaps are
    repaired and no partial higher-timeframe candle is exposed.
    """

    def __init__(self, timeframes=None):
        selected = tuple(timeframes or TIMEFRAME_INTERVALS_MS)
        if not selected or any(name not in TIMEFRAME_INTERVALS_MS for name in selected):
            raise ValueError("Unsupported or empty higher timeframe selection")
        self._intervals = {name: TIMEFRAME_INTERVALS_MS[name] for name in selected}
        self._state = {}
        self._last_timestamp = {}

    def ingest(self, candles):
        """Consume parsed confirmed 1m candle dictionaries and emit closed bars."""
        if not isinstance(candles, (list, tuple)):
            raise ValueError("candles must be a list or tuple")
        staged_state = {
            key: dict(value) for key, value in self._state.items()
        }
        staged_last = dict(self._last_timestamp)
        emitted = []

        for candle in candles:
            if not isinstance(candle, dict):
                raise ValueError("1m candle must be an object")
            inst_id = candle.get("inst_id")
            if not isinstance(inst_id, str) or not inst_id.strip():
                raise ValueError("1m candle is missing inst_id")
            ts = _exchange_timestamp_ms(candle.get("ts"), "candle ts")
            if ts % MINUTE_MS:
                raise ValueError("1m candle timestamp is not minute-aligned")
            if candle.get("confirm", 1) != 1:
                raise ValueError("Only confirmed 1m candles can be aggregated")

            previous = staged_last.get(inst_id)
            if previous is not None and ts - previous != MINUTE_MS:
                raise ValueError("Higher-timeframe input must be contiguous 1m candles")

            values = {
                field: _finite_number(candle.get(field), field, positive=True)
                for field in ("open", "high", "low", "close")
            }
            volume = _finite_number(candle.get("vol", 0), "volume", nonnegative=True)
            if values["low"] > values["high"]:
                raise ValueError("1m candle low exceeds high")
            if values["high"] < max(values["open"], values["close"]):
                raise ValueError("1m candle high is below open or close")
            if values["low"] > min(values["open"], values["close"]):
                raise ValueError("1m candle low is above open or close")

            for timeframe, interval in self._intervals.items():
                bucket_start = ts - (ts % interval)
                key = (inst_id, timeframe)
                state = staged_state.get(key)

                if state is None:
                    if ts != bucket_start:
                        continue
                    state = {
                        "ts": bucket_start,
                        "count": 0,
                        "open": values["open"],
                        "high": values["high"],
                        "low": values["low"],
                        "close": values["close"],
                        "vol": 0.0,
                    }
                elif state["ts"] != bucket_start:
                    # A prior bucket that did not reach its expected count is
                    # never emitted; start only at the next exact boundary.
                    if ts != bucket_start:
                        staged_state.pop(key, None)
                        continue
                    state = {
                        "ts": bucket_start,
                        "count": 0,
                        "open": values["open"],
                        "high": values["high"],
                        "low": values["low"],
                        "close": values["close"],
                        "vol": 0.0,
                    }

                if state["count"] == 0:
                    state["open"] = values["open"]
                state["high"] = max(state["high"], values["high"])
                state["low"] = min(state["low"], values["low"])
                state["close"] = values["close"]
                state["vol"] += volume
                state["count"] += 1

                expected = interval // MINUTE_MS
                if state["count"] == expected and ts + MINUTE_MS == bucket_start + interval:
                    emitted.append({
                        "inst_id": inst_id,
                        "timeframe": timeframe,
                        "ts": bucket_start,
                        "available_at": bucket_start + interval,
                        "open": state["open"],
                        "high": state["high"],
                        "low": state["low"],
                        "close": state["close"],
                        "vol": state["vol"],
                        "confirm": 1,
                    })
                    staged_state.pop(key, None)
                else:
                    staged_state[key] = state

            staged_last[inst_id] = ts

        self._state = staged_state
        self._last_timestamp = staged_last
        return emitted

    def last_timestamp(self, inst_id):
        """Return the last accepted 1m candle-open timestamp for an instrument."""
        return self._last_timestamp.get(inst_id)

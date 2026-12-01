"""Offline incremental strict-pivot detector with deterministic checkpoint/restore."""
from __future__ import annotations
from collections import deque
import hashlib
import json
import math

SCHEMA = "incremental-structure-checkpoint-v1"
INTERVALS = {14_400_000, 86_400_000}
ASSETS = {"BTC", "ETH", "SOL", "DOGE", "AVAX"}


def _canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def _number(value, name):
    try:
        out = float(value)
    except (TypeError, ValueError):
        raise ValueError(f"{name} must be numeric") from None
    if not math.isfinite(out):
        raise ValueError(f"{name} must be finite")
    return out


class IncrementalStructureState:
    """Two-left/two-right strict pivots; emits a state for every complete bar."""

    def __init__(self, asset, interval_ms):
        if asset not in ASSETS or interval_ms not in INTERVALS:
            raise ValueError("unsupported asset or interval")
        self.asset, self.interval_ms = asset, int(interval_ms)
        self.window = deque(maxlen=5)
        self.high_pivots, self.low_pivots = deque(maxlen=2), deque(maxlen=2)
        self.last_bar = self.last_output = None

    def _bar(self, raw):
        fields = {"bar_ts_ms", "available_ts_ms", "high", "low", "close"}
        if not isinstance(raw, dict) or not fields.issubset(raw):
            raise ValueError("bar missing required fields")
        ts, available = raw["bar_ts_ms"], raw["available_ts_ms"]
        if isinstance(ts, bool) or not isinstance(ts, int) or ts <= 0 or ts % self.interval_ms:
            raise ValueError("invalid bar timestamp")
        if isinstance(available, bool) or not isinstance(available, int) or available != ts + self.interval_ms:
            raise ValueError("invalid availability timestamp")
        high, low, close = (_number(raw[k], k) for k in ("high", "low", "close"))
        if low <= 0 or not low <= close <= high:
            raise ValueError("invalid OHLC geometry")
        return {"bar_ts_ms": ts, "available_ts_ms": available,
                "high": high, "low": low, "close": close}

    @staticmethod
    def _fields(pivots):
        if not pivots:
            return (None, None, None, None)
        if len(pivots) == 1:
            p = pivots[-1]
            return (None, p["ts"], None, p["confirmed_ts"])
        a, b = pivots[-2], pivots[-1]
        return (a["ts"], b["ts"], a["confirmed_ts"], b["confirmed_ts"])

    def _output(self, bar, gap):
        hp, lp = self._fields(self.high_pivots), self._fields(self.low_pivots)
        state = "INSUFFICIENT_STRUCTURE"
        if len(self.high_pivots) == 2 and len(self.low_pivots) == 2:
            h0, h1 = (p["value"] for p in self.high_pivots)
            l0, l1 = (p["value"] for p in self.low_pivots)
            if h1 > h0 and l1 > l0:
                state = "BULLISH_STRUCTURE"
            elif h1 < h0 and l1 < l0:
                state = "BEARISH_STRUCTURE"
            else:
                state = "NEUTRAL_STRUCTURE"
        return {
            "schema_version": SCHEMA, "asset": self.asset, "interval_ms": self.interval_ms,
            "bar_ts_ms": bar["bar_ts_ms"], "available_ts_ms": bar["available_ts_ms"],
            "structure_state": state, "observation_status": "GAP_RESET" if gap else "OK",
            "high_pivot_1_ts_ms": hp[0], "high_pivot_2_ts_ms": hp[1],
            "high_pivot_1_confirmed_ts_ms": hp[2], "high_pivot_2_confirmed_ts_ms": hp[3],
            "low_pivot_1_ts_ms": lp[0], "low_pivot_2_ts_ms": lp[1],
            "low_pivot_1_confirmed_ts_ms": lp[2], "low_pivot_2_confirmed_ts_ms": lp[3],
        }

    def observe(self, raw):
        bar = self._bar(raw)
        if self.last_bar is not None:
            last_ts = self.last_bar["bar_ts_ms"]
            if bar["bar_ts_ms"] == last_ts:
                if bar == self.last_bar:
                    return dict(self.last_output)
                raise ValueError("conflicting duplicate bar")
            if bar["bar_ts_ms"] < last_ts:
                raise ValueError("out-of-order bar")
        gap = self.last_bar is not None and bar["bar_ts_ms"] != self.last_bar["bar_ts_ms"] + self.interval_ms
        if gap:
            self.window.clear()
            self.high_pivots.clear()
            self.low_pivots.clear()
        self.window.append(bar)
        if len(self.window) == 5:
            w = list(self.window)
            candidate = w[2]
            if candidate["high"] > max(x["high"] for x in (w[0], w[1], w[3], w[4])):
                self.high_pivots.append({"ts": candidate["bar_ts_ms"],
                    "confirmed_ts": bar["available_ts_ms"], "value": candidate["high"]})
            if candidate["low"] < min(x["low"] for x in (w[0], w[1], w[3], w[4])):
                self.low_pivots.append({"ts": candidate["bar_ts_ms"],
                    "confirmed_ts": bar["available_ts_ms"], "value": candidate["low"]})
        out = self._output(bar, gap)
        self.last_bar, self.last_output = bar, dict(out)
        return out

    def checkpoint(self):
        payload = {"schema_version": SCHEMA, "asset": self.asset,
            "interval_ms": self.interval_ms, "window": list(self.window),
            "high_pivots": list(self.high_pivots), "low_pivots": list(self.low_pivots),
            "last_bar": self.last_bar, "last_output": self.last_output}
        return {**payload, "sha256": hashlib.sha256(_canonical(payload)).hexdigest()}

    @classmethod
    def restore(cls, checkpoint, expected_asset=None, expected_interval_ms=None):
        if not isinstance(checkpoint, dict):
            raise ValueError("checkpoint must be an object")
        payload = {k: v for k, v in checkpoint.items() if k != "sha256"}
        digest = hashlib.sha256(_canonical(payload)).hexdigest()
        if checkpoint.get("sha256") != digest:
            raise ValueError("checkpoint integrity hash mismatch")
        if payload.get("schema_version") != SCHEMA:
            raise ValueError("unsupported checkpoint schema")
        asset, interval = payload.get("asset"), payload.get("interval_ms")
        if expected_asset is not None and asset != expected_asset:
            raise ValueError("checkpoint asset mismatch")
        if expected_interval_ms is not None and interval != expected_interval_ms:
            raise ValueError("checkpoint interval mismatch")
        state = cls(asset, interval)
        window = payload.get("window")
        if not isinstance(window, list) or len(window) > 5:
            raise ValueError("invalid checkpoint window")
        normalized = [state._bar(x) for x in window]
        if any(normalized[i]["bar_ts_ms"] + interval != normalized[i+1]["bar_ts_ms"]
               for i in range(len(normalized)-1)):
            raise ValueError("checkpoint window is not contiguous")
        if payload.get("last_bar") != (normalized[-1] if normalized else None):
            raise ValueError("checkpoint last bar mismatch")
        state.window.extend(normalized)
        for key, target in (("high_pivots", state.high_pivots), ("low_pivots", state.low_pivots)):
            pivots = payload.get(key)
            if not isinstance(pivots, list) or len(pivots) > 2:
                raise ValueError("invalid checkpoint pivot history")
            for p in pivots:
                if not isinstance(p, dict) or set(p) != {"ts", "confirmed_ts", "value"}:
                    raise ValueError("invalid checkpoint pivot")
                if (isinstance(p["ts"], bool) or not isinstance(p["ts"], int)
                    or isinstance(p["confirmed_ts"], bool) or not isinstance(p["confirmed_ts"], int)
                    or p["confirmed_ts"] != p["ts"] + 3 * interval
                    or p["ts"] % interval):
                    raise ValueError("invalid checkpoint pivot timestamps")
                target.append({"ts": p["ts"], "confirmed_ts": p["confirmed_ts"],
                               "value": _number(p["value"], "pivot value")})
        last_output = payload.get("last_output")
        if normalized and (not isinstance(last_output, dict)
                           or last_output.get("bar_ts_ms") != normalized[-1]["bar_ts_ms"]):
            raise ValueError("checkpoint output mismatch")
        if not normalized and last_output is not None:
            raise ValueError("empty checkpoint contains output")
        state.last_bar = normalized[-1] if normalized else None
        state.last_output = dict(last_output) if last_output is not None else None
        return state

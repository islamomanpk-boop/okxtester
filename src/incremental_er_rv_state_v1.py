"""Prior-only incremental ER/RV state for frozen Phase 4/5 research definitions."""
from __future__ import annotations
from collections import deque
import hashlib
import json
import math

SCHEMA = "incremental-er-rv-checkpoint-v1"
BAR_MS = 14_400_000
ER_WINDOW = 24
RV_WINDOW = 24
RV_HISTORY = 540


def _canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def _finite(value, name):
    try:
        result = float(value)
    except (TypeError, ValueError):
        raise ValueError(f"{name} must be numeric") from None
    if not math.isfinite(result):
        raise ValueError(f"{name} must be finite")
    return result


def _linear_quantile(values, q):
    ordered = sorted(values)
    h = (len(ordered) - 1) * q
    lo, hi = math.floor(h), math.ceil(h)
    if lo == hi:
        return ordered[lo]
    return ordered[lo] + (ordered[hi] - ordered[lo]) * (h - lo)


class IncrementalERVState:
    """Computes ER(24), population RV(24), and prior-only linear Q75(540)."""

    def __init__(self, asset):
        if asset not in {"BTC", "ETH", "SOL", "DOGE", "AVAX"}:
            raise ValueError("unsupported asset")
        self.asset = asset
        self.closes = deque(maxlen=ER_WINDOW + 1)  # (bar_ts_ms, close)
        self.returns = deque(maxlen=RV_WINDOW)
        self.prior_rv = deque(maxlen=RV_HISTORY)
        self.last_bar = self.last_output = None

    def _bar(self, raw):
        required = {"bar_ts_ms", "available_ts_ms", "close"}
        if not isinstance(raw, dict) or not required.issubset(raw):
            raise ValueError("bar missing required fields")
        ts, available = raw["bar_ts_ms"], raw["available_ts_ms"]
        if isinstance(ts, bool) or not isinstance(ts, int) or ts <= 0 or ts % BAR_MS:
            raise ValueError("invalid 4H bar timestamp")
        if isinstance(available, bool) or not isinstance(available, int) or available != ts + BAR_MS:
            raise ValueError("invalid 4H availability timestamp")
        close = _finite(raw["close"], "close")
        if close <= 0:
            raise ValueError("close must be positive")
        return {"bar_ts_ms": ts, "available_ts_ms": available, "close": close}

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
        gap = self.last_bar is not None and bar["bar_ts_ms"] != self.last_bar["bar_ts_ms"] + BAR_MS
        if gap:
            self.closes.clear()
            self.returns.clear()
            self.prior_rv.clear()
        previous = self.closes[-1][1] if self.closes else None
        if previous is not None:
            self.returns.append(math.log(bar["close"] / previous))
        self.closes.append((bar["bar_ts_ms"], bar["close"]))

        er = rv = threshold = rank = displacement = None
        prior_count = len(self.prior_rv)
        if len(self.closes) == ER_WINDOW + 1:
            close_values = [x[1] for x in self.closes]
            denominator = math.fsum(abs(close_values[i] - close_values[i-1])
                                    for i in range(1, len(close_values)))
            er = 0.0 if denominator == 0 else abs(close_values[-1] - close_values[0]) / denominator
            displacement = (close_values[-1] / close_values[0] - 1.0) * 100.0
        if len(self.returns) == RV_WINDOW:
            mean = math.fsum(self.returns) / RV_WINDOW
            variance = math.fsum((x - mean) ** 2 for x in self.returns) / RV_WINDOW
            rv = math.sqrt(variance)
            if len(self.prior_rv) == RV_HISTORY:
                prior = list(self.prior_rv)
                threshold = _linear_quantile(prior, 0.75)
                rank = sum(x <= rv for x in prior) / RV_HISTORY * 100.0
        ready = er is not None and rv is not None and threshold is not None
        output = {
            "schema_version": SCHEMA, "asset": self.asset,
            "bar_ts_ms": bar["bar_ts_ms"], "available_ts_ms": bar["available_ts_ms"],
            "er": er, "rv": rv, "rv_threshold": threshold,
            "displacement_24bar_pct": displacement,
            "rv_percentile_rank": rank, "prior_rv_count": prior_count,
            "regime": "READY" if ready else "INSUFFICIENT_HISTORY",
            "observation_status": "GAP_RESET" if gap else "OK",
        }
        if rv is not None:
            self.prior_rv.append(rv)
        self.last_bar, self.last_output = bar, dict(output)
        return output

    def checkpoint(self):
        payload = {
            "schema_version": SCHEMA, "asset": self.asset,
            "closes": list(self.closes), "returns": list(self.returns),
            "prior_rv": list(self.prior_rv), "last_bar": self.last_bar,
            "last_output": self.last_output,
        }
        return {**payload, "sha256": hashlib.sha256(_canonical(payload)).hexdigest()}

    @classmethod
    def restore(cls, checkpoint, expected_asset=None):
        if not isinstance(checkpoint, dict):
            raise ValueError("checkpoint must be an object")
        payload = {k: v for k, v in checkpoint.items() if k != "sha256"}
        digest = hashlib.sha256(_canonical(payload)).hexdigest()
        if checkpoint.get("sha256") != digest:
            raise ValueError("checkpoint integrity hash mismatch")
        if payload.get("schema_version") != SCHEMA:
            raise ValueError("unsupported checkpoint schema")
        asset = payload.get("asset")
        if expected_asset is not None and asset != expected_asset:
            raise ValueError("checkpoint asset mismatch")
        state = cls(asset)
        closes, returns, prior = payload.get("closes"), payload.get("returns"), payload.get("prior_rv")
        if not isinstance(closes, list) or len(closes) > ER_WINDOW + 1:
            raise ValueError("invalid close history")
        if not isinstance(returns, list) or len(returns) > RV_WINDOW:
            raise ValueError("invalid return history")
        if not isinstance(prior, list) or len(prior) > RV_HISTORY:
            raise ValueError("invalid prior RV history")
        normalized_closes = []
        for item in closes:
            if not isinstance(item, (list, tuple)) or len(item) != 2:
                raise ValueError("invalid close checkpoint row")
            ts, close = item
            if isinstance(ts, bool) or not isinstance(ts, int) or ts % BAR_MS:
                raise ValueError("invalid close timestamp")
            normalized_closes.append((ts, _finite(close, "close")))
        if any(normalized_closes[i][0] + BAR_MS != normalized_closes[i+1][0]
               for i in range(len(normalized_closes)-1)):
            raise ValueError("close history is not contiguous")
        normalized_returns = [_finite(x, "return") for x in returns]
        normalized_prior = [_finite(x, "prior RV") for x in prior]
        if any(x < 0 for x in normalized_prior):
            raise ValueError("prior RV values must be non-negative")
        if len(normalized_returns) != max(0, len(normalized_closes) - 1):
            raise ValueError("return history does not match close history")
        if len(normalized_returns) > RV_WINDOW:
            raise ValueError("too many returns")
        if normalized_closes:
            last = {"bar_ts_ms": normalized_closes[-1][0],
                    "available_ts_ms": normalized_closes[-1][0] + BAR_MS,
                    "close": normalized_closes[-1][1]}
            if payload.get("last_bar") != last:
                raise ValueError("last bar does not match close history")
            if not isinstance(payload.get("last_output"), dict) or payload["last_output"].get("bar_ts_ms") != last["bar_ts_ms"]:
                raise ValueError("last output does not match close history")
        elif payload.get("last_bar") is not None or payload.get("last_output") is not None:
            raise ValueError("empty checkpoint contains a last bar")
        state.closes.extend(normalized_closes)
        state.returns.extend(normalized_returns)
        state.prior_rv.extend(normalized_prior)
        state.last_bar = payload.get("last_bar")
        state.last_output = dict(payload["last_output"]) if payload.get("last_output") is not None else None
        return state

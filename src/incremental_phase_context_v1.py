"""Versioned causal Phase 1/2/4/5 observation envelope with as-of daily context.

Phase 3 intentionally remains on its separately validated engine.
"""
from __future__ import annotations
import hashlib
import json
import re

from src.incremental_structure_state_v1 import IncrementalStructureState
from src.incremental_er_rv_state_v1 import IncrementalERVState, BAR_MS
from src.incremental_phase_labels_v1 import project_observation

DAY_MS = 86_400_000
SHA256_RE = re.compile(r"^[0-9a-f]{64}$")
SCHEMA = "incremental-phase-context-checkpoint-v1"


def _canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


class IncrementalPhaseContext:
    """Composes four frozen phase labels and point-in-time daily structure context."""

    def __init__(self, asset):
        self.asset = asset
        self.structure_4h = IncrementalStructureState(asset, BAR_MS)
        self.structure_1d = IncrementalStructureState(asset, DAY_MS)
        self.er_rv = IncrementalERVState(asset)
        self.last_daily_input = self.last_daily_output = None
        self.last_4h_input = self.last_4h_output = None

    def _source_bar(self, raw, interval, timeframe):
        required = {"bar_ts_ms", "available_ts_ms", "high", "low", "close", "source_manifest_hash"}
        if not isinstance(raw, dict) or not required.issubset(raw):
            raise ValueError(f"{timeframe} bar missing required fields")
        digest = raw["source_manifest_hash"]
        if not isinstance(digest, str) or not SHA256_RE.fullmatch(digest):
            raise ValueError(f"{timeframe} source manifest hash must be lowercase SHA-256")
        ts, available = raw["bar_ts_ms"], raw["available_ts_ms"]
        if isinstance(ts, bool) or not isinstance(ts, int) or ts <= 0 or ts % interval:
            raise ValueError(f"invalid {timeframe} bar timestamp")
        if isinstance(available, bool) or not isinstance(available, int) or available != ts + interval:
            raise ValueError(f"invalid {timeframe} availability timestamp")
        return {
            "bar_ts_ms": ts, "available_ts_ms": available,
            "high": raw["high"], "low": raw["low"], "close": raw["close"],
            "source_manifest_hash": digest,
        }

    def _observe_daily(self, raw):
        bar = self._source_bar(raw, DAY_MS, "1D")
        if self.last_daily_input is not None:
            previous = self.last_daily_input["bar_ts_ms"]
            if bar["bar_ts_ms"] == previous:
                if bar == self.last_daily_input:
                    return dict(self.last_daily_output)
                raise ValueError("conflicting duplicate 1D source bar")
            if bar["bar_ts_ms"] < previous:
                raise ValueError("out-of-order 1D source bar")
        out = self.structure_1d.observe(bar)
        out["source_manifest_hash"] = bar["source_manifest_hash"]
        self.last_daily_input = bar
        self.last_daily_output = dict(out)
        return out

    def _observe_4h(self, raw):
        bar = self._source_bar(raw, BAR_MS, "4H")
        if self.last_4h_input is not None:
            previous = self.last_4h_input["bar_ts_ms"]
            if bar["bar_ts_ms"] == previous:
                if bar == self.last_4h_input:
                    return dict(self.last_4h_output)
                raise ValueError("conflicting duplicate 4H source bar")
            if bar["bar_ts_ms"] < previous:
                raise ValueError("out-of-order 4H source bar")
        so = self.structure_4h.observe(bar)
        mo = self.er_rv.observe(bar)
        out = project_observation(so, mo)
        daily = self.last_daily_output
        if daily is not None and daily["available_ts_ms"] <= bar["available_ts_ms"]:
            out["daily_context"] = daily["structure_state"]
            out["daily_context_available_ts_ms"] = daily["available_ts_ms"]
            out["daily_source_manifest_hash"] = daily["source_manifest_hash"]
        else:
            out["daily_context"] = "INSUFFICIENT_STRUCTURE"
            out["daily_context_available_ts_ms"] = None
            out["daily_source_manifest_hash"] = None
        out["source_manifest_hash"] = bar["source_manifest_hash"]
        identity = {
            "asset": self.asset, "bar_ts_ms": bar["bar_ts_ms"],
            "available_ts_ms": bar["available_ts_ms"],
            "source_manifest_hash": bar["source_manifest_hash"],
        }
        out["observation_id"] = hashlib.sha256(_canonical(identity)).hexdigest()
        self.last_4h_input = bar
        self.last_4h_output = dict(out)
        return out

    def observe_bundle(self, four_hour_bar, daily_bar=None):
        """Process a matching daily close before 4H when availability timestamps tie."""
        four = self._source_bar(four_hour_bar, BAR_MS, "4H")
        daily = self._source_bar(daily_bar, DAY_MS, "1D") if daily_bar is not None else None
        daily_out = None
        if daily is not None and daily["available_ts_ms"] <= four["available_ts_ms"]:
            daily_out = self._observe_daily(daily)
            four_out = self._observe_4h(four)
        else:
            four_out = self._observe_4h(four)
            if daily is not None:
                daily_out = self._observe_daily(daily)
        return {"four_hour": four_out, "daily": daily_out}

    def checkpoint(self):
        payload = {
            "schema_version": SCHEMA, "asset": self.asset,
            "structure_4h": self.structure_4h.checkpoint(),
            "structure_1d": self.structure_1d.checkpoint(),
            "er_rv": self.er_rv.checkpoint(),
            "last_daily_input": self.last_daily_input,
            "last_daily_output": self.last_daily_output,
            "last_4h_input": self.last_4h_input,
            "last_4h_output": self.last_4h_output,
        }
        return {**payload, "sha256": hashlib.sha256(_canonical(payload)).hexdigest()}

    @classmethod
    def restore(cls, checkpoint, expected_asset=None):
        if not isinstance(checkpoint, dict):
            raise ValueError("checkpoint must be an object")
        payload = {k: v for k, v in checkpoint.items() if k != "sha256"}
        digest = hashlib.sha256(_canonical(payload)).hexdigest()
        if checkpoint.get("sha256") != digest:
            raise ValueError("combined checkpoint integrity hash mismatch")
        if payload.get("schema_version") != SCHEMA:
            raise ValueError("unsupported combined checkpoint schema")
        asset = payload.get("asset")
        if expected_asset is not None and asset != expected_asset:
            raise ValueError("combined checkpoint asset mismatch")
        state = cls(asset)
        state.structure_4h = IncrementalStructureState.restore(
            payload["structure_4h"], expected_asset=asset, expected_interval_ms=BAR_MS)
        state.structure_1d = IncrementalStructureState.restore(
            payload["structure_1d"], expected_asset=asset, expected_interval_ms=DAY_MS)
        state.er_rv = IncrementalERVState.restore(payload["er_rv"], expected_asset=asset)
        for name in ("last_daily_input", "last_daily_output", "last_4h_input", "last_4h_output"):
            setattr(state, name, payload.get(name))
        if state.last_4h_input is not None:
            state.last_4h_input = state._source_bar(state.last_4h_input, BAR_MS, "4H")
            if state.last_4h_output is None or state.last_4h_output.get("bar_ts_ms") != state.last_4h_input["bar_ts_ms"]:
                raise ValueError("combined 4H output/cursor mismatch")
        if state.last_daily_input is not None:
            state.last_daily_input = state._source_bar(state.last_daily_input, DAY_MS, "1D")
            if state.last_daily_output is None or state.last_daily_output.get("bar_ts_ms") != state.last_daily_input["bar_ts_ms"]:
                raise ValueError("combined daily output/cursor mismatch")
        return state

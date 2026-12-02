"""Single-canonical-stream adapter for the accepted Phase 3 candidate engine.

The unified aggregator owns minute-to-timeframe aggregation. The Phase 3
engine's legacy candle aggregator is deliberately kept pristine and unused.
This module is offline/read-only research plumbing; it starts no collector and
creates no orders, fills, PnL, or paper observation.
"""
from __future__ import annotations

import hashlib
from typing import Any

from src.paper_evidence_ledger_v1 import canonical_bytes
from src.phase3_candle_aggregator_v1 import CandleAggregationError
from src.phase3_prospective_candidate_engine_v1 import (
    CandidateEngineError,
    Phase3ProspectiveCandidateEngine,
)
from src.unified_candle_aggregator_v1 import UnifiedCandleAggregator

SCHEMA_VERSION = "PHASE3_UNIFIED_SHARED_STREAM_ADAPTER_V1"
FOUR_HOURS_MS = 4 * 60 * 60_000
FIFTEEN_MIN_MS = 15 * 60_000


def _sha256(payload: bytes) -> str:
    return hashlib.sha256(payload).hexdigest()


def _phase3_15m_manifest(open_ts: int, ids: list[str], hashes: list[str]) -> str:
    if len(ids) != 15 or len(hashes) != 15:
        raise ValueError("Phase 3 15m provenance requires exactly 15 minute events")
    return _sha256(canonical_bytes({
        "schema": "PHASE3_15M_SOURCE_MANIFEST_V1",
        "bar_open_ts_ms": open_ts,
        "source_event_ids": ids,
        "source_event_hashes": hashes,
    }))


def _phase3_4h_bar(unified_bar: dict) -> dict:
    if unified_bar.get("timeframe") != "4h" or unified_bar.get("complete") is not True:
        raise ValueError("a complete unified 4h bar is required")
    ids = unified_bar.get("source_minute_event_ids")
    hashes = unified_bar.get("source_minute_event_hashes")
    if not isinstance(ids, list) or len(ids) != 240 or not isinstance(hashes, list) or len(hashes) != 240:
        raise ValueError("unified 4h bar must retain exactly 240 minute IDs and hashes")
    manifests = []
    for offset in range(0, 240, 15):
        manifests.append(_phase3_15m_manifest(
            unified_bar["bar_open_ts_ms"] + (offset // 15) * FIFTEEN_MIN_MS,
            ids[offset:offset + 15],
            hashes[offset:offset + 15],
        ))
    source_manifest = _sha256(canonical_bytes({
        "schema": "PHASE3_4H_SOURCE_MANIFEST_V1",
        "four_hour_open_ts_ms": unified_bar["bar_open_ts_ms"],
        "source_15m_manifest_ids": manifests,
        "source_minute_event_count": 240,
    }))
    return {
        "ts": unified_bar["available_ts_ms"],
        "open": unified_bar["open"],
        "high": unified_bar["high"],
        "low": unified_bar["low"],
        "close": unified_bar["close"],
        "vol": unified_bar["vol"],
        "component_15m_count": 16,
        "source_minute_event_count": 240,
        "source_15m_bar_count": 16,
        "source_15m_bar_manifest_ids": manifests,
        "source_minute_event_manifest_sha256": source_manifest,
    }


class Phase3UnifiedSharedStreamAdapter:
    """One asset's Phase 3 engine driven by one canonical unified aggregator."""

    def __init__(self, engine: Phase3ProspectiveCandidateEngine):
        if not isinstance(engine, Phase3ProspectiveCandidateEngine):
            raise TypeError("a Phase3ProspectiveCandidateEngine is required")
        if engine.candle_aggregator.last_minute_open_ms is not None:
            raise ValueError("Phase 3 legacy candle aggregator must be pristine")
        legacy = engine.candle_aggregator.checkpoint()
        if legacy.get("minute_rows") or legacy.get("bars_15m"):
            raise ValueError("Phase 3 legacy candle aggregator contains partial state")
        self.asset = engine.asset
        self.source_manifest_id = engine.source_manifest_id
        self.engine = engine
        self.aggregator = UnifiedCandleAggregator(self.asset)
        self.last_received_at_utc: str | None = None
        self.last_ledger_sequence: int | None = None
        self.last_ledger_event_id: str | None = None
        self.last_ledger_event_hash: str | None = None
        self.last_completed_bars: dict | None = None

    def process_record(
        self, record: dict, *, source_ledger_path: str | None = None
    ) -> list[dict]:
        if not isinstance(record, dict):
            raise CandidateEngineError("shared-stream record must be an object")
        if record.get("received_at_utc") is None:
            raise CandidateEngineError("shared-stream receipt timestamp is required")
        received = record["received_at_utc"]
        if self.last_received_at_utc is not None and received < self.last_received_at_utc:
            raise CandidateEngineError("shared-stream receipt time moved backwards")
        sequence = record.get("sequence")
        if sequence is None and self.last_ledger_sequence is not None:
            raise CandidateEngineError("shared-stream ledger sequence is missing after cursor initialization")
        if sequence is not None:
            if isinstance(sequence, bool) or not isinstance(sequence, int) or sequence < 1:
                raise CandidateEngineError("shared-stream ledger sequence is invalid")
            if self.last_ledger_sequence is not None and sequence <= self.last_ledger_sequence:
                raise CandidateEngineError("shared-stream ledger sequence did not advance")
        event_id = record.get("event_id")
        event_hash = record.get("event_hash")
        if not isinstance(event_id, str) or not event_id:
            raise CandidateEngineError("shared-stream source ledger event ID is required")
        if not isinstance(event_hash, str) or len(event_hash) != 64 or any(
            ch not in "0123456789abcdef" for ch in event_hash
        ):
            raise CandidateEngineError("shared-stream source ledger event hash is invalid")
        result = self.aggregator.observe_record(record)
        output = self.engine._resolve_pending(
            int(result["minute_open_ts_ms"]), record, received
        )
        bars = result["completed_bars"]
        self.last_completed_bars = bars
        bar15 = bars["15m"]
        if bar15 is not None:
            phase3_15m = {
                "ts": bar15["bar_open_ts_ms"],
                "open": bar15["open"], "high": bar15["high"],
                "low": bar15["low"], "close": bar15["close"],
                "vol": bar15["vol"],
                "available_at_ts_ms": bar15["available_ts_ms"],
                "component_minute_count": 15,
                "source_minute_event_ids": list(bar15["source_minute_event_ids"]),
                "source_minute_event_hashes": list(bar15["source_minute_event_hashes"]),
                "source_minute_event_count": 15,
                "source_minute_event_manifest_sha256": _phase3_15m_manifest(
                    bar15["bar_open_ts_ms"],
                    list(bar15["source_minute_event_ids"]),
                    list(bar15["source_minute_event_hashes"]),
                ),
            }
            bar4 = bars["4h"]
            phase3_4h = None if bar4 is None else _phase3_4h_bar(bar4)
            output.extend(self.engine._process_15m_bar(
                phase3_15m, phase3_4h, received, source_ledger_path
            ))
        self.engine.last_received_at_utc = received
        self.last_received_at_utc = received
        self.last_ledger_sequence = sequence
        self.last_ledger_event_id = event_id
        self.last_ledger_event_hash = event_hash
        return output

    def checkpoint(self) -> dict:
        engine_state = self.engine.checkpoint()
        legacy = engine_state["candle_aggregator"]
        if (legacy.get("last_minute_open_ms") is not None
                or legacy.get("minute_rows") or legacy.get("bars_15m")):
            raise ValueError("legacy Phase 3 aggregator advanced on shared-stream route")
        payload = {
            "schema_version": SCHEMA_VERSION,
            "asset": self.asset,
            "source_manifest_id": self.source_manifest_id,
            "unified_aggregator": self.aggregator.checkpoint(),
            "phase3_engine": engine_state,
            "last_received_at_utc": self.last_received_at_utc,
            "last_ledger_sequence": self.last_ledger_sequence,
            "last_ledger_event_id": self.last_ledger_event_id,
            "last_ledger_event_hash": self.last_ledger_event_hash,
        }
        payload["checkpoint_sha256"] = _sha256(canonical_bytes(payload))
        return payload

    @classmethod
    def restore(cls, payload: dict) -> "Phase3UnifiedSharedStreamAdapter":
        if not isinstance(payload, dict) or payload.get("schema_version") != SCHEMA_VERSION:
            raise ValueError("unsupported Phase 3 shared-stream adapter checkpoint")
        supplied = payload.get("checkpoint_sha256")
        unhashed = dict(payload)
        unhashed.pop("checkpoint_sha256", None)
        if supplied != _sha256(canonical_bytes(unhashed)):
            raise ValueError("shared-stream adapter checkpoint integrity mismatch")
        engine = Phase3ProspectiveCandidateEngine.restore(payload["phase3_engine"])
        obj = cls(engine)
        if (payload.get("asset") != engine.asset
                or payload.get("source_manifest_id") != engine.source_manifest_id):
            raise ValueError("shared-stream adapter/engine identity mismatch")
        obj.aggregator = UnifiedCandleAggregator.restore(payload["unified_aggregator"])
        if obj.aggregator.asset != obj.asset:
            raise ValueError("shared-stream unified aggregator asset mismatch")
        obj.last_received_at_utc = payload.get("last_received_at_utc")
        obj.last_ledger_sequence = payload.get("last_ledger_sequence")
        obj.last_ledger_event_id = payload.get("last_ledger_event_id")
        obj.last_ledger_event_hash = payload.get("last_ledger_event_hash")
        if obj.last_ledger_sequence is not None and (
            isinstance(obj.last_ledger_sequence, bool)
            or not isinstance(obj.last_ledger_sequence, int)
            or obj.last_ledger_sequence < 1
        ):
            raise ValueError("shared-stream ledger sequence checkpoint is invalid")
        if obj.last_ledger_event_id is not None and (
            not isinstance(obj.last_ledger_event_id, str) or not obj.last_ledger_event_id
        ):
            raise ValueError("shared-stream ledger event ID checkpoint is invalid")
        if obj.last_ledger_event_hash is not None and (
            not isinstance(obj.last_ledger_event_hash, str)
            or len(obj.last_ledger_event_hash) != 64
            or any(ch not in "0123456789abcdef" for ch in obj.last_ledger_event_hash)
        ):
            raise ValueError("shared-stream ledger event hash checkpoint is invalid")
        if (obj.last_ledger_event_id is None) != (obj.last_ledger_event_hash is None):
            raise ValueError("shared-stream ledger event identity checkpoint is incomplete")
        if obj.last_ledger_sequence is not None and (
            obj.last_ledger_event_id is None or obj.last_ledger_event_hash is None
        ):
            raise ValueError("shared-stream sequenced ledger cursor checkpoint is incomplete")
        if engine.last_received_at_utc != obj.last_received_at_utc:
            raise ValueError("shared-stream receipt checkpoint mismatch")
        return obj

"""Five-asset portfolio wrapper for the Phase 3 unified shared stream.

This is deterministic offline orchestration only. It accepts already-verified
ledger records and never opens sockets or creates execution artifacts.
"""
from __future__ import annotations

import hashlib

from src.paper_evidence_ledger_v1 import canonical_bytes
from src.phase3_prospective_candidate_engine_v1 import (
    CandidateEngineError,
    Phase3ProspectiveCandidateEngine,
)
from src.phase3_range_context_v1 import ASSETS
from src.phase3_unified_shared_stream_adapter_v1 import (
    Phase3UnifiedSharedStreamAdapter,
)

SCHEMA_VERSION = "PHASE3_UNIFIED_SHARED_STREAM_PORTFOLIO_ADAPTER_V1"


def _sha256(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


class Phase3UnifiedSharedStreamPortfolioAdapter:
    """Route five instruments through independent adapters over one stream contract."""

    def __init__(self, engines: dict[str, Phase3ProspectiveCandidateEngine]):
        if not isinstance(engines, dict) or set(engines) != set(ASSETS):
            raise ValueError("exactly the five frozen Phase 3 engines are required")
        manifests = set()
        adapters = {}
        for asset in ASSETS:
            engine = engines[asset]
            if not isinstance(engine, Phase3ProspectiveCandidateEngine):
                raise TypeError(f"{asset}: a Phase 3 candidate engine is required")
            if engine.asset != asset:
                raise ValueError(f"{asset}: engine asset identity mismatch")
            manifests.add(engine.source_manifest_id)
            adapters[asset] = Phase3UnifiedSharedStreamAdapter(engine)
        if len(manifests) != 1:
            raise ValueError("all five Phase 3 engines must share one source manifest")
        self.source_manifest_id = manifests.pop()
        self.adapters = adapters

    def process_record(
        self, record: dict, *, source_ledger_path: str | None = None
    ) -> list[dict]:
        if not isinstance(record, dict):
            raise CandidateEngineError("portfolio shared-stream record must be an object")
        instrument = record.get("instrument")
        if not isinstance(instrument, str):
            raise CandidateEngineError("portfolio shared-stream instrument is required")
        asset = instrument.split("-", 1)[0]
        if asset not in self.adapters or instrument != f"{asset}-USDT-SWAP":
            raise CandidateEngineError("portfolio received an instrument outside the frozen universe")
        return self.adapters[asset].process_record(
            record, source_ledger_path=source_ledger_path
        )

    def finalize_pending(self, *, observed_through_utc: str) -> list[dict]:
        output: list[dict] = []
        for asset in ASSETS:
            output.extend(self.adapters[asset].engine.finalize_pending(
                observed_through_utc=observed_through_utc
            ))
        return output

    @property
    def pending_candidate_count(self) -> int:
        return sum(
            len(adapter.engine.pending_candidates)
            for adapter in self.adapters.values()
        )

    def checkpoint(self) -> dict:
        payload = {
            "schema_version": SCHEMA_VERSION,
            "assets": list(ASSETS),
            "source_manifest_id": self.source_manifest_id,
            "adapters": {
                asset: self.adapters[asset].checkpoint() for asset in ASSETS
            },
        }
        payload["checkpoint_sha256"] = _sha256(canonical_bytes(payload))
        return payload

    @classmethod
    def restore(cls, payload: dict) -> "Phase3UnifiedSharedStreamPortfolioAdapter":
        if not isinstance(payload, dict) or payload.get("schema_version") != SCHEMA_VERSION:
            raise ValueError("unsupported shared-stream portfolio checkpoint")
        supplied = payload.get("checkpoint_sha256")
        unhashed = dict(payload)
        unhashed.pop("checkpoint_sha256", None)
        if supplied != _sha256(canonical_bytes(unhashed)):
            raise ValueError("shared-stream portfolio checkpoint integrity mismatch")
        if (payload.get("assets") != list(ASSETS)
                or not isinstance(payload.get("adapters"), dict)
                or set(payload["adapters"]) != set(ASSETS)):
            raise ValueError("shared-stream portfolio checkpoint asset set mismatch")
        adapters = {
            asset: Phase3UnifiedSharedStreamAdapter.restore(
                payload["adapters"][asset]
            )
            for asset in ASSETS
        }
        obj = cls.__new__(cls)
        obj.adapters = adapters
        obj.source_manifest_id = payload.get("source_manifest_id")
        if any(
            adapter.source_manifest_id != obj.source_manifest_id
            or adapter.asset != asset
            for asset, adapter in adapters.items()
        ):
            raise ValueError("restored shared-stream portfolio identity mismatch")
        return obj

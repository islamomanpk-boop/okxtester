"""Prospective Phase 3 candidate lifecycle engine (observation only).

Consumes verified 1m candle-ledger records and emits deterministic candidate
ledger events. It never creates orders, fills, PnL, or live exchange requests.
"""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from research.phase3_g0_05_candidate_contract_v1 import rejection_physical_identity
from src.expanding_prior_threshold_v1 import ExpandingPriorThresholdState
from src.phase3_breakout_failure_observer_v1 import (
    BreakoutContinuationObserver,
    FailedBreakoutObserver,
)
from src.phase3_candidate_event_adapter_v1 import (
    _cohort_from_context,
    attach_first_minute_source_provenance,
    attach_observation_bar_provenance,
    build_breakout_candidate_event,
    build_failed_breakout_candidate_event,
    build_rejection_candidate_event,
    resolve_first_minute_candidate,
)
from src.phase3_candle_aggregator_v1 import Phase3CandleAggregator
from src.phase3_range_context_v1 import (
    ASSETS, Phase3RangeContextBuilder, verify_threshold_seed,
)
from src.phase3_rejection_boundary_state_v1 import RejectionBoundarySnapshotState

ENGINE_SCHEMA_VERSION = "PHASE3_PROSPECTIVE_CANDIDATE_ENGINE_V1"


class CandidateEngineError(RuntimeError):
    """Fail-closed prospective candidate engine error."""


def _timestamp_ms_to_utc(value: int) -> str:
    return datetime.fromtimestamp(
        int(value) / 1000, tz=timezone.utc
    ).isoformat(timespec="milliseconds").replace("+00:00", "Z")


def _utc_to_timestamp_ms(value: str) -> int:
    if not isinstance(value, str):
        raise CandidateEngineError("received_at_utc must be an ISO-8601 string")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise CandidateEngineError("received_at_utc is invalid") from exc
    if parsed.tzinfo is None:
        raise CandidateEngineError("received_at_utc must include a timezone")
    return int(parsed.timestamp() * 1000)


class Phase3ProspectiveCandidateEngine:
    """One-asset deterministic candidate lifecycle observer."""

    def __init__(
        self,
        asset: str,
        threshold_state: ExpandingPriorThresholdState,
        source_manifest_id: str,
        source_file_paths: list[str],
    ):
        if asset not in ASSETS:
            raise ValueError("asset is outside the frozen five-asset universe")
        self.asset = asset
        self.source_manifest_id = source_manifest_id
        self.source_file_paths = list(source_file_paths)
        self.candle_aggregator = Phase3CandleAggregator(asset)
        self.range_context_builder = Phase3RangeContextBuilder(
            asset, threshold_state, source_manifest_id, source_file_paths
        )
        self.breakout_observer = BreakoutContinuationObserver(asset)
        self.failed_breakout_observer = FailedBreakoutObserver(asset)
        self.current_context_wrapper: dict | None = None
        self.active_rejection_context: dict | None = None
        self.active_rejection_states: dict[str, RejectionBoundarySnapshotState] = {}
        self.pending_candidates: dict[str, dict] = {}
        self.breakout_candidates: dict[str, dict] = {}
        self.seen_candidate_ids: set[str] = set()
        self.last_received_at_utc: str | None = None

    def _ledger_event(
        self, candidate: dict, event_type: str, received_at_utc: str
    ) -> dict:
        if event_type == "candidate_source_observed":
            event_id = candidate["candidate_source_observed_event_id"]
            event_time = candidate.get("signal_available_at_ts_ms")
            if event_time is None:
                event_time = candidate["event_observed_at_ts_ms"]
        elif event_type == "candidate_available":
            event_id = candidate["candidate_available_event_id"]
            # Availability is observed when the exact first 1m bar is confirmed.
            # Its event ID is keyed to this observation timestamp, not signal close.
            event_time = candidate["event_observed_at_ts_ms"]
        elif event_type == "candidate_disposition":
            event_id = candidate["candidate_disposition_event_id"]
            event_time = candidate["event_observed_at_ts_ms"]
        else:
            raise CandidateEngineError(f"unsupported candidate ledger event type: {event_type}")
        return {
            "event_type": event_type,
            "event_id": event_id,
            "event_time_utc": _timestamp_ms_to_utc(event_time),
            "received_at_utc": received_at_utc,
            "instrument": candidate["instrument_id"],
            "payload": candidate,
        }

    def _emit_candidate(
        self,
        candidate: dict,
        received_at_utc: str,
        *,
        observation_bar: dict,
        source_ledger_path: str | None,
    ) -> list[dict]:
        candidate = attach_observation_bar_provenance(
            candidate, observation_bar, source_ledger_path=source_ledger_path
        )
        candidate_id = candidate["candidate_id"]
        if candidate_id in self.seen_candidate_ids:
            return []
        self.seen_candidate_ids.add(candidate_id)
        output = [
            self._ledger_event(candidate, "candidate_source_observed", received_at_utc)
        ]
        state = candidate["candidate_state"]
        if state == "PENDING_FIRST_MINUTE":
            self.pending_candidates[candidate_id] = candidate
        elif state == "ELIGIBLE":
            output.append(self._ledger_event(candidate, "candidate_available", received_at_utc))
            if candidate["family"] == "BREAKOUT_CONTINUATION":
                self._register_failed_breakout_source(candidate)
        else:
            output.append(self._ledger_event(candidate, "candidate_disposition", received_at_utc))
        return output

    def _register_failed_breakout_source(self, candidate: dict) -> None:
        if candidate.get("family") != "BREAKOUT_CONTINUATION":
            return
        candidate_id = candidate["candidate_id"]
        self.breakout_candidates[candidate_id] = candidate
        source = {
            "candidate_id": candidate["candidate_id"],
            "source_event_id": candidate["source_event_id"],
            "family": candidate["family"],
            "candidate_rule_version": candidate["candidate_rule_version"],
            "candidate_status": candidate["candidate_status"],
            "asset": candidate["asset"],
            "boundary_side": candidate["boundary_side"],
            "side": candidate["side"],
            "signal_candle_open_ts_ms": candidate["signal_candle_open_ts_ms"],
            "signal_candle_close_ts_ms": candidate["signal_candle_close_ts_ms"],
            "signal_available_at_ts_ms": candidate["signal_available_at_ts_ms"],
            "frozen_upper_boundary": candidate["frozen_upper_boundary"],
            "frozen_lower_boundary": candidate["frozen_lower_boundary"],
            "repeated_signal_group_id": candidate["repeated_signal_group_id"],
        }
        existing = self.failed_breakout_observer.sources.get(candidate_id)
        if existing is None:
            self.failed_breakout_observer.add_source_breakout(source)
        elif existing.get("source_event_id") != source["source_event_id"]:
            raise CandidateEngineError("restored failed-breakout source conflicts with candidate ledger")

    def _resolve_pending(
        self, minute_ts: int, record: dict, received_at_utc: str
    ) -> list[dict]:
        output: list[dict] = []
        observed_at = _utc_to_timestamp_ms(received_at_utc)
        for candidate_id, candidate in list(self.pending_candidates.items()):
            expected = int(candidate["first_eligible_minute_open_ts_ms"])
            if minute_ts < expected:
                continue
            status = "PRESENT" if minute_ts == expected else "MISSING"
            updated = resolve_first_minute_candidate(
                candidate, status=status, observed_at_ts_ms=observed_at
            )
            updated = attach_first_minute_source_provenance(
                updated, record, status=status
            )
            self.pending_candidates.pop(candidate_id)
            if updated["candidate_state"] == "ELIGIBLE":
                output.append(self._ledger_event(
                    updated, "candidate_available", received_at_utc
                ))
                if updated["family"] == "BREAKOUT_CONTINUATION":
                    self._register_failed_breakout_source(updated)
            else:
                output.append(self._ledger_event(
                    updated, "candidate_disposition", received_at_utc
                ))
        return output

    def _new_rejection_states(self, context: dict | None) -> dict[str, RejectionBoundarySnapshotState]:
        if context is None:
            return {}
        label, _, _, _ = _cohort_from_context(context)
        if label not in {"STRICT_P25", "BROAD_ONLY"}:
            return {}
        common = {
            "asset": self.asset,
            "snapshot_index": int(context["snapshot_index"]),
            "snapshot_available_at_ts_ms": int(context["snapshot_ms"]),
            "snapshot_next_available_ts_ms": int(context["snapshot_next_available_ts_ms"]),
            "upper": float(context["upper"]),
            "lower": float(context["lower"]),
            "first_bar_suppressed": True,
        }
        states = {
            "BROAD_P40": RejectionBoundarySnapshotState(
                definition="broad", **common
            )
        }
        if label == "STRICT_P25":
            states["STRICT_P25"] = RejectionBoundarySnapshotState(
                definition="strict", **common
            )
        return states

    def _process_15m_bar(
        self,
        bar: dict,
        completed_4h_bar: dict | None,
        received_at_utc: str,
        source_ledger_path: str | None,
    ) -> list[dict]:
        output: list[dict] = []

        # Existing failed-breakout sources see this bar before any breakout
        # detected on the same bar is allowed to become a source.
        for result in self.failed_breakout_observer.observe(bar):
            source_id = result["source_breakout_candidate_id"]
            source = self.breakout_candidates.get(source_id)
            if source is None:
                raise CandidateEngineError("failed-breakout result has no immutable source candidate")
            candidate = build_failed_breakout_candidate_event(source, result)
            output.extend(self._emit_candidate(
                candidate, received_at_utc, observation_bar=bar,
                source_ledger_path=source_ledger_path,
            ))

        # The just-completed 15m bar belongs to the old 4H snapshot. Process
        # it before installing a new snapshot at this same close timestamp.
        context = self.active_rejection_context
        if context is not None:
            start = int(context["snapshot_ms"])
            end = int(context["snapshot_next_available_ts_ms"])
            bar_open = int(bar["ts"])
            if start <= bar_open < end:
                grouped: dict[str, list[dict]] = {}
                for state in self.active_rejection_states.values():
                    for row in state.observe_bar(bar):
                        identity = rejection_physical_identity(row)
                        grouped.setdefault(identity, []).append(row)
                for rows in grouped.values():
                    candidate = build_rejection_candidate_event(rows, context)
                    output.extend(self._emit_candidate(
                        candidate, received_at_utc, observation_bar=bar,
                        source_ledger_path=source_ledger_path,
                    ))
            elif bar_open >= end:
                self.active_rejection_states = {}
                self.active_rejection_context = None

        if completed_4h_bar is not None:
            wrapper = self.range_context_builder.observe_4h_bar(completed_4h_bar)
            self.current_context_wrapper = wrapper
            self.active_rejection_context = (
                wrapper.get("rejection_context") if wrapper else None
            )
            self.active_rejection_states = self._new_rejection_states(
                self.active_rejection_context
            )

        breakout_context = (
            self.current_context_wrapper.get("breakout_context")
            if self.current_context_wrapper else None
        )
        if breakout_context is not None:
            available = int(bar["available_at_ts_ms"])
            if (int(breakout_context["snapshot_ms"]) <= available
                    < int(breakout_context["snapshot_next_available_ts_ms"])):
                for raw_event in self.breakout_observer.observe(bar, breakout_context):
                    candidate = build_breakout_candidate_event(raw_event)
                    output.extend(self._emit_candidate(
                        candidate, received_at_utc, observation_bar=bar,
                        source_ledger_path=source_ledger_path,
                    ))
        return output

    def process_record(
        self, record: dict, *, source_ledger_path: str | None = None
    ) -> list[dict]:
        """Consume one verified 1m ledger row and emit zero or more candidate events."""
        aggregation = self.candle_aggregator.observe_record(record)
        received_at_utc = record["received_at_utc"]
        output = self._resolve_pending(
            int(aggregation["minute_ts"]), record, received_at_utc
        )
        bar = aggregation["completed_15m_bar"]
        if bar is not None:
            output.extend(self._process_15m_bar(
                bar, aggregation["completed_4h_bar"],
                received_at_utc, source_ledger_path,
            ))
        self.last_received_at_utc = received_at_utc
        return output

    def finalize_pending(
        self, *, observed_through_utc: str
    ) -> list[dict]:
        """Censor candidates whose exact first minute never arrived before source end."""
        output: list[dict] = []
        observed_at = _utc_to_timestamp_ms(observed_through_utc)
        for candidate_id, candidate in list(self.pending_candidates.items()):
            updated = resolve_first_minute_candidate(
                candidate, status="SOURCE_END", observed_at_ts_ms=observed_at
            )
            updated["censoring_reason"] = "SOURCE_END_BEFORE_FIRST_ELIGIBLE_MINUTE"
            self.pending_candidates.pop(candidate_id)
            output.append(self._ledger_event(
                updated, "candidate_disposition", observed_through_utc
            ))
        return output

    def checkpoint(self) -> dict:
        return {
            "schema_version": ENGINE_SCHEMA_VERSION,
            "asset": self.asset,
            "source_manifest_id": self.source_manifest_id,
            "source_file_paths": list(self.source_file_paths),
            "candle_aggregator": self.candle_aggregator.checkpoint(),
            "range_context_builder": self.range_context_builder.checkpoint(),
            "breakout_observer": self.breakout_observer.checkpoint(),
            "failed_breakout_observer": self.failed_breakout_observer.checkpoint(),
            "current_context_wrapper": self.current_context_wrapper,
            "active_rejection_context": self.active_rejection_context,
            "active_rejection_states": {
                key: state.to_dict() for key, state in self.active_rejection_states.items()
            },
            "pending_candidates": self.pending_candidates,
            "breakout_candidates": self.breakout_candidates,
            "seen_candidate_ids": sorted(self.seen_candidate_ids),
            "last_received_at_utc": self.last_received_at_utc,
        }

    @classmethod
    def restore(cls, payload: dict) -> "Phase3ProspectiveCandidateEngine":
        if not isinstance(payload, dict) or payload.get("schema_version") != ENGINE_SCHEMA_VERSION:
            raise ValueError("unsupported prospective candidate engine checkpoint")
        obj = cls.__new__(cls)
        obj.asset = payload["asset"]
        if obj.asset not in ASSETS:
            raise ValueError("checkpoint asset is outside the frozen universe")
        obj.source_manifest_id = payload["source_manifest_id"]
        obj.source_file_paths = list(payload["source_file_paths"])
        obj.candle_aggregator = Phase3CandleAggregator.restore(payload["candle_aggregator"])
        obj.range_context_builder = Phase3RangeContextBuilder.restore(payload["range_context_builder"])
        obj.breakout_observer = BreakoutContinuationObserver.restore(payload["breakout_observer"])
        obj.failed_breakout_observer = FailedBreakoutObserver.restore(payload["failed_breakout_observer"])
        if (obj.candle_aggregator.asset != obj.asset
                or obj.range_context_builder.asset != obj.asset
                or obj.breakout_observer.asset != obj.asset
                or obj.failed_breakout_observer.asset != obj.asset
                or obj.range_context_builder.source_manifest_id != obj.source_manifest_id):
            raise ValueError("engine checkpoint component identity mismatch")
        obj.current_context_wrapper = payload.get("current_context_wrapper")
        obj.active_rejection_context = payload.get("active_rejection_context")
        obj.active_rejection_states = {
            key: RejectionBoundarySnapshotState.from_dict(value)
            for key, value in payload.get("active_rejection_states", {}).items()
        }
        obj.pending_candidates = dict(payload.get("pending_candidates") or {})
        obj.breakout_candidates = dict(payload.get("breakout_candidates") or {})
        obj.seen_candidate_ids = set(payload.get("seen_candidate_ids") or [])
        obj.last_received_at_utc = payload.get("last_received_at_utc")
        if set(obj.pending_candidates) & set(obj.breakout_candidates):
            raise ValueError("checkpoint candidate cannot be both pending and an eligible breakout source")
        return obj



PORTFOLIO_SCHEMA_VERSION = "PHASE3_PROSPECTIVE_CANDIDATE_PORTFOLIO_V1"


class Phase3ProspectiveCandidatePortfolio:
    """Five-asset wrapper around the per-asset causal candidate engines."""

    def __init__(
        self,
        threshold_seed: dict,
        source_file_paths_by_asset: dict[str, list[str]],
    ):
        states = verify_threshold_seed(threshold_seed)
        self.source_manifest_id = threshold_seed["source_manifest_id"]
        if set(source_file_paths_by_asset) != set(ASSETS):
            raise ValueError("source file paths must be supplied for all five frozen assets")
        self.engines = {
            asset: Phase3ProspectiveCandidateEngine(
                asset, states[asset], self.source_manifest_id,
                source_file_paths_by_asset[asset],
            )
            for asset in ASSETS
        }

    def process_record(
        self, record: dict, *, source_ledger_path: str | None = None
    ) -> list[dict]:
        instrument = record.get("instrument")
        asset = instrument.split("-", 1)[0] if isinstance(instrument, str) else None
        if asset not in self.engines or instrument != f"{asset}-USDT-SWAP":
            raise CandidateEngineError("portfolio received an instrument outside the frozen universe")
        return self.engines[asset].process_record(
            record, source_ledger_path=source_ledger_path
        )

    def finalize_pending(self, *, observed_through_utc: str) -> list[dict]:
        output: list[dict] = []
        for asset in ASSETS:
            output.extend(self.engines[asset].finalize_pending(
                observed_through_utc=observed_through_utc
            ))
        return output

    def last_processed_minute_ms(self, asset: str) -> int | None:
        if asset not in self.engines:
            raise ValueError("unknown portfolio asset")
        return self.engines[asset].candle_aggregator.last_minute_open_ms

    @property
    def pending_candidate_count(self) -> int:
        return sum(len(engine.pending_candidates) for engine in self.engines.values())

    def checkpoint(self) -> dict:
        return {
            "schema_version": PORTFOLIO_SCHEMA_VERSION,
            "source_manifest_id": self.source_manifest_id,
            "assets": list(ASSETS),
            "engines": {
                asset: engine.checkpoint() for asset, engine in self.engines.items()
            },
        }

    @classmethod
    def restore(
        cls,
        payload: dict,
        threshold_seed: dict,
    ) -> "Phase3ProspectiveCandidatePortfolio":
        states = verify_threshold_seed(threshold_seed)
        if (not isinstance(payload, dict)
                or payload.get("schema_version") != PORTFOLIO_SCHEMA_VERSION
                or payload.get("source_manifest_id") != threshold_seed.get("source_manifest_id")
                or payload.get("assets") != list(ASSETS)
                or set(payload.get("engines", {})) != set(ASSETS)):
            raise ValueError("prospective portfolio checkpoint/threshold seed mismatch")
        obj = cls.__new__(cls)
        obj.source_manifest_id = threshold_seed["source_manifest_id"]
        obj.engines = {
            asset: Phase3ProspectiveCandidateEngine.restore(payload["engines"][asset])
            for asset in ASSETS
        }
        for asset in ASSETS:
            engine = obj.engines[asset]
            if (engine.asset != asset
                    or engine.source_manifest_id != obj.source_manifest_id
                    or engine.range_context_builder.threshold_state.asset != states[asset].asset):
                raise ValueError("restored portfolio engine identity mismatch")
        return obj

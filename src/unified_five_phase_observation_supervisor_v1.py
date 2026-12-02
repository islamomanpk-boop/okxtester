"""Offline five-phase dispatcher over the Phase 3 canonical shared stream.

Each confirmed 1M ledger record is aggregated once by the Phase 3 shared-stream
adapter. Completed 4H/1D bars are then delivered to the Phase 1/2/4/5 context.
No sockets, ledger writes, order intents, fills, PnL or paper runtime are used.
"""
from __future__ import annotations

from src.incremental_phase_context_v1 import IncrementalPhaseContext
from src.phase3_range_context_v1 import ASSETS
from src.phase3_unified_shared_stream_adapter_v1 import (
    Phase3UnifiedSharedStreamAdapter,
)
from src.phase3_unified_shared_stream_portfolio_adapter_v1 import (
    Phase3UnifiedSharedStreamPortfolioAdapter,
)
from src.unified_five_phase_atomic_checkpoint_v1 import (
    create_checkpoint,
    validate_checkpoint,
)
from src.unified_five_phase_observation_envelope_v1 import (
    adapt_five_phase_events,
)


class FivePhaseSupervisorError(ValueError):
    """Invalid five-phase route dispatch or state transition."""


def _phase_context_bar(bar):
    return {
        "bar_ts_ms": int(bar["bar_open_ts_ms"]),
        "available_ts_ms": int(bar["available_ts_ms"]),
        "high": float(bar["high"]),
        "low": float(bar["low"]),
        "close": float(bar["close"]),
        "source_manifest_hash": str(bar["source_manifest_sha256"]),
    }


class UnifiedFivePhaseObservationSupervisor:
    """One-asset-state-per-route offline supervisor for the frozen five assets."""

    def __init__(
        self,
        phase3_portfolio: Phase3UnifiedSharedStreamPortfolioAdapter,
        phase_contexts: dict[str, IncrementalPhaseContext],
    ):
        if not isinstance(phase3_portfolio, Phase3UnifiedSharedStreamPortfolioAdapter):
            raise TypeError("five-asset Phase 3 shared-stream portfolio is required")
        if not isinstance(phase_contexts, dict) or set(phase_contexts) != set(ASSETS):
            raise ValueError("exactly five Phase 1/2/4/5 contexts are required")
        for asset in ASSETS:
            context = phase_contexts[asset]
            if not isinstance(context, IncrementalPhaseContext) or context.asset != asset:
                raise ValueError(f"{asset}: incremental phase context identity mismatch")
            adapter = phase3_portfolio.adapters[asset]
            if adapter.asset != asset:
                raise ValueError(f"{asset}: Phase 3 shared-stream adapter identity mismatch")
        self.phase3_portfolio = phase3_portfolio
        self.phase_contexts = dict(phase_contexts)

    def process_record(self, record: dict, *, source_ledger_path: str | None = None) -> list[dict]:
        """Dispatch one confirmed market-candle ledger row and return normalized events."""
        if not isinstance(record, dict) or record.get("event_type") != "market_candle":
            raise FivePhaseSupervisorError("supervisor accepts market_candle ledger rows only")
        instrument = record.get("instrument")
        if not isinstance(instrument, str):
            raise FivePhaseSupervisorError("market candle instrument is required")
        asset = instrument.split("-", 1)[0]
        if asset not in ASSETS or instrument != f"{asset}-USDT-SWAP":
            raise FivePhaseSupervisorError("market candle is outside the frozen five-asset universe")

        adapter = self.phase3_portfolio.adapters[asset]
        context = self.phase_contexts[asset]
        adapter_before = adapter.checkpoint()
        context_before = context.checkpoint()
        try:
            phase3_events = self.phase3_portfolio.process_record(
                record, source_ledger_path=source_ledger_path
            )
            completed = adapter.last_completed_bars or {}
            four_raw = completed.get("4h")
            daily_raw = completed.get("1d")
            if daily_raw is not None and four_raw is None:
                raise FivePhaseSupervisorError(
                    f"{asset}: completed 1D bar has no simultaneous completed 4H bar"
                )
            phase_states = []
            if four_raw is not None:
                bundle = context.observe_bundle(
                    _phase_context_bar(four_raw),
                    _phase_context_bar(daily_raw) if daily_raw is not None else None,
                )
                phase_states.append(bundle["four_hour"])
            return adapt_five_phase_events(
                phase_state_observations=phase_states,
                phase3_candidate_events=phase3_events,
            )
        except Exception:
            # Roll back both routes for this asset if any downstream mapping fails.
            self.phase3_portfolio.adapters[asset] = (
                Phase3UnifiedSharedStreamAdapter.restore(adapter_before)
            )
            self.phase_contexts[asset] = IncrementalPhaseContext.restore(
                context_before, expected_asset=asset
            )
            raise

    def checkpoint(
        self, *, generation: int, ledger_cursor: dict,
        previous_checkpoint: dict | None = None,
    ) -> dict:
        return create_checkpoint(
            generation=generation,
            source_manifest_id=self.phase3_portfolio.source_manifest_id,
            ledger_cursor=ledger_cursor,
            phase3_portfolio_checkpoint=self.phase3_portfolio.checkpoint(),
            phase_context_checkpoints={
                asset: self.phase_contexts[asset].checkpoint() for asset in ASSETS
            },
            previous_checkpoint=previous_checkpoint,
        )

    @classmethod
    def restore(cls, checkpoint: dict) -> "UnifiedFivePhaseObservationSupervisor":
        validated = validate_checkpoint(checkpoint)
        portfolio = Phase3UnifiedSharedStreamPortfolioAdapter.restore(
            validated["phase3_portfolio_checkpoint"]
        )
        contexts = {
            asset: IncrementalPhaseContext.restore(
                validated["phase_context_checkpoints"][asset],
                expected_asset=asset,
            )
            for asset in ASSETS
        }
        return cls(portfolio, contexts)

import copy
import unittest

from src.unified_five_phase_observation_envelope_v1 import (
    SCHEMA_VERSION,
    ObservationEnvelopeError,
    adapt_five_phase_events,
    adapt_phase3_candidate_event,
    adapt_phase_state_observation,
)


def phase_state(asset="BTC", opened=1_782_000_000_000):
    return {
        "asset": asset,
        "bar_ts_ms": opened,
        "available_ts_ms": opened + 14_400_000,
        "source_manifest_hash": "a" * 64,
        "observation_id": "b" * 64,
        "structure_state": "BULLISH_STRUCTURE",
        "phase1_label": "BULLISH_STRUCTURE",
        "phase2_label": "NOT_BEARISH_STRUCTURE",
        "phase4_label": "NOT_CHOPPY_HIGH_VOL",
        "phase5_label": "UPWARD_EXPANSION",
        "daily_context": "NEUTRAL_STRUCTURE",
        "daily_context_available_ts_ms": opened + 14_400_000,
        "daily_source_manifest_hash": "c" * 64,
        "er": 0.61,
        "rv": 0.012,
        "rv_threshold": 0.009,
        "rv_percentile_rank": 0.82,
        "displacement_24bar_pct": 0.034,
        "prior_rv_count": 540,
        "observation_status": "OK",
    }


def phase3_candidate(event_type="candidate_source_observed", asset="BTC"):
    candidate = {
        "asset": asset,
        "instrument_id": f"{asset}-USDT-SWAP",
        "candidate_id": "candidate-001",
        "source_event_id": "source-event-001",
        "family": "BREAKOUT_CONTINUATION",
        "candidate_state": "PENDING_FIRST_MINUTE",
        "observation_15m_source_minute_event_manifest_sha256": "d" * 64,
        "execution_mode": "NONE",
    }
    return {
        "event_type": event_type,
        "event_id": "e" * 64,
        "event_time_utc": "2026-06-01T04:15:00.000Z",
        "received_at_utc": "2026-06-01T04:16:05.000Z",
        "instrument": f"{asset}-USDT-SWAP",
        "payload": candidate,
    }


class UnifiedFivePhaseObservationEnvelopeTests(unittest.TestCase):
    def test_phase_state_snapshot_preserves_all_four_labels_and_provenance(self):
        source = phase_state()
        before = copy.deepcopy(source)
        event = adapt_phase_state_observation(source)
        self.assertEqual(source, before)
        self.assertEqual(event["schema_version"], SCHEMA_VERSION)
        self.assertEqual(event["event_kind"], "PHASE_STATE_SNAPSHOT")
        self.assertEqual(event["phase_routes"], ["PHASE1", "PHASE2", "PHASE4", "PHASE5"])
        self.assertEqual(event["payload"]["phase_labels"]["PHASE1"], "BULLISH_STRUCTURE")
        self.assertEqual(event["payload"]["phase_labels"]["PHASE2"], "NOT_BEARISH_STRUCTURE")
        self.assertEqual(event["payload"]["phase_labels"]["PHASE4"], "NOT_CHOPPY_HIGH_VOL")
        self.assertEqual(event["payload"]["phase_labels"]["PHASE5"], "UPWARD_EXPANSION")
        self.assertEqual(event["payload"]["source_manifest_hash"], "a" * 64)
        self.assertFalse(event["payload"]["candidate_created"])
        self.assertFalse(event["payload"]["orders_created"])
        self.assertFalse(event["payload"]["fills_created"])
        self.assertFalse(event["payload"]["pnl_created"])
        self.assertEqual(len(event["event_id"]), 64)
        self.assertEqual(len(event["event_sha256"]), 64)

    def test_phase3_lifecycle_keeps_candidate_family_and_original_payload(self):
        source = phase3_candidate()
        before = copy.deepcopy(source)
        event = adapt_phase3_candidate_event(source)
        self.assertEqual(source, before)
        self.assertEqual(event["event_kind"], "PHASE3_CANDIDATE_LIFECYCLE")
        self.assertEqual(event["phase_routes"], ["PHASE3"])
        self.assertEqual(event["payload"]["family"], "BREAKOUT_CONTINUATION")
        self.assertEqual(event["payload"]["source_candidate_id"], "candidate-001")
        self.assertEqual(
            event["payload"]["original_candidate_payload"], source["payload"]
        )
        self.assertFalse(event["payload"]["orders_created"])
        self.assertFalse(event["payload"]["fills_created"])
        self.assertFalse(event["payload"]["pnl_created"])

    def test_deterministic_sort_and_identity_across_five_asset_routes(self):
        states = [phase_state(asset, 1_782_000_000_000) for asset in ("BTC", "ETH", "SOL", "DOGE", "AVAX")]
        candidates = [
            phase3_candidate("candidate_available", "ETH"),
            phase3_candidate("candidate_source_observed", "BTC"),
        ]
        first = adapt_five_phase_events(
            phase_state_observations=states, phase3_candidate_events=candidates
        )
        second = adapt_five_phase_events(
            phase_state_observations=list(reversed(states)),
            phase3_candidate_events=list(reversed(candidates)),
        )
        self.assertEqual(first, second)
        self.assertEqual(len({row["event_id"] for row in first}), len(first))
        self.assertEqual({row["asset"] for row in first}, {"BTC", "ETH", "SOL", "DOGE", "AVAX"})

    def test_invalid_asset_timestamp_manifest_and_label_fail_closed(self):
        for mutate in (
            lambda x: x.update(asset="LINK"),
            lambda x: x.update(bar_ts_ms=True),
            lambda x: x.update(source_manifest_hash="not-a-hash"),
            lambda x: x.update(phase5_label=None),
        ):
            item = phase_state()
            mutate(item)
            with self.subTest(item=item), self.assertRaises(ObservationEnvelopeError):
                adapt_phase_state_observation(item)

    def test_phase3_invalid_instrument_family_or_execution_mode_fails_closed(self):
        for mutate in (
            lambda x: x.update(instrument="ETH-USDT-SWAP"),
            lambda x: x["payload"].update(family="UNKNOWN"),
            lambda x: x["payload"].update(execution_mode="LIVE"),
        ):
            item = phase3_candidate()
            mutate(item)
            with self.subTest(item=item), self.assertRaises(ObservationEnvelopeError):
                adapt_phase3_candidate_event(item)

    def test_phase3_missing_exact_source_manifest_rejected(self):
        source = phase3_candidate()
        source["payload"].pop("observation_15m_source_minute_event_manifest_sha256")
        with self.assertRaises(ObservationEnvelopeError):
            adapt_phase3_candidate_event(source)

    def test_duplicate_unified_event_identity_rejected(self):
        source = phase_state()
        with self.assertRaises(ObservationEnvelopeError):
            adapt_five_phase_events(phase_state_observations=[source, source])


if __name__ == "__main__":
    unittest.main()

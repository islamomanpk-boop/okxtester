import unittest

import pandas as pd

from research.sideways_boundary_events_historical_v1 import process_snapshot
from src.phase3_rejection_boundary_state_v1 import (
    FIFTEEN_MIN_MS,
    RejectionBoundarySnapshotState,
    rejection_physical_identity,
)

SNAPSHOT = 1_800_000_000_000
NEXT = SNAPSHOT + 4 * 60 * 60 * 1000


def bar(offset, open_, high, low, close):
    return {
        "ts": SNAPSHOT + offset * FIFTEEN_MIN_MS,
        "open": open_,
        "high": high,
        "low": low,
        "close": close,
    }


def state():
    return RejectionBoundarySnapshotState(
        "BTC", "broad", 10, SNAPSHOT, NEXT, 110.0, 100.0, True
    )


class RejectionBoundaryStateTests(unittest.TestCase):
    def test_upper_and_lower_rejections_are_independent(self):
        s = state()
        emitted = s.observe_bar(bar(1, 105, 110, 100, 105))
        self.assertEqual({x["direction"] for x in emitted}, {"upper", "lower"})
        self.assertEqual(len({rejection_physical_identity(x) for x in emitted}), 2)

    def test_touch_and_rejection_thresholds_are_inclusive_as_specified(self):
        s = state()
        emitted = s.observe_bar(bar(1, 109, 109.0, 104, 108.9))
        self.assertEqual(len(emitted), 1)
        self.assertEqual(emitted[0]["direction"], "upper")
        self.assertEqual(emitted[0]["first_strong_rejection_ts_ms"], SNAPSHOT + FIFTEEN_MIN_MS)

    def test_first_rejection_is_emitted_only_once_per_boundary_test(self):
        s = state()
        first = s.observe_bar(bar(1, 109.5, 109.5, 105, 109.2))
        second = s.observe_bar(bar(2, 109.4, 109.4, 105, 108.5))
        self.assertEqual(first, [])
        self.assertEqual(len(second), 1)
        self.assertEqual(second[0]["test_start_ts_ms"], SNAPSHOT + FIFTEEN_MIN_MS)
        self.assertEqual(s.observe_bar(bar(3, 109.5, 109.5, 105, 108.0)), [])

    def test_separation_closes_test_and_does_not_start_next_test(self):
        s = state()
        s.observe_bar(bar(1, 109.5, 109.5, 105, 109.2))
        s.observe_bar(bar(2, 107.5, 108.0, 105, 107.9))
        closed = s.finalize()
        upper = [x for x in closed if x["direction"] == "upper"]
        self.assertEqual(len(upper), 1)
        self.assertEqual(upper[0]["closure_reason"], "separated")
        self.assertEqual(upper[0]["test_rank"], 1)

    def test_gap_closes_active_tests_and_resets_segment_and_rank(self):
        s = state()
        s.observe_bar(bar(1, 109.5, 109.5, 105, 109.2))
        emitted = s.observe_bar(bar(3, 109.5, 109.5, 105, 108.5))
        self.assertEqual(len(emitted), 1)
        self.assertEqual(emitted[0]["segment_id"], 2)
        self.assertEqual(emitted[0]["test_rank"], 1)
        self.assertEqual(s.gap_count, 1)
        closed = s.finalize()
        old = [x for x in closed if x["test_start_ts_ms"] == SNAPSHOT + FIFTEEN_MIN_MS]
        self.assertEqual(len(old), 1)
        self.assertEqual(old[0]["closure_reason"], "15m_gap")

    def test_checkpoint_restart_is_identical_and_does_not_duplicate_rejection(self):
        bars = [
            bar(1, 109.5, 109.5, 105, 109.2),
            bar(2, 109.4, 109.4, 105, 108.5),
            bar(3, 107.5, 108.0, 105, 107.9),
            bar(4, 109.5, 109.5, 105, 108.5),
        ]
        uninterrupted = state()
        all_emitted = []
        for item in bars:
            all_emitted.extend(uninterrupted.observe_bar(item))
        all_closed = uninterrupted.finalize()

        restarted = state()
        split_emitted = []
        split_emitted.extend(restarted.observe_bar(bars[0]))
        restored = RejectionBoundarySnapshotState.from_dict(restarted.to_dict())
        for item in bars[1:]:
            split_emitted.extend(restored.observe_bar(item))
        split_closed = restored.finalize()
        self.assertEqual(split_emitted, all_emitted)
        self.assertEqual(split_closed, all_closed)

    def test_first_snapshot_bar_is_suppressed_when_contract_requires_it(self):
        s = state()
        with self.assertRaises(ValueError):
            s.observe_bar({
                "ts": SNAPSHOT, "open": 105, "high": 106,
                "low": 104, "close": 105,
            })
        self.assertEqual(s.processed_bars, 0)

    def test_half_open_snapshot_interval_and_ordering_fail_closed(self):
        s = state()
        with self.assertRaises(ValueError):
            s.observe_bar({"ts": NEXT, "open": 105, "high": 106, "low": 104, "close": 105})
        with self.assertRaises(ValueError):
            s.observe_bar({"ts": SNAPSHOT + 1, "open": 105, "high": 106, "low": 104, "close": 105})


    def test_incremental_events_match_accepted_historical_batch_contract(self):
        bars = [
            bar(1, 109.5, 109.5, 105, 109.2),
            bar(2, 109.4, 109.4, 105, 108.5),
            bar(3, 107.5, 108.0, 105, 107.9),
            bar(5, 100.5, 105, 100.5, 101.5),
        ]
        incremental = state()
        emitted = []
        for item in bars:
            emitted.extend(incremental.observe_bar(item))
        incremental.finalize()

        feature = pd.Series({
            "upper": 110.0,
            "lower": 100.0,
            "available_at_ts_ms": SNAPSHOT,
        })
        reference_tests, _ = process_snapshot(
            pd.DataFrame(bars), feature, "BTC", "broad", 10, NEXT, True
        )
        reference_events = [
            row for row in reference_tests
            if pd.notna(row["first_strong_rejection_ts_ms"])
        ]
        self.assertEqual(
            {rejection_physical_identity(row) for row in emitted},
            {rejection_physical_identity(row) for row in reference_events},
        )
        for row in emitted:
            match = next(
                item for item in reference_events
                if rejection_physical_identity(item) == rejection_physical_identity(row)
            )
            self.assertEqual(row["first_strong_rejection_ts_ms"], match["first_strong_rejection_ts_ms"])
            self.assertEqual(row["rejection_open"], match["rejection_open"])
            self.assertEqual(row["rejection_high"], match["rejection_high"])
            self.assertEqual(row["rejection_low"], match["rejection_low"])
            self.assertEqual(row["rejection_close"], match["rejection_close"])

    def test_invalid_checkpoint_and_post_finalize_input_fail_closed(self):
        s = state()
        s.observe_bar(bar(1, 105, 106, 104, 105))
        payload = s.to_dict()
        payload["rank"]["upper"] = -1
        with self.assertRaises(ValueError):
            RejectionBoundarySnapshotState.from_dict(payload)
        s.finalize()
        with self.assertRaises(ValueError):
            s.observe_bar(bar(2, 105, 106, 104, 105))


if __name__ == "__main__":
    unittest.main()

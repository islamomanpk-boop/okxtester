import unittest

from src.phase3_dependence_metadata_v1 import (
    BREAKOUT_WINDOW_MS,
    DECLUSTER_POLICY_ID,
    DependenceMetadataError,
    assign_interval_graph_clusters,
    breakout_repeated_signal_group_id,
    failed_breakout_repeated_signal_group_id,
    rejection_repeated_signal_group_id,
)

BASE = 1_796_112_000_000


class RepeatedSignalGroupTests(unittest.TestCase):
    def test_rejection_group_uses_asset_direction_snapshot_and_segment(self):
        a = rejection_repeated_signal_group_id("BTC", "LOWER", 100, 3)
        b = rejection_repeated_signal_group_id("BTC", "LOWER", 100, 3)
        self.assertEqual(a, b)
        self.assertEqual(a, "BTC|rejection|lower|snapshot_100|segment_3")
        self.assertNotEqual(a, rejection_repeated_signal_group_id("BTC", "LOWER", 100, 4))
        self.assertNotEqual(a, rejection_repeated_signal_group_id("BTC", "UPPER", 100, 3))
        self.assertNotEqual(a, rejection_repeated_signal_group_id("ETH", "LOWER", 100, 3))

    def test_breakout_group_uses_asset_direction_and_frozen_snapshot(self):
        a = breakout_repeated_signal_group_id("ETH", "UPPER", BASE)
        self.assertEqual(a, breakout_repeated_signal_group_id("ETH", "UPPER", BASE))
        self.assertNotEqual(a, breakout_repeated_signal_group_id("ETH", "LOWER", BASE))
        self.assertNotEqual(a, breakout_repeated_signal_group_id("ETH", "UPPER", BASE + 14_400_000))

    def test_failed_breakout_inherits_exact_source_breakout_group(self):
        source = breakout_repeated_signal_group_id("SOL", "LOWER", BASE)
        self.assertEqual(failed_breakout_repeated_signal_group_id(source), source)

    def test_missing_repeated_group_identity_fails_closed(self):
        with self.assertRaises(DependenceMetadataError):
            rejection_repeated_signal_group_id("BTC", "SIDEWAYS", 1, 1)
        with self.assertRaises(DependenceMetadataError):
            breakout_repeated_signal_group_id("BTC", "UPPER", 0)
        with self.assertRaises(DependenceMetadataError):
            failed_breakout_repeated_signal_group_id("")


class OverlapClusterTests(unittest.TestCase):
    @staticmethod
    def event(event_id, start, observed):
        return {
            "event_id": event_id, "asset": "BTC",
            "overlap_window_start_ts_ms": BASE + start * 60_000,
            "observed_bars": observed, "bar_interval_ms": 60_000,
        }

    def test_transitive_half_open_overlap_forms_one_cluster(self):
        rows = [
            self.event("A", 0, 10),   # [0,10)
            self.event("B", 9, 10),   # [9,19)
            self.event("C", 18, 10),  # [18,28), connected transitively
            self.event("D", 28, 5),   # touching endpoint: separate
        ]
        mapping, summary = assign_interval_graph_clusters(rows)
        self.assertEqual(mapping["A"]["overlap_cluster_id"], mapping["B"]["overlap_cluster_id"])
        self.assertEqual(mapping["B"]["overlap_cluster_id"], mapping["C"]["overlap_cluster_id"])
        self.assertNotEqual(mapping["C"]["overlap_cluster_id"], mapping["D"]["overlap_cluster_id"])
        self.assertEqual(mapping["A"]["overlap_cluster_size"], 3)
        self.assertEqual(mapping["D"]["overlap_cluster_size"], 1)
        self.assertEqual(mapping["A"]["overlap_window_start_ts_ms"], BASE)
        self.assertEqual(mapping["A"]["overlap_window_end_ts_ms"], BASE + 28 * 60_000)
        self.assertEqual(summary["physical_event_count"], 4)
        self.assertTrue(summary["metadata_only"])
        self.assertEqual(mapping["A"]["decluster_policy_id"], DECLUSTER_POLICY_ID)

    def test_cluster_ids_are_deterministic_under_input_order(self):
        rows = [
            self.event("A", 0, 10),
            self.event("B", 9, 10),
            self.event("C", 30, 5),
        ]
        left, _ = assign_interval_graph_clusters(rows)
        right, _ = assign_interval_graph_clusters(list(reversed(rows)))
        self.assertEqual(left, right)

    def test_clusters_are_independent_per_asset(self):
        rows = [self.event("A", 0, 10), self.event("B", 0, 10)]
        rows[1]["asset"] = "ETH"
        mapping, summary = assign_interval_graph_clusters(rows)
        self.assertNotEqual(mapping["A"]["overlap_cluster_id"], mapping["B"]["overlap_cluster_id"])
        self.assertEqual(summary["total"], 2)

    def test_duplicate_ids_or_invalid_windows_fail_closed(self):
        with self.assertRaises(DependenceMetadataError):
            assign_interval_graph_clusters([self.event("A", 0, 2), self.event("A", 2, 2)])
        with self.assertRaises(DependenceMetadataError):
            assign_interval_graph_clusters([self.event("A", 0, 0)])
        bad = self.event("A", 0, 2)
        bad["bar_interval_ms"] = BREAKOUT_WINDOW_MS
        with self.assertRaises(DependenceMetadataError):
            assign_interval_graph_clusters([bad])


if __name__ == "__main__":
    unittest.main()

import copy
import unittest

from src.expanding_prior_threshold_v1 import ExpandingPriorThresholdState, FOUR_HOURS_MS
from src.phase3_range_context_v1 import (
    ASSETS,
    G0_04_ARTIFACT_ZIP_SHA256,
    G0_04_THRESHOLD_CSV_SHA256,
    G0_05_SOURCE_MANIFEST_ID,
    EXPECTED_FEATURE_GIT_BLOBS,
    COVERAGE_EXCEPTION_SNAPSHOT_MS,
    COVERAGE_EXCEPTION_ROWS,
    Phase3RangeContextBuilder,
    RangeContextError,
    _pair_overlap,
    git_blob_sha1,
    canonical_json_bytes,
    sha256_hex,
    verify_threshold_seed,
)


MANIFEST_ID = "a" * 64
SOURCE_PATHS = ["reports/sideways_detector_original_v1/BTC_features_original_v1.csv",
                "data/paper_evidence/confirmed_candles.jsonl"]


def threshold_state(asset="BTC", count=180):
    state = ExpandingPriorThresholdState(asset)
    for index in range(1, count + 1):
        state.observe_context(index * FOUR_HOURS_MS, float(index), 16)
    return state


def four_hour_bar(index, *, count=16):
    ts = index * FOUR_HOURS_MS
    source_15m_manifest_ids = [
        sha256_hex(f"4h-{index}-15m-{part}") for part in range(16)
    ]
    source_minute_manifest = sha256_hex(canonical_json_bytes({
        "schema": "PHASE3_4H_SOURCE_MANIFEST_V1",
        "four_hour_open_ts_ms": ts - FOUR_HOURS_MS,
        "source_15m_manifest_ids": source_15m_manifest_ids,
        "source_minute_event_count": 240,
    }))
    return {
        "ts": ts,
        "open": 100.0,
        "high": 101.0 + (index - 181) * 0.01,
        "low": 99.0 - (index - 181) * 0.01,
        "close": 100.0,
        "vol": 1000.0,
        "component_15m_count": count,
        "source_15m_bar_manifest_ids": source_15m_manifest_ids,
        "source_15m_bar_count": 16,
        "source_minute_event_count": 240,
        "source_minute_event_manifest_sha256": source_minute_manifest,
    }


class RangeContextFeatureTests(unittest.TestCase):
    def test_requires_exact_16_complete_15m_component_bars(self):
        builder = Phase3RangeContextBuilder(
            "BTC", threshold_state(), MANIFEST_ID, SOURCE_PATHS
        )
        with self.assertRaises(ValueError):
            builder.observe_4h_bar(four_hour_bar(181, count=15))

    def test_12_bar_channel_and_13_close_efficiency_warmup(self):
        builder = Phase3RangeContextBuilder(
            "BTC", threshold_state(), MANIFEST_ID, SOURCE_PATHS
        )
        outputs = []
        for index in range(181, 194):
            outputs.append(builder.observe_4h_bar(four_hour_bar(index)))
        self.assertTrue(all(item is None for item in outputs[:-1]))
        context = outputs[-1]
        self.assertEqual(context["snapshot_ms"], 193 * FOUR_HOURS_MS)
        rejection = context["rejection_context"]
        self.assertIsNotNone(rejection)
        self.assertIsNone(context["breakout_context"])
        self.assertAlmostEqual(rejection["upper"], 101.12)
        self.assertAlmostEqual(rejection["lower"], 98.88)
        self.assertAlmostEqual(rejection["channel_width_pct"], (101.12 / 98.88 - 1) * 100)
        self.assertAlmostEqual(rejection["efficiency"], 0.0)
        self.assertAlmostEqual(rejection["overlap"], 1.0)
        self.assertEqual(rejection["threshold_prior_observation_count"], 180)
        self.assertIsNotNone(rejection["threshold_p25"])
        self.assertIsNotNone(rejection["threshold_p40"])
        self.assertEqual(rejection["context_kind"], "SIDEWAYS_DETECTOR_ORIGINAL_V1")
        self.assertEqual(context["snapshot_next_available_ts_ms"], 194 * FOUR_HOURS_MS)
        self.assertEqual(context["execution_mode"], "NONE")

    def test_breakout_context_uses_one_completed_4h_bar_lag(self):
        builder = Phase3RangeContextBuilder(
            "BTC", threshold_state(), MANIFEST_ID, SOURCE_PATHS
        )
        first = None
        for index in range(181, 194):
            first = builder.observe_4h_bar(four_hour_bar(index))
        second = builder.observe_4h_bar(four_hour_bar(194))
        self.assertIsNone(first["breakout_context"])
        self.assertIsNotNone(second["breakout_context"])
        self.assertEqual(
            second["breakout_context"]["upper"],
            first["rejection_context"]["upper"],
        )
        self.assertEqual(
            second["breakout_context"]["lower"],
            first["rejection_context"]["lower"],
        )
        self.assertEqual(
            second["breakout_context"]["channel_width_pct"],
            first["rejection_context"]["channel_width_pct"],
        )
        self.assertEqual(
            second["breakout_context"]["context_kind"],
            "HISTORICAL_BREAKOUT_CONTEXT_V1",
        )
        self.assertNotEqual(
            second["rejection_context"]["upper"],
            second["breakout_context"]["upper"],
        )

    def test_prior_context_is_committed_only_after_following_4h_window(self):
        builder = Phase3RangeContextBuilder(
            "BTC", threshold_state(), MANIFEST_ID, SOURCE_PATHS
        )
        for index in range(181, 194):
            builder.observe_4h_bar(four_hour_bar(index))
        self.assertEqual(builder.threshold_state.prior_context_count, 180)
        builder.observe_4h_bar(four_hour_bar(194))
        self.assertEqual(builder.threshold_state.prior_context_count, 180)
        builder.observe_4h_bar(four_hour_bar(195))
        self.assertEqual(builder.threshold_state.prior_context_count, 181)
        self.assertEqual(
            builder.threshold_state._last_observed_snapshot_ms,
            194 * FOUR_HOURS_MS,
        )

    def test_gap_resets_rolling_context_and_does_not_forward_fill(self):
        builder = Phase3RangeContextBuilder(
            "BTC", threshold_state(), MANIFEST_ID, SOURCE_PATHS
        )
        for index in range(181, 194):
            builder.observe_4h_bar(four_hour_bar(index))
        self.assertIsNone(builder.observe_4h_bar(four_hour_bar(195)))
        self.assertEqual(builder.gap_count, 1)
        self.assertEqual(len(builder.bars), 1)
        self.assertEqual(builder.threshold_state.prior_context_count, 180)
        for index in range(196, 207):
            self.assertIsNone(builder.observe_4h_bar(four_hour_bar(index)))
        context = builder.observe_4h_bar(four_hour_bar(207))
        self.assertIsNotNone(context)
        self.assertEqual(context["snapshot_ms"], 207 * FOUR_HOURS_MS)

    def test_checkpoint_restore_preserves_feature_and_threshold_state(self):
        left = Phase3RangeContextBuilder(
            "BTC", threshold_state(), MANIFEST_ID, SOURCE_PATHS
        )
        right = Phase3RangeContextBuilder(
            "BTC", threshold_state(), MANIFEST_ID, SOURCE_PATHS
        )
        for index in range(181, 194):
            left.observe_4h_bar(four_hour_bar(index))
            right.observe_4h_bar(four_hour_bar(index))
        right = Phase3RangeContextBuilder.restore(right.checkpoint())
        left_outputs = [left.observe_4h_bar(four_hour_bar(i)) for i in (194, 195)]
        right_outputs = [right.observe_4h_bar(four_hour_bar(i)) for i in (194, 195)]
        self.assertEqual(left_outputs, right_outputs)
        self.assertEqual(left.checkpoint(), right.checkpoint())

    def test_rejects_wrong_asset_and_invalid_manifest(self):
        with self.assertRaises(ValueError):
            Phase3RangeContextBuilder("XRP", threshold_state(), MANIFEST_ID, SOURCE_PATHS)
        with self.assertRaises(ValueError):
            Phase3RangeContextBuilder("BTC", threshold_state(), "not-a-hash", SOURCE_PATHS)

    def test_pairwise_overlap_matches_original_intersection_over_smaller_range(self):
        self.assertAlmostEqual(_pair_overlap(2.0, 0.0, 3.0, 1.0), 0.5)
        self.assertIsNone(_pair_overlap(1.0, 1.0, 2.0, 1.0))


class ThresholdSeedContractTests(unittest.TestCase):
    def test_git_blob_sha1_uses_native_git_blob_header(self):
        self.assertEqual(
            git_blob_sha1(b""),
            "e69de29bb2d1d6434b8b29ae775ad8c2e48c5391",
        )


    def test_threshold_seed_manifest_hash_is_verified(self):
        manifest = {
            "schema_version": "PHASE3_THRESHOLD_SEED_V1",
            "policy_id": "EXPANDING_PRIOR",
            "population_id": "UNIQUE_4H_FEATURE_ROWS",
            "g0_04_artifact_zip_sha256": G0_04_ARTIFACT_ZIP_SHA256,
            "g0_04_threshold_csv_sha256": G0_04_THRESHOLD_CSV_SHA256,
            "g0_05_source_manifest_id": G0_05_SOURCE_MANIFEST_ID,
            "feature_git_blob_ids": EXPECTED_FEATURE_GIT_BLOBS,
            "coverage_exception": {
                "snapshot_ms": COVERAGE_EXCEPTION_SNAPSHOT_MS,
                "completed_15m_rows": COVERAGE_EXCEPTION_ROWS,
            },
            "assets": {},
        }
        seed = {
            "schema_version": "PHASE3_THRESHOLD_SEED_V1",
            "source_manifest": manifest,
            "source_manifest_id": sha256_hex(canonical_json_bytes(manifest)),
            "states": {},
        }
        with self.assertRaises(RangeContextError):
            verify_threshold_seed(seed)
        altered = copy.deepcopy(seed)
        altered["source_manifest"]["coverage_exception"]["completed_15m_rows"] = 16
        with self.assertRaises(RangeContextError):
            verify_threshold_seed(altered)


if __name__ == "__main__":
    unittest.main()

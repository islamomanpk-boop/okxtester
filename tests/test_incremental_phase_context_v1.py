import copy
import unittest

from src.incremental_phase_context_v1 import IncrementalPhaseContext, DAY_MS, BAR_MS

H4_HASH = "a" * 64
D1_HASH = "b" * 64


def daily_bar(day_index):
    ts = day_index * DAY_MS
    close = 100.0 + day_index * 0.3
    return {
        "bar_ts_ms": ts, "available_ts_ms": ts + DAY_MS,
        "high": close + 2.0, "low": close - 2.0, "close": close,
        "source_manifest_hash": D1_HASH,
    }


def matching_4h_bar(daily):
    available = daily["available_ts_ms"]
    ts = available - BAR_MS
    close = daily["close"]
    return {
        "bar_ts_ms": ts, "available_ts_ms": available,
        "high": close + 1.0, "low": close - 1.0, "close": close,
        "source_manifest_hash": H4_HASH,
    }


class IncrementalPhaseContextTests(unittest.TestCase):
    def test_daily_context_is_available_at_same_close_timestamp(self):
        engine = IncrementalPhaseContext("BTC")
        result = None
        for day in range(1, 13):
            d = daily_bar(day)
            result = engine.observe_bundle(matching_4h_bar(d), d)
        four = result["four_hour"]
        self.assertEqual(four["daily_context_available_ts_ms"], result["daily"]["available_ts_ms"])
        self.assertEqual(four["daily_context"], result["daily"]["structure_state"])
        self.assertEqual(four["daily_source_manifest_hash"], D1_HASH)

    def test_future_daily_close_is_not_used_by_earlier_4h_observation(self):
        engine = IncrementalPhaseContext("ETH")
        for day in range(1, 11):
            d = daily_bar(day)
            engine.observe_bundle(matching_4h_bar(d), d)
        previous_daily_available = 11 * DAY_MS
        next_daily = daily_bar(11)
        next_4h_ts = 11 * DAY_MS
        next_4h = {
            "bar_ts_ms": next_4h_ts, "available_ts_ms": next_4h_ts + BAR_MS,
            "high": 106.0, "low": 102.0, "close": 104.0,
            "source_manifest_hash": H4_HASH,
        }
        result = engine.observe_bundle(next_4h, next_daily)
        self.assertLess(result["four_hour"]["available_ts_ms"], next_daily["available_ts_ms"])
        self.assertEqual(result["four_hour"]["daily_context_available_ts_ms"], previous_daily_available)
        self.assertEqual(result["daily"]["available_ts_ms"], next_daily["available_ts_ms"])

    def test_checkpoint_restore_preserves_combined_stream(self):
        engine = IncrementalPhaseContext("SOL")
        for day in range(1, 11):
            d = daily_bar(day)
            engine.observe_bundle(matching_4h_bar(d), d)
        restored = IncrementalPhaseContext.restore(engine.checkpoint(), expected_asset="SOL")
        d = daily_bar(11)
        bar = matching_4h_bar(d)
        self.assertEqual(engine.observe_bundle(bar, d), restored.observe_bundle(bar, d))

    def test_duplicate_four_hour_replay_is_idempotent(self):
        engine = IncrementalPhaseContext("DOGE")
        d = daily_bar(1)
        first_bar = matching_4h_bar(d)
        first = engine.observe_bundle(first_bar, d)["four_hour"]
        replay = engine.observe_bundle(first_bar, None)["four_hour"]
        self.assertEqual(first, replay)
        d2 = daily_bar(2)
        engine.observe_bundle(matching_4h_bar(d2), d2)
        with self.assertRaisesRegex(ValueError, "out-of-order 4H"):
            engine.observe_bundle(first_bar, None)

    def test_corrupt_combined_checkpoint_is_rejected(self):
        engine = IncrementalPhaseContext("AVAX")
        d = daily_bar(1)
        engine.observe_bundle(matching_4h_bar(d), d)
        checkpoint = copy.deepcopy(engine.checkpoint())
        checkpoint["last_4h_output"]["phase1_label"] = "FORGED"
        with self.assertRaisesRegex(ValueError, "integrity hash"):
            IncrementalPhaseContext.restore(checkpoint)


if __name__ == "__main__":
    unittest.main()

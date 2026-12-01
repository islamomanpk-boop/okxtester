import importlib.util
import pathlib
import unittest

P = pathlib.Path(__file__).resolve().parents[1] / "research" / "phase3_execution_contract_primitives_v1.py"
spec = importlib.util.spec_from_file_location("execprimitives", P)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

class ExecutionPrimitiveTests(unittest.TestCase):
    def test_no_entry_before_availability(self):
        ts = [1000, 61000, 121000]
        self.assertEqual(m.next_bar_index_at_or_after(ts, 61001), 2)
    def test_no_bar_after_availability(self):
        self.assertIsNone(m.next_bar_index_at_or_after([1000, 61000], 121001))
    def test_limit_expiry_earliest_of_three(self):
        self.assertEqual(m.limit_order_expiry(0, 50*60000, 30*60000), 30*60000)
    def test_limit_expiry_defaults_to_sixty_minutes(self):
        self.assertEqual(m.limit_order_expiry(1000), 3601000)
    def test_touch_upper_bound(self):
        self.assertEqual(m.classify_limit_entry("LONG",100,101,102,100,
                         "TOUCH_UPPER_BOUND"), "LIMIT_TOUCH_UPPER_BOUND")
    def test_exact_touch_is_not_strict_penetration(self):
        self.assertEqual(m.classify_limit_entry("LONG",100,101,102,100,
                         "PENETRATION_PROXY"), "UNFILLED_LIMIT")
    def test_strict_penetration_proxy(self):
        self.assertEqual(m.classify_limit_entry("LONG",100,101,102,99.9,
                         "PENETRATION_PROXY"), "LIMIT_PENETRATION_PROXY")
    def test_decimal_noise_is_not_strict_penetration(self):
        self.assertEqual(m.classify_limit_entry("LONG", "13.998000000000001",
                         "14.018", "14.018", "13.998",
                         "PENETRATION_PROXY"), "UNFILLED_LIMIT")
    def test_decimal_noise_still_counts_touch(self):
        self.assertEqual(m.classify_limit_entry("LONG", "13.998000000000001",
                         "14.018", "14.018", "13.998",
                         "TOUCH_UPPER_BOUND"), "LIMIT_TOUCH_UPPER_BOUND")
    def test_open_through_is_separate(self):
        self.assertEqual(m.classify_limit_entry("LONG",100,99,101,98,
                         "TOUCH_UPPER_BOUND"), "OPEN_THROUGH_LIMIT_UNVERIFIED")
    def test_same_bar_invalidation_is_ambiguous(self):
        self.assertEqual(m.classify_limit_entry("SHORT",100,99,101,98,
                         "TOUCH_UPPER_BOUND", True), "AMBIGUOUS_ENTRY")
    def test_stop_gap(self):
        self.assertEqual(m.classify_barrier_bar("LONG",95,110,94,111,93), "STOP_GAP")
    def test_exact_stop_open_touch(self):
        self.assertEqual(m.classify_barrier_bar("LONG",95,110,95,100,94),
                         "STOP_OPEN_TOUCH_UNVERIFIED")
    def test_same_bar_two_barriers_ambiguous(self):
        self.assertEqual(m.classify_barrier_bar("LONG",95,110,100,111,94),
                         "SAME_BAR_BARRIER_AMBIGUITY")
    def test_target_open_through_separate(self):
        self.assertEqual(m.classify_barrier_bar("SHORT",105,90,89,100,88),
                         "TARGET_OPEN_THROUGH_UNVERIFIED")
    def test_target_touch_unverified(self):
        self.assertEqual(m.classify_barrier_bar("LONG",95,110,100,111,99),
                         "TARGET_TOUCH_UNVERIFIED")
    def test_missing_minute_censors(self):
        self.assertEqual(m.check_minute_continuity(0,120000), "DATA_GAP_CENSORED")
    def test_one_minute_is_contiguous(self):
        self.assertEqual(m.check_minute_continuity(0,60000), "CONTIGUOUS")

if __name__ == "__main__":
    unittest.main()

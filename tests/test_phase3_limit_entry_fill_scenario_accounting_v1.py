import importlib.util
import pathlib
import unittest

P = pathlib.Path(__file__).resolve().parents[1] / "research" / "phase3_limit_entry_fill_scenario_accounting_v1.py"
spec = importlib.util.spec_from_file_location("limitscenarios", P)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

def row(side="LONG", ambiguity="NONE", status="TOUCH_OPPORTUNITY",
        o="101", h="102", l="100", level="100"):
    return {"side":side,"ambiguity":ambiguity,"status":status,
            "touch_open":o,"touch_high":h,"touch_low":l,"reference_level":level}

class LimitScenarioTests(unittest.TestCase):
    def test_clean_touch_upper_bound(self):
        self.assertEqual(m.source_state(row(), "TOUCH_UPPER_BOUND"), "LIMIT_TOUCH_UPPER_BOUND")
    def test_exact_touch_not_penetration(self):
        self.assertEqual(m.source_state(row(), "PENETRATION_PROXY"), "UNFILLED_LIMIT")
    def test_strict_penetration(self):
        self.assertEqual(m.source_state(row(l="99.9"), "PENETRATION_PROXY"), "LIMIT_PENETRATION_PROXY")
    def test_unfilled_lower_bound(self):
        self.assertEqual(m.source_state(row(l="99.9"), "UNFILLED_LOWER_BOUND"), "UNFILLED_LIMIT")
    def test_source_decimal_noise_is_not_penetration(self):
        r=row(o="14.018",h="14.018",l="13.998",
              level="13.998000000000001")
        self.assertEqual(m.source_state(r, "PENETRATION_PROXY"), "UNFILLED_LIMIT")
    def test_open_through_unresolved(self):
        self.assertEqual(m.source_state(row(o="99",l="98",ambiguity="OPEN_THROUGH_LIMIT"),
                         "TOUCH_UPPER_BOUND"), "OPEN_THROUGH_LIMIT_UNVERIFIED")
    def test_same_bar_invalidation_ambiguous(self):
        self.assertEqual(m.source_state(row(ambiguity="TOUCH_AND_INVALIDATION_SAME_BAR"),
                         "PENETRATION_PROXY"), "AMBIGUOUS_ENTRY")
    def test_expired_no_touch_preserved(self):
        self.assertEqual(m.source_state(row(status="EXPIRED_NO_TOUCH"),
                         "TOUCH_UPPER_BOUND"), "EXPIRED_NO_TOUCH")
    def test_invalidated_no_touch_preserved(self):
        self.assertEqual(m.source_state(row(status="INVALIDATED_NO_TOUCH"),
                         "TOUCH_UPPER_BOUND"), "INVALIDATED_NO_TOUCH")
    def test_short_penetration_direction(self):
        r=row(side="SHORT",o="99",h="100.1",l="98",level="100")
        self.assertEqual(m.source_state(r,"PENETRATION_PROXY"),"LIMIT_PENETRATION_PROXY")

if __name__ == "__main__":
    unittest.main()

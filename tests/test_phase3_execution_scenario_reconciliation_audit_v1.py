import importlib.util
import pathlib
import unittest

PATH = pathlib.Path(__file__).resolve().parents[1] / "research" / "phase3_execution_scenario_reconciliation_audit_v1.py"
SPEC = importlib.util.spec_from_file_location("phase3_independent_audit", PATH)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class IndependentAuditTests(unittest.TestCase):
    def test_stop_and_target_states(self):
        self.assertEqual(MODULE.expected_state("STOP_GAP_OPEN"), "STOP_EVENT_UNVERIFIED")
        self.assertEqual(MODULE.expected_state("TARGET_TOUCHED_FILL_UNRESOLVED"),
                         "TARGET_EVENT_UNVERIFIED")

    def test_ambiguity_not_ordered(self):
        self.assertEqual(MODULE.expected_state("SAME_BAR_STOP_TARGET_AMBIGUOUS"),
                         "SAME_BAR_AMBIGUOUS")

    def test_censor_states_preserved(self):
        self.assertEqual(MODULE.expected_state("CENSORED_DATA_GAP"), "CENSORED")
        self.assertEqual(MODULE.expected_state("NO_FOLLOWUP_WINDOW_AFTER_ENTRY_TOUCH"),
                         "CENSORED")

    def test_unfilled_or_invalid_geometry_not_evaluated(self):
        self.assertEqual(MODULE.expected_state("ENTRY_NOT_FILLED_OR_UNRESOLVED"),
                         "NOT_EVALUATED")
        self.assertEqual(MODULE.expected_state("GEOMETRY_INVALID_NOT_EVALUATED"),
                         "NOT_EVALUATED")

    def test_no_barrier_expiry(self):
        self.assertEqual(MODULE.expected_state("NO_BARRIER_BY_240M"),
                         "NO_BARRIER_OR_EXPIRED")

    def test_unknown_source_state_fails_closed(self):
        with self.assertRaises(AssertionError):
            MODULE.expected_state("UNREVIEWED_STATE")


if __name__ == "__main__":
    unittest.main()

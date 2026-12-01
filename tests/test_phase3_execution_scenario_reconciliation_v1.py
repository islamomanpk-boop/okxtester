import importlib.util
import pathlib
import unittest

PATH = pathlib.Path(__file__).resolve().parents[1] / "research" / "phase3_execution_scenario_reconciliation_v1.py"
SPEC = importlib.util.spec_from_file_location("phase3_reconcile", PATH)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class ReconciliationContractTests(unittest.TestCase):
    def test_stop_states_remain_unverified(self):
        self.assertEqual(MODULE.classify("STOP_GAP_OPEN"), "STOP_EVENT_UNVERIFIED")
        self.assertEqual(MODULE.classify("STOP_OPEN_TOUCH_EXECUTION_UNRESOLVED"),
                         "STOP_EVENT_UNVERIFIED")

    def test_target_states_remain_unverified(self):
        self.assertEqual(MODULE.classify("TARGET_TOUCHED_FILL_UNRESOLVED"),
                         "TARGET_EVENT_UNVERIFIED")
        self.assertEqual(MODULE.classify("TARGET_GAP_OPEN_FILL_UNRESOLVED"),
                         "TARGET_EVENT_UNVERIFIED")

    def test_same_bar_ambiguity_is_not_ordered(self):
        self.assertEqual(MODULE.classify("SAME_BAR_STOP_TARGET_AMBIGUOUS"),
                         "SAME_BAR_AMBIGUOUS")

    def test_data_gaps_and_no_followup_are_censored(self):
        self.assertEqual(MODULE.classify("CENSORED_DATA_GAP"), "CENSORED")
        self.assertEqual(MODULE.classify("CENSORED_NO_NEXT_MINUTE"), "CENSORED")
        self.assertEqual(MODULE.classify("NO_FOLLOWUP_WINDOW_AFTER_ENTRY_TOUCH"),
                         "CENSORED")

    def test_unfilled_entry_is_not_a_path_outcome(self):
        self.assertEqual(MODULE.classify("ENTRY_NOT_FILLED_OR_UNRESOLVED"),
                         "NOT_EVALUATED")

    def test_no_barrier_and_expiry_are_kept_separate_from_stops(self):
        self.assertEqual(MODULE.classify("NO_BARRIER_BY_240M"),
                         "NO_BARRIER_OR_EXPIRED")
        self.assertEqual(MODULE.classify("EXPIRED_NO_TOUCH"),
                         "NO_BARRIER_OR_EXPIRED")

    def test_unknown_state_fails_closed(self):
        with self.assertRaises(ValueError):
            MODULE.classify("SOME_NEW_UNREVIEWED_STATE")

    def test_asset_and_side_identity_contract(self):
        valid = {"candidate_id": "c1", "source_event_id": "e1",
                 "overlap_cluster_id": "cl1", "repeated_signal_group_id": "g1",
                 "asset": "BTC", "family": "SUPPORT_REJECTION", "side": "LONG"}
        MODULE.validate_identity(valid, "TEST")
        invalid = dict(valid, asset="LINK")
        with self.assertRaises(ValueError):
            MODULE.validate_identity(invalid, "TEST")


if __name__ == "__main__":
    unittest.main()

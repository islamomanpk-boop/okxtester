import importlib.util
import pathlib
import tempfile
import csv
import unittest

P = pathlib.Path(__file__).resolve().parents[1] / "research" / "phase3_execution_state_consolidation_v1.py"
spec = importlib.util.spec_from_file_location("execstate", P)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

class ContractTests(unittest.TestCase):
    def test_entry_touch_is_not_fill(self):
        self.assertEqual(m.ENTRY_STATES["TOUCH_OPPORTUNITY"],
                         "LIMIT_TOUCH_OPPORTUNITY_FILL_UNVERIFIED")
    def test_target_touch_is_not_fill(self):
        self.assertEqual(m.PATH_STATES["TARGET_TOUCHED_FILL_UNRESOLVED"],
                         "TARGET_TOUCH_FILL_UNVERIFIED")
    def test_stop_touch_is_not_execution(self):
        self.assertEqual(m.PATH_STATES["STOP_TOUCHED_EXECUTION_UNRESOLVED"],
                         "STOP_TOUCH_EXECUTION_UNVERIFIED")
    def test_cluster_mixed_state(self):
        self.assertEqual(m.cluster_class([{"state":"STOP"},{"state":"NO_TOUCH"}]),
                         "MIXED_WITHIN_CLUSTER")
    def test_cluster_uniform_state(self):
        self.assertEqual(m.cluster_class([{"state":"STOP"},{"state":"STOP"}]), "STOP")
    def test_target_first_source_contract(self):
        self.assertEqual(m.TARGET_FIRST, {"TARGET_TOUCHED_FILL_UNRESOLVED"})
    def test_separate_observation_layers(self):
        self.assertEqual(set(m.ENTRY_STATES.values()) & set(m.PATH_STATES.values()), set())

if __name__ == "__main__":
    unittest.main()

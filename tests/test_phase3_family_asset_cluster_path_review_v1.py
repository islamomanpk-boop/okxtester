import importlib.util
import pathlib
import unittest

P = pathlib.Path(__file__).resolve().parents[1] / "research" / "phase3_family_asset_cluster_path_review_v1.py"
spec = importlib.util.spec_from_file_location("clusterreview", P)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

class ClusterReviewTests(unittest.TestCase):
    def test_stop_states(self):
        self.assertEqual(m.classify("STOP_GAP_OPEN"), "STOP_FIRST")
        self.assertEqual(m.classify("STOP_TOUCHED_EXECUTION_UNRESOLVED"), "STOP_FIRST")
    def test_target_states(self):
        self.assertEqual(m.classify("TARGET_TOUCHED_FILL_UNRESOLVED"), "TARGET_FIRST")
        self.assertEqual(m.classify("TARGET_GAP_OPEN_FILL_UNRESOLVED"), "TARGET_FIRST")
    def test_no_barrier_states(self):
        self.assertEqual(m.classify("NO_BARRIER_BY_240M"), "NO_BARRIER")
        self.assertEqual(m.classify("EXPIRED_NO_TOUCH"), "NO_BARRIER")
    def test_ambiguous_state(self):
        self.assertEqual(m.classify("SAME_BAR_STOP_TARGET_AMBIGUOUS"), "AMBIGUOUS")
    def test_censored_state(self):
        self.assertEqual(m.classify("CENSORED_DATA_GAP"), "CENSORED")
    def test_invalid_not_evaluated(self):
        self.assertEqual(m.classify("GEOMETRY_INVALID_NOT_EVALUATED"), "NOT_EVALUATED")
    def test_uniform_cluster(self):
        self.assertEqual(m.cluster_class(["STOP_FIRST","STOP_FIRST"]), "STOP_FIRST")
    def test_mixed_cluster(self):
        self.assertEqual(m.cluster_class(["STOP_FIRST","TARGET_FIRST"]), "MIXED_WITHIN_CLUSTER")

if __name__ == "__main__": unittest.main()

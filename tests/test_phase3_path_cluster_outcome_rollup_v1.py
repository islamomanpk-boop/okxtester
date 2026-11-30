import importlib.util,pathlib,unittest
P=pathlib.Path(__file__).resolve().parents[1]/"research"/"phase3_path_cluster_outcome_rollup_v1.py"
s=importlib.util.spec_from_file_location("clusterrollup",P); m=importlib.util.module_from_spec(s); s.loader.exec_module(m)
class ClusterTests(unittest.TestCase):
 def test_stop_class(self): self.assertEqual(m.classify("STOP_TOUCHED_EXECUTION_UNRESOLVED"),"STOP_FIRST")
 def test_target_class(self): self.assertEqual(m.classify("TARGET_TOUCHED_FILL_UNRESOLVED"),"TARGET_FIRST")
 def test_no_touch_class(self): self.assertEqual(m.classify("EXPIRED_NO_TOUCH"),"NO_TOUCH")
 def test_exact_open_stop_is_stop_class(self): self.assertEqual(m.classify("STOP_OPEN_TOUCH_EXECUTION_UNRESOLVED"),"STOP_FIRST")
if __name__=="__main__": unittest.main()
# Workflow activation commit; no test logic changed.

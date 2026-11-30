import importlib.util,pathlib,unittest
P=pathlib.Path(__file__).resolve().parents[1]/"research"/"phase3_stop_target_path_feasibility_v1.py"
s=importlib.util.spec_from_file_location("pathaudit",P); m=importlib.util.module_from_spec(s); s.loader.exec_module(m)
class Fake:
 def __init__(self,rows):
  self.ts=[r[0] for r in rows]; self.open=[r[1] for r in rows]; self.high=[r[2] for r in rows]; self.low=[r[3] for r in rows]
 def index(self,t):
  import bisect
  return bisect.bisect_left(self.ts,t)
class PathTests(unittest.TestCase):
 def setUp(self): self.t=60000
 def test_stop_touch(self): self.assertEqual(m.scan_path(Fake([(self.t,100,101,94)]),self.t,"LONG",95,105,self.t+60000)["status"],"STOP_TOUCHED_EXECUTION_UNRESOLVED")
 def test_target_touch(self): self.assertEqual(m.scan_path(Fake([(self.t,100,106,99)]),self.t,"LONG",95,105,self.t+60000)["status"],"TARGET_TOUCHED_FILL_UNRESOLVED")
 def test_same_bar_ambiguous(self): self.assertEqual(m.scan_path(Fake([(self.t,100,106,94)]),self.t,"LONG",95,105,self.t+60000)["status"],"SAME_BAR_STOP_TARGET_AMBIGUOUS")
 def test_gap_stop(self): self.assertEqual(m.scan_path(Fake([(self.t,94,97,93)]),self.t,"LONG",95,105,self.t+60000)["status"],"STOP_GAP_OPEN")
 def test_gap_target_unresolved(self): self.assertEqual(m.scan_path(Fake([(self.t,106,108,104)]),self.t,"LONG",95,105,self.t+60000)["status"],"TARGET_GAP_OPEN_FILL_UNRESOLVED")
 def test_open_exact_stop_is_touch_not_gap(self): self.assertEqual(m.scan_path(Fake([(self.t,95,97,94)]),self.t,"LONG",95,105,self.t+60000)["status"],"STOP_OPEN_TOUCH_EXECUTION_UNRESOLVED")
 def test_open_exact_target_is_touch_not_gap(self): self.assertEqual(m.scan_path(Fake([(self.t,105,107,104)]),self.t,"LONG",95,105,self.t+60000)["status"],"TARGET_OPEN_TOUCH_FILL_UNRESOLVED")
 def test_open_stop_and_target_same_bar_ambiguous(self): self.assertEqual(m.scan_path(Fake([(self.t,95,106,94)]),self.t,"LONG",95,105,self.t+60000)["status"],"SAME_BAR_STOP_TARGET_AMBIGUOUS")
 def test_open_target_and_stop_same_bar_ambiguous(self): self.assertEqual(m.scan_path(Fake([(self.t,105,106,94)]),self.t,"LONG",95,105,self.t+60000)["status"],"SAME_BAR_STOP_TARGET_AMBIGUOUS")
 def test_data_gap(self): self.assertEqual(m.scan_path(Fake([(self.t,100,101,99),(self.t+120000,100,101,99)]),self.t,"LONG",95,105,self.t+180000)["status"],"CENSORED_DATA_GAP")
 def test_no_touch(self): self.assertEqual(m.scan_path(Fake([(self.t+i*60000,100,101,99) for i in range(4)]),self.t,"LONG",95,105,self.t+240000)["status"],"NO_TOUCH_BY_WINDOW_END")
 def test_short_stop(self): self.assertEqual(m.scan_path(Fake([(self.t,100,106,99)]),self.t,"SHORT",105,95,self.t+60000)["status"],"STOP_TOUCHED_EXECUTION_UNRESOLVED")
if __name__=="__main__": unittest.main()
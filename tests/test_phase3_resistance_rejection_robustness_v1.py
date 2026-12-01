import importlib.util
import pathlib
import unittest
from datetime import datetime, timezone

P=pathlib.Path(__file__).resolve().parents[1]/"research"/"phase3_resistance_rejection_robustness_v1.py"
spec=importlib.util.spec_from_file_location("p3robustness",P)
m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)

class ResistanceRobustnessTests(unittest.TestCase):
 def test_quarter_utc_boundaries(self):
  def ms(s): return int(datetime.fromisoformat(s).replace(tzinfo=timezone.utc).timestamp()*1000)
  self.assertEqual(m.quarter(ms("2025-12-31T23:59:00")),"2025-Q4")
  self.assertEqual(m.quarter(ms("2026-01-01T00:00:00")),"2026-Q1")
  self.assertEqual(m.quarter(ms("2026-04-01T00:00:00")),"2026-Q2")
  self.assertEqual(m.quarter(ms("2026-07-01T00:00:00")),"2026-Q3")
  self.assertEqual(m.quarter(ms("2026-10-01T00:00:00")),"2026-Q4")
 def test_frozen_family_and_scenario(self):
  self.assertEqual(m.FAMILY,"RESISTANCE_REJECTION")
  self.assertEqual(m.METHOD,"E3_3M_CONFIRM")
  self.assertEqual(m.STOP,"OUTER_OF_BOTH")
  self.assertEqual(m.TARGET,"RANGE_MIDPOINT")
 def test_only_declared_path_states_are_mapped(self):
  self.assertEqual(m.STATUS_MAP["STOP_TOUCHED_EXECUTION_UNRESOLVED"],"STOP_FIRST")
  self.assertEqual(m.STATUS_MAP["TARGET_TOUCHED_FILL_UNRESOLVED"],"TARGET_FIRST")
  self.assertEqual(m.STATUS_MAP["NO_TOUCH_BY_WINDOW_END"],"NO_BARRIER")
  self.assertNotIn("UNKNOWN",m.STATUS_MAP)
 def test_asset_cohort_is_frozen(self):
  self.assertEqual(set(m.ASSETS),{"BTC","ETH","SOL","DOGE","AVAX"})
 def test_expected_frozen_input_sizes(self):
  self.assertEqual(m.EXPECTED_COHORT,563)
  self.assertEqual(m.EXPECTED_PATH_ROWS,46698)

if __name__=="__main__": unittest.main()

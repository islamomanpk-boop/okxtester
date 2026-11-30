import importlib.util, pathlib, unittest
P=pathlib.Path(__file__).resolve().parents[1]/"research"/"phase3_stop_target_geometry_audit_v1.py"
spec=importlib.util.spec_from_file_location("geom",P);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
class GeometryTests(unittest.TestCase):
 def test_long_stop_outer_is_farther_below(self):
  r={"side":"LONG","family":"SUPPORT_REJECTION","boundary_side":"LOWER","frozen_lower_boundary":"98","frozen_upper_boundary":"105"}
  x=m.stop_levels(r,{"low":99})
  self.assertEqual(x["FAMILY_INVALIDATION_BOUNDARY"],98);self.assertEqual(x["OUTER_OF_BOTH"],98)
 def test_short_stop_outer_is_farther_above(self):
  r={"side":"SHORT","family":"RESISTANCE_REJECTION","boundary_side":"UPPER","frozen_lower_boundary":"95","frozen_upper_boundary":"102"}
  x=m.stop_levels(r,{"high":101})
  self.assertEqual(x["OUTER_OF_BOTH"],102)
 def test_failed_lower_breakdown_long_invalidates_lower(self):
  r={"side":"LONG","family":"FAILED_BREAKOUT_REVERSAL","boundary_side":"LOWER","frozen_lower_boundary":"90","frozen_upper_boundary":"100"}
  self.assertEqual(m.stop_levels(r,{"low":92})["FAMILY_INVALIDATION_BOUNDARY"],90)
 def test_failed_upper_breakout_short_invalidates_upper(self):
  r={"side":"SHORT","family":"FAILED_BREAKOUT_REVERSAL","boundary_side":"UPPER","frozen_lower_boundary":"90","frozen_upper_boundary":"100"}
  self.assertEqual(m.stop_levels(r,{"high":98})["FAMILY_INVALIDATION_BOUNDARY"],100)
 def test_upper_breakout_long_invalidation(self):
  r={"side":"LONG","family":"BREAKOUT_CONTINUATION","boundary_side":"UPPER","frozen_lower_boundary":"90","frozen_upper_boundary":"100"}
  self.assertEqual(m.stop_levels(r,{"low":101})["FAMILY_INVALIDATION_BOUNDARY"],100)
 def test_lower_breakout_short_invalidation(self):
  r={"side":"SHORT","family":"BREAKOUT_CONTINUATION","boundary_side":"LOWER","frozen_lower_boundary":"90","frozen_upper_boundary":"100"}
  self.assertEqual(m.stop_levels(r,{"high":89})["FAMILY_INVALIDATION_BOUNDARY"],90)
 def test_breakout_measured_move(self):
  r={"side":"LONG","family":"BREAKOUT_CONTINUATION","boundary_side":"UPPER","frozen_lower_boundary":"90","frozen_upper_boundary":"100"}
  self.assertEqual(m.target_levels(r)["ONE_RANGE_WIDTH_MEASURED_MOVE"],110)
 def test_geometry_rejects_stop_wrong_side(self):
  self.assertEqual(m.geometry(100,"LONG",101,110)["status"],"STOP_NOT_BEYOND_ENTRY")
 def test_geometry_is_not_pnl(self):
  x=m.geometry(100,"LONG",95,110)
  self.assertEqual(x["status"],"VALID_GEOMETRY_ONLY");self.assertAlmostEqual(x["reward_risk"],2)
 def test_target_wrong_side(self):
  self.assertEqual(m.geometry(100,"LONG",95,99)["status"],"TARGET_NOT_FAVOURABLE_FROM_ENTRY")
if __name__=="__main__":unittest.main()

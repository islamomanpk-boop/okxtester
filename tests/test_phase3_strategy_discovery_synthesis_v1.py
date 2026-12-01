import importlib.util
import pathlib
import unittest

P=pathlib.Path(__file__).resolve().parents[1]/"research"/"phase3_strategy_discovery_synthesis_v1.py"
spec=importlib.util.spec_from_file_location("p3discovery",P)
m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)

class StrategyDiscoveryTests(unittest.TestCase):
    def test_status_mapping(self):
        self.assertEqual(m.state("STOP_TOUCHED_EXECUTION_UNRESOLVED"),"STOP_FIRST")
        self.assertEqual(m.state("TARGET_TOUCHED_FILL_UNRESOLVED"),"TARGET_FIRST")
        self.assertEqual(m.state("NO_BARRIER_BY_240M"),"NO_BARRIER")
        self.assertEqual(m.state("EXPIRED_NO_TOUCH"),"NO_BARRIER")
    def test_unknown_status_rejected(self):
        with self.assertRaises(ValueError): m.state("UNKNOWN_STATUS")
    def test_uniform_cluster(self):
        self.assertEqual(m.cluster_state(["STOP_FIRST","STOP_FIRST"]),"STOP_FIRST")
    def test_mixed_cluster(self):
        self.assertEqual(m.cluster_state(["STOP_FIRST","TARGET_FIRST"]),"MIXED")
    def test_target_models_are_family_specific_and_frozen(self):
        self.assertEqual(m.TARGETS["BREAKOUT_CONTINUATION"],"ONE_RANGE_WIDTH_MEASURED_MOVE")
        self.assertEqual(m.TARGETS["RESISTANCE_REJECTION"],"RANGE_MIDPOINT")
    def test_e03_grouping_keeps_target_model_and_cluster(self):
        rows=[
          {"entry_method":"E3_3M_CONFIRM","stop_model":"OUTER_OF_BOTH","geometry_status":"VALID_GEOMETRY_ONLY","status":"STOP_TOUCHED_EXECUTION_UNRESOLVED","family":"RESISTANCE_REJECTION","asset":"BTC","side":"SHORT","target_model":"RANGE_MIDPOINT","candidate_id":"c1","overlap_cluster_id":"cl1"},
          {"entry_method":"E3_3M_CONFIRM","stop_model":"OUTER_OF_BOTH","geometry_status":"VALID_GEOMETRY_ONLY","status":"TARGET_TOUCHED_FILL_UNRESOLVED","family":"RESISTANCE_REJECTION","asset":"BTC","side":"SHORT","target_model":"RANGE_MIDPOINT","candidate_id":"c2","overlap_cluster_id":"cl1"}]
        candidates,clusters,summary=m.grouped_path(rows,"E03")
        self.assertEqual(len(candidates),1)
        self.assertEqual(candidates[0]["candidate_count"],2)
        self.assertEqual(len(clusters),1)
        self.assertEqual(clusters[0]["cluster_state"],"MIXED")
        self.assertEqual(summary[0]["mixed"],1)
    def test_e12_unfilled_lower_bound_is_not_a_position(self):
        row={"entry_method":"E1_SIGNAL_MIDPOINT","stop_model":"OUTER_OF_BOTH","geometry_status":"VALID_GEOMETRY_ONLY","fill_scenario":"UNFILLED_LOWER_BOUND","path_status":"ENTRY_NOT_FILLED_OR_UNRESOLVED","family":"SUPPORT_REJECTION","asset":"ETH","side":"LONG","target_model":"RANGE_MIDPOINT","candidate_id":"c1","overlap_cluster_id":"cl1"}
        candidates,clusters,summary=m.grouped_path([row],"E12")
        self.assertEqual(candidates,[]); self.assertEqual(clusters,[]); self.assertEqual(summary,[])

if __name__=="__main__": unittest.main()

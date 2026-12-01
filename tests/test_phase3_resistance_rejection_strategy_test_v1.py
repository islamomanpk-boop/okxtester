import sys
import unittest
from array import array
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"research"))
import phase3_resistance_rejection_strategy_test_v1 as strategy

class Bars:
    def __init__(self, rows):
        self.ts=array("q",[r[0] for r in rows])
        self.o=array("d",[r[1] for r in rows])
        self.h=array("d",[r[2] for r in rows])
        self.l=array("d",[r[3] for r in rows])
        self.c=array("d",[r[4] for r in rows])
    def index(self,ts):
        from bisect import bisect_left
        return bisect_left(self.ts,ts)

class StrategyTest(unittest.TestCase):
    def test_fixed_percentage_levels_are_common(self):
        v={"stop":"FIXED_0_75_PCT","target":"FIXED_1_50_PCT"}
        stop,target=strategy.levels(v,100.0,102.0,101.5)
        self.assertAlmostEqual(stop,100.75)
        self.assertAlmostEqual(target,98.5)

    def test_structural_outer_stop_and_r_target(self):
        v={"stop":"OUTER_OF_BOTH","target":"1R"}
        stop,target=strategy.levels(v,100.0,102.0,101.5)
        self.assertEqual(stop,102.0)
        self.assertEqual(target,98.0)

    def test_invalid_short_stop_geometry_is_not_repaired(self):
        v={"stop":"UPPER_BOUNDARY","target":"1R"}
        self.assertIsNone(strategy.levels(v,100.0,102.0,99.0))

    def test_three_minute_confirmation_uses_completed_close(self):
        rows=[]
        start=15*strategy.MINUTE
        vals=[100.0,99.0,98.0]
        for j,close in enumerate(vals):
            ts=start+j*strategy.MINUTE
            rows.append((ts,99.5,100.0,97.5,close))
        rows.append((start+3*strategy.MINUTE,98.0,98.5,97.5,98.0))
        b=Bars(rows)
        row={"signal_available_at_ts_ms":str(start),"expiry_ts_ms":"NOT_APPLICABLE","side":"SHORT"}
        result=strategy.confirmation_entry(b,row,99.0)
        self.assertEqual(result["status"],"CONFIRMED")
        self.assertEqual(result["entry_ts"],start+3*strategy.MINUTE)
        self.assertEqual(result["raw_entry"],98.0)

    def test_short_stop_wins_same_minute_collision(self):
        b=Bars([(0,100.0,101.2,98.8,100.0)])
        result=strategy.simulate(b,0,0,100.0,101.0,99.0,1000.0)
        self.assertEqual(result["status"],"TRADE")
        self.assertEqual(result["exit_reason"],"STOP")
        self.assertGreater(result["fees"],0)
        self.assertGreater(result["slippage_cost"],0)

    def test_short_target_hit(self):
        b=Bars([(0,100.0,100.5,98.8,99.0)])
        result=strategy.simulate(b,0,0,100.0,101.0,99.0,1000.0)
        self.assertEqual(result["exit_reason"],"TARGET")

    def test_fixed_horizon_exit(self):
        rows=[(i*strategy.MINUTE,100.0,100.2,99.8,100.0) for i in range(240)]
        b=Bars(rows)
        result=strategy.simulate(b,0,0,100.0,110.0,90.0,1000.0)
        self.assertEqual(result["exit_reason"],"TIME_EXIT_240M")
        self.assertEqual(result["holding_minutes"],240)

    def test_data_gap_censors_instead_of_bridging(self):
        rows=[(0,100.0,100.2,99.8,100.0),(2*strategy.MINUTE,100.0,100.2,99.8,100.0)]
        b=Bars(rows)
        result=strategy.simulate(b,0,0,100.0,110.0,90.0,1000.0)
        self.assertEqual(result["status"],"CENSORED_DATA_GAP")

if __name__=="__main__":
    unittest.main()

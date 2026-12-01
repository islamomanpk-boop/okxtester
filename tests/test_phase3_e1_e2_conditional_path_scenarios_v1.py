import importlib.util
import pathlib
import unittest

P = pathlib.Path(__file__).resolve().parents[1] / "research" / "phase3_e1_e2_conditional_path_scenarios_v1.py"
spec = importlib.util.spec_from_file_location("e12path", P)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

class FakeBars:
    def __init__(self, rows):
        self.ts=[r[0] for r in rows]; self.open=[r[1] for r in rows]
        self.high=[r[2] for r in rows]; self.low=[r[3] for r in rows]
    def index(self, ts):
        import bisect
        return bisect.bisect_left(self.ts,ts)

class ConditionalPathTests(unittest.TestCase):
    def setUp(self): self.t=60_000
    def test_touch_candle_is_excluded(self):
        b=FakeBars([(self.t,100,120,80),(self.t+60_000,100,102,99),(self.t+120_000,100,111,99)])
        r=m.scan_after_touch_candle(b,self.t,"LONG",95,110,self.t+180_000)
        self.assertEqual(r["path_status"],"TARGET_TOUCHED_FILL_UNRESOLVED")
        self.assertEqual(r["event_ts_ms"],self.t+120_000)
    def test_stop_gap_after_touch(self):
        b=FakeBars([(self.t+60_000,94,96,93)])
        r=m.scan_after_touch_candle(b,self.t,"LONG",95,110,self.t+120_000)
        self.assertEqual(r["path_status"],"STOP_GAP_OPEN")
    def test_target_gap_after_touch(self):
        b=FakeBars([(self.t+60_000,111,113,109)])
        r=m.scan_after_touch_candle(b,self.t,"LONG",95,110,self.t+120_000)
        self.assertEqual(r["path_status"],"TARGET_GAP_OPEN_FILL_UNRESOLVED")
    def test_same_bar_ambiguity(self):
        b=FakeBars([(self.t+60_000,100,111,94)])
        r=m.scan_after_touch_candle(b,self.t,"LONG",95,110,self.t+120_000)
        self.assertEqual(r["path_status"],"SAME_BAR_STOP_TARGET_AMBIGUOUS")
    def test_stop_touch(self):
        b=FakeBars([(self.t+60_000,100,102,94)])
        r=m.scan_after_touch_candle(b,self.t,"LONG",95,110,self.t+120_000)
        self.assertEqual(r["path_status"],"STOP_TOUCHED_EXECUTION_UNRESOLVED")
    def test_target_touch(self):
        b=FakeBars([(self.t+60_000,100,111,99)])
        r=m.scan_after_touch_candle(b,self.t,"LONG",95,110,self.t+120_000)
        self.assertEqual(r["path_status"],"TARGET_TOUCHED_FILL_UNRESOLVED")
    def test_data_gap_censored(self):
        b=FakeBars([(self.t+60_000,100,102,99),(self.t+180_000,100,102,99)])
        r=m.scan_after_touch_candle(b,self.t,"LONG",95,110,self.t+240_000)
        self.assertEqual(r["path_status"],"CENSORED_DATA_GAP")
    def test_no_next_minute_censored(self):
        b=FakeBars([(self.t+120_000,100,102,99)])
        r=m.scan_after_touch_candle(b,self.t,"LONG",95,110,self.t+180_000)
        self.assertEqual(r["path_status"],"CENSORED_NO_NEXT_MINUTE")
    def test_expiry_caps_followup(self):
        b=FakeBars([(self.t+60_000,100,102,99),(self.t+120_000,100,102,99)])
        r=m.scan_after_touch_candle(b,self.t,"LONG",95,110,self.t+180_000)
        self.assertEqual(r["path_status"],"EXPIRED_NO_BARRIER")
    def test_no_touch_horizon(self):
        b=FakeBars([(self.t+i*60_000,100,102,99) for i in range(1,240)])
        r=m.scan_after_touch_candle(b,self.t,"LONG",95,110,self.t+m.MAX_HORIZON_MS)
        self.assertEqual(r["path_status"],"NO_BARRIER_BY_240M")

if __name__ == "__main__": unittest.main()

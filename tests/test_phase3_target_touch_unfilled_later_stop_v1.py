import importlib.util
import pathlib
import unittest

P = pathlib.Path(__file__).resolve().parents[1] / "research" / "phase3_target_touch_unfilled_later_stop_v1.py"
s = importlib.util.spec_from_file_location("targetfollow", P)
m = importlib.util.module_from_spec(s)
s.loader.exec_module(m)

class Fake:
    def __init__(self, rows):
        self.ts = [r[0] for r in rows]
        self.open = [r[1] for r in rows]
        self.high = [r[2] for r in rows]
        self.low = [r[3] for r in rows]
    def index(self, t):
        import bisect
        return bisect.bisect_left(self.ts, t)

class FollowupTests(unittest.TestCase):
    def setUp(self): self.t = 60_000
    def test_later_stop_touch_long(self):
        b = Fake([(self.t+60_000,100,102,99),(self.t+120_000,100,101,94)])
        self.assertEqual(m.scan_later_stop(b,self.t,self.t+180_000,"LONG",95)["status"],
                         "STOP_TOUCHED_AFTER_TARGET_UNFILLED")
    def test_later_stop_touch_short(self):
        b = Fake([(self.t+60_000,100,106,99)])
        self.assertEqual(m.scan_later_stop(b,self.t,self.t+120_000,"SHORT",105)["status"],
                         "STOP_TOUCHED_AFTER_TARGET_UNFILLED")
    def test_gap_through_stop(self):
        b = Fake([(self.t+60_000,94,97,93)])
        self.assertEqual(m.scan_later_stop(b,self.t,self.t+120_000,"LONG",95)["status"],
                         "STOP_GAP_AFTER_TARGET_UNFILLED")
    def test_exact_open_stop(self):
        b = Fake([(self.t+60_000,95,97,94)])
        self.assertEqual(m.scan_later_stop(b,self.t,self.t+120_000,"LONG",95)["status"],
                         "STOP_OPEN_TOUCH_AFTER_TARGET_UNFILLED")
    def test_no_later_stop(self):
        b = Fake([(self.t+i*60_000,100,102,99) for i in (2,3)])
        self.assertEqual(m.scan_later_stop(b,self.t,self.t+180_000,"LONG",95)["status"],
                         "NO_LATER_STOP_BY_WINDOW_END")
    def test_same_target_candle_excluded(self):
        b = Fake([(self.t,100,106,94),(self.t+60_000,100,102,99)])
        self.assertEqual(m.scan_later_stop(b,self.t,self.t+120_000,"LONG",95)["status"],
                         "NO_LATER_STOP_BY_WINDOW_END")
    def test_data_gap_censored(self):
        b = Fake([(self.t+60_000,100,102,99),(self.t+180_000,100,102,99)])
        self.assertEqual(m.scan_later_stop(b,self.t,self.t+240_000,"LONG",95)["status"],
                         "CENSORED_DATA_GAP")
    def test_no_followup_window(self):
        b = Fake([])
        self.assertEqual(m.scan_later_stop(b,self.t,self.t+60_000,"LONG",95)["status"],
                         "NO_FOLLOWUP_WINDOW_AFTER_TARGET_TOUCH")

if __name__ == "__main__": unittest.main()

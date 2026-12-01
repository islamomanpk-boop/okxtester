import unittest
import numpy as np
import pandas as pd
from research.phase4_choppy_high_vol_causal_structure_v1 import (
    MINUTE_MS, BAR_MS, structure_labels, regime_metrics, label_regimes,
    measure_path, first_passage, count_state_runs,
)

class Phase4Tests(unittest.TestCase):
    def test_pivot_waits_for_two_right_bars_and_is_strict(self):
        n=9; ts=np.arange(n,dtype=np.int64)*BAR_MS
        hi=np.array([5,6,10,6,5,6,7,6,5],float)
        lo=np.array([8,7,6,7,8,7,6,7,8],float)
        x=structure_labels(hi,lo,ts,BAR_MS)
        self.assertIsNone(x.iloc[3].high_pivot_1_ts_ms)
        self.assertEqual(x.iloc[4].high_pivot_1_ts_ms,int(ts[2]))
        hi[3]=10
        tied=structure_labels(hi,lo,ts,BAR_MS)
        self.assertTrue(pd.isna(tied.iloc[4].high_pivot_1_ts_ms))

    def test_four_state_structure(self):
        ts=np.arange(18,dtype=np.int64)*BAR_MS
        hi=np.full(18,5.); lo=np.full(18,4.)
        hi[[2,6,10,14]]=[10,11,12,13]; lo[[4,8,12,16]]=[2,3,4,5]
        x=structure_labels(hi,lo,ts,BAR_MS)
        self.assertEqual(x.iloc[-1].structure_state,"BULLISH_STRUCTURE")
        hi[[2,6,10,14]]=[13,12,11,10]; lo[[4,8,12,16]]=[5,4,3,2]
        x=structure_labels(hi,lo,ts,BAR_MS)
        self.assertEqual(x.iloc[-1].structure_state,"BEARISH_STRUCTURE")
        hi[[2,6,10,14]]=[10,12,11,13]; lo[[4,8,12,16]]=[2,4,3,5]
        x=structure_labels(hi,lo,ts,BAR_MS)
        self.assertEqual(x.iloc[-1].structure_state,"NEUTRAL_STRUCTURE")
        self.assertEqual(x.iloc[0].structure_state,"INSUFFICIENT_STRUCTURE")

    def test_efficiency_ratio_formula_and_zero_denominator(self):
        c=np.array([100.,101.,100.,101.,100.])
        m=regime_metrics(c)
        self.assertAlmostEqual(m.iloc[4].er,0.0)
        z=regime_metrics(np.full(26,100.))
        self.assertEqual(z.iloc[24].er,0.0)
        boundary=regime_metrics(np.array([100.,101.,100.,101.,100.]))
        self.assertLessEqual(boundary.iloc[4].er,0.25)

    def test_population_rv_and_prior_540_excludes_current(self):
        # 565 closes => 564 returns, first RV at index 24 and 540 prior RV values at index 564.
        r=np.tile(np.array([0.001,-0.001]),282)
        c=100*np.exp(np.r_[0,np.cumsum(r)])
        m=regime_metrics(c)
        self.assertTrue(np.isnan(m.iloc[563].rv_threshold))
        self.assertTrue(np.isfinite(m.iloc[564].rv_threshold))
        expected=np.std(np.diff(np.log(c))[540:564],ddof=0)
        self.assertAlmostEqual(m.iloc[564].rv,expected)
        prior=m.rv.iloc[24:564].to_numpy()
        self.assertAlmostEqual(m.iloc[564].rv_threshold,np.quantile(prior,.75,method="linear"))

    def test_insufficient_history_is_explicit(self):
        c=np.linspace(100,120,100)
        m=regime_metrics(c)
        self.assertTrue((m.regime=="INSUFFICIENT_HISTORY").all())

    def test_future_withholding_does_not_change_past_metrics(self):
        c=100*np.exp(np.cumsum(np.r_[0,np.tile([.001,-.001],300)]))
        full=regime_metrics(c); cut=regime_metrics(c[:565])
        for col in ("er","rv","rv_threshold","rv_percentile_rank","regime"):
            a,b=full.iloc[564][col],cut.iloc[564][col]
            if pd.isna(a): self.assertTrue(pd.isna(b))
            else: self.assertEqual(a,b)

    def test_next_minute_reference_and_incomplete_horizon(self):
        n=30; ts=np.arange(n,dtype=np.int64)*MINUTE_MS
        minute=pd.DataFrame({"ts":ts,"open":np.full(n,100.),"high":np.full(n,101.),
          "low":np.full(n,99.),"close":np.full(n,100.),"vol":np.ones(n)})
        x=measure_path("BTC","BTC-CHOP-1",minute,5,4)
        self.assertEqual(x["reference_ts_ms"],int(ts[5]))
        self.assertFalse(x["horizon_complete"])
        self.assertEqual(x["observed_minutes"],25)

    def test_up_down_excursions_and_first_passage_are_separate(self):
        ts=np.arange(8,dtype=np.int64)*MINUTE_MS
        hi=np.full(8,100.2); lo=np.full(8,99.8)
        hi[2]=102.; lo[3]=94.
        x=first_passage(hi,lo,ts,100.,int(ts[0]))
        self.assertEqual(x["first_up_1pct_minutes"],2)
        self.assertEqual(x["first_down_5pct_minutes"],3)

    def test_episode_boundaries_and_insufficient_breaks(self):
        labels=["NOT_CHOPPY_HIGH_VOL","CHOPPY_HIGH_VOL","CHOPPY_HIGH_VOL",
                "INSUFFICIENT_HISTORY","CHOPPY_HIGH_VOL","NOT_CHOPPY_HIGH_VOL"]
        starts=[i for i,v in enumerate(labels) if v=="CHOPPY_HIGH_VOL" and (i==0 or labels[i-1]!="CHOPPY_HIGH_VOL")]
        self.assertEqual(starts,[1,4])
        self.assertEqual(count_state_runs(labels,"INSUFFICIENT_HISTORY"),1)

if __name__=="__main__": unittest.main()

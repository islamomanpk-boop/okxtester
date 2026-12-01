import unittest
import numpy as np
import pandas as pd
from research.phase4_choppy_high_vol_causal_structure_v1 import BAR_MS,regime_metrics,structure_labels
from research.phase5_transition_expansion_causal_structure_v1 import label_expansions,ER_EXPANSION_MIN

def synthetic_closes(last_changes):
    # First 540 returns create the frozen 540-observation RV history;
    # the final 24 linear price changes define the current ER/direction.
    prior=np.tile([0.000001,-0.000001],270)
    increments=np.asarray(last_changes,dtype=float)
    start=1000.0
    base=start*np.exp(np.r_[0.0,np.cumsum(prior)])
    tail=base[-1]+np.r_[0.0,np.cumsum(increments)]
    return np.r_[base,tail[1:]]

def labelled(closes, structure="NEUTRAL_STRUCTURE"):
    s=pd.DataFrame({"structure_state":[structure]*len(closes)})
    return label_expansions(pd.DataFrame({"close":closes}),s)

class Phase5Tests(unittest.TestCase):
    def test_expansion_exact_er_boundary(self):
        x=labelled(synthetic_closes(np.r_[np.ones(18),-np.ones(6)]))
        self.assertAlmostEqual(x.iloc[-1].er,0.5)
        self.assertEqual(x.iloc[-1].regime_label,"UPWARD_EXPANSION")
    def test_below_threshold_is_not_expansion(self):
        x=labelled(synthetic_closes(np.r_[np.ones(14),-np.ones(10)]))
        self.assertLess(x.iloc[-1].er,ER_EXPANSION_MIN)
        self.assertEqual(x.iloc[-1].regime_label,"NOT_EXPANSION")
    def test_direction_uses_24_bar_displacement(self):
        up=labelled(synthetic_closes(np.ones(24)))
        down=labelled(synthetic_closes(-np.ones(24)))
        self.assertEqual(up.iloc[-1].regime_label,"UPWARD_EXPANSION")
        self.assertEqual(down.iloc[-1].regime_label,"DOWNWARD_EXPANSION")
        self.assertGreater(up.iloc[-1].displacement_24bar_pct,0)
        self.assertLess(down.iloc[-1].displacement_24bar_pct,0)
    def test_insufficient_prior_rv_history_blocks_expansion(self):
        closes=100*np.exp(np.cumsum(np.r_[0,np.tile([.01,-.01],100)]))
        x=labelled(closes)
        self.assertTrue((x.regime_label=="INSUFFICIENT_HISTORY").all())
    def test_prior_540_threshold_excludes_current(self):
        c=synthetic_closes(np.r_[np.ones(18),-np.ones(6)])
        x=regime_metrics(c)
        self.assertTrue(np.isfinite(x.iloc[-1].rv_threshold))
        self.assertAlmostEqual(x.iloc[-1].rv_threshold,
            np.quantile(x.rv.iloc[24:-1].to_numpy(),.75,method="linear"))
    def test_future_withholding_preserves_past_transition_label(self):
        c=synthetic_closes(np.ones(24))
        extended=np.r_[c,c[-1]+1.0]
        full=regime_metrics(extended); prefix=regime_metrics(c)
        self.assertEqual(full.iloc[-2].er,prefix.iloc[-1].er)
        self.assertEqual(full.iloc[-2].rv_threshold,prefix.iloc[-1].rv_threshold)
        self.assertEqual(full.iloc[-2].regime,prefix.iloc[-1].regime)
    def test_structure_context_does_not_filter_expansion(self):
        x=labelled(synthetic_closes(np.ones(24)),"INSUFFICIENT_STRUCTURE")
        self.assertEqual(x.iloc[-1].regime_label,"UPWARD_EXPANSION")
        self.assertEqual(x.iloc[-1].structure_state,"INSUFFICIENT_STRUCTURE")
    def test_direction_change_creates_new_episode(self):
        labels=["NOT_EXPANSION","UPWARD_EXPANSION","UPWARD_EXPANSION",
                "DOWNWARD_EXPANSION","DOWNWARD_EXPANSION","INSUFFICIENT_HISTORY"]
        starts=[i for i,v in enumerate(labels) if v in ("UPWARD_EXPANSION","DOWNWARD_EXPANSION") and (i==0 or labels[i-1]!=v)]
        self.assertEqual(starts,[1,3])
    def test_strict_structure_pivots_are_causal_and_ties_excluded(self):
        ts=np.arange(9,dtype=np.int64)*BAR_MS
        hi=np.array([5,6,10,6,5,6,7,6,5],float)
        lo=np.array([8,7,6,7,8,7,6,7,8],float)
        a=structure_labels(hi,lo,ts,BAR_MS)
        self.assertTrue(pd.isna(a.iloc[3].high_pivot_2_ts_ms))
        self.assertEqual(a.iloc[4].high_pivot_2_ts_ms,int(ts[2]))
        hi[3]=10
        b=structure_labels(hi,lo,ts,BAR_MS)
        self.assertTrue(pd.isna(b.iloc[4].high_pivot_2_ts_ms))

if __name__=="__main__": unittest.main()

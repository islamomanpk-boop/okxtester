# Phase 3 Family × Asset × Side Cluster Path Review — 2026-12-01

**Status:** SUCCESS — dependence-aware descriptive review of existing path outputs. Fixed stop model: OUTER_OF_BOTH for comparability with the prior cluster rollup; this does not select that stop as a strategy choice.

## 1. Reproducibility

- GitHub Actions [run 46570236987](https://github.com/islamomanpk-boop/okxtester/actions/runs/46570236987) — SUCCESS; 8/8 classification tests passed.
- Frozen inputs checksum-verified: E0/E3 path artifact 15412151006 and E1/E2 conditional path artifact 15448839765.
- Output artifact: 15449861660, ZIP SHA-256 eeda3df0352ec983cedf1928913d14ff677b2f6148277d4239d18997a876f748.
- Output: 208 family × asset × side × method/scenario cells, with cluster outcomes retained.
- Script: research/phase3_family_asset_cluster_path_review_v1.py; tests: tests/test_phase3_family_asset_cluster_path_review_v1.py; workflow: .github/workflows/phase3-family-asset-cluster-path-review.yml.

## 2. Mixed-within-cluster counts

| Method / scenario | Cluster-combination units | Mixed within cluster | Mixed share |
|---|---:|---:|---:|
| E0 immediate reference | 2,174 | 739 | 34.0% |
| E3 completed 3m | 1,999 | 603 | 30.2% |
| E3 completed 5m | 1,967 | 581 | 29.5% |
| E1 midpoint — touch upper bound | 1,207 | 201 | 16.7% |
| E1 midpoint — penetration proxy | 1,161 | 183 | 15.8% |
| E2 boundary — touch upper bound | 664 | 50 | 7.5% |
| E2 boundary — penetration proxy | 535 | 30 | 5.6% |

Cluster-combination units are keyed by method/scenario × family × asset × side × target model × overlap cluster. They are not unique independent market events. E1/E2 have fewer combinations because fewer candidates achieved the conditional fill proxy and valid geometry.

## 3. Cells with the largest mixed proportions

- E0 failed-breakout reversal, BTC SHORT: 37 mixed of 77 cluster-combination units (48.1%).
- E3 3m resistance rejection, BTC SHORT: 41/91 (45.1%).
- E0 support rejection, AVAX LONG: 45/100 (45.0%).
- E0 support rejection, DOGE LONG: 35/78 (44.9%).
- E0 support rejection, ETH LONG: 39/90 (43.3%).

These are review priorities, not exclusions or strategy rankings. The cases span several assets and families; no single cell should be generalized to the whole asset or family.

## 4. Interpretation and disposition

- Mixed outcomes remain material in E0/E3 overlap clusters; repeated candidates should not be treated as independent evidence.
- E1/E2 mixed counts are lower in absolute terms partly because the proxy-fill and valid-geometry subsets are smaller; the percentages are not directly comparable across entry methods.
- The review preserves family, asset, side and target-model splits, while retaining the earlier E2 family-invalidation geometry incompatibility.
- No PnL, win rate, expectancy, drawdown, profitability, strategy selection or Gate closeout.
- Gate 0 remains CONDITIONAL HOLD; Gate 2/3 are not formally closed.

**Next:** freeze the entry/path exploration and prepare a Phase 3 evidence-and-readiness matrix: what is completed, what is only descriptive, which Gate 0 items remain materially open, and what minimum work is still necessary before Phase 3 can be accepted. Do not add more variants without a specific material question.
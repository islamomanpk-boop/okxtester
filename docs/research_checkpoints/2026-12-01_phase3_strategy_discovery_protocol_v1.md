# Phase 3 Strategy Discovery Protocol V1

**Date:** 2026-12-01  
**Status:** FROZEN EXPLORATORY PROTOCOL — outcome review may begin only after this commit  
**Canonical repository/ref:** `islamomanpk-boop/okxtester@price-action-v1`  
**Scope:** Phase 3 Sideways / Range; research discovery only

## 1. Research question

Do any of the four already-defined Phase 3 price-action families show a sufficiently repeatable, cross-asset and dependence-aware gross price-path opportunity to justify a narrowly specified follow-up study?

This is a discovery screen, not a profitability test, strategy ranking, or authorization to trade.

## 2. Families and directional hypotheses

Evaluate each family separately; do not pool families into a single strategy.

1. **Breakout continuation** — a confirmed range-boundary break may continue in the breakout direction rather than promptly return inside the range.
2. **Failed-breakout reversal** — a failed break followed by causal reclaim/re-entry may produce a reversal path in the opposite direction.
3. **Resistance rejection** — a confirmed rejection at resistance may produce a short-side downside path.
4. **Support rejection** — a confirmed rejection at support may produce a long-side upside path.

These are hypotheses, not expected outcomes. Counter-evidence and null results must be reported.

## 3. Frozen population and evidence

- Assets: BTC, ETH, SOL, DOGE, AVAX. LINK remains excluded.
- Use the canonical frozen G0-05 candidate ledger: 4,947 total rows, 2,856 eligible candidate IDs. Do not regenerate, re-label, or expand this population.
- Preserve the four candidate families and their existing directional labels.
- Use only already-produced, versioned Phase 3 evidence for this first discovery screen:
  - frozen candidate ledger and source/event identifiers;
  - entry-opportunity / delay and waiting-path outputs;
  - stop/target OHLC path feasibility outputs;
  - E1/E2 conditional-path scenario outputs;
  - target-unfilled counterfactual output;
  - family × asset × side × overlap-cluster path review.
- Existing artifacts are identified in the project control center and the 2026-12-01 scenario comparison/closeout checkpoints. Record exact workflow run, artifact ID, archive checksum, script revision and input artifact provenance in the results report.
- No new market data, account data, fee/funding audit, L2 replay, or candidate reconstruction is authorized by this protocol.

## 4. Units and dependence

Report at minimum:
- candidate IDs represented;
- distinct source events where available;
- overlap clusters;
- asset and side coverage;
- candidate-level outcome mix;
- overlap-cluster outcome mix and within-cluster mixed outcomes.

Candidates, geometry variants, target variants, and cluster memberships are not independent trades. Never use geometry-row counts as independent sample size. Where a single market event contributes multiple candidates or variants, preserve the grouping and avoid double-counting it as independent evidence.

Do not describe a family as robust merely because pooled rows are numerous. Show per-asset and per-side coverage and identify concentration in individual clusters. Do not infer statistical significance from raw percentages.

## 5. Comparability and scenario boundaries

- Keep E0, E1, E2, E3-3m and E3-5m entry references separate.
- Keep E1/E2 fill assumptions separate: unfilled lower bound, touch upper bound, and penetration proxy. Touch/penetration is not a verified fill.
- E0/E3 path scans and E1/E2 post-touch scans have different start-time conventions; do not directly rank their percentages.
- Keep stop and target geometry labels explicit. The previously used OUTER_OF_BOTH stop is a fixed comparison scenario only, not a selected strategy stop.
- Report invalid geometry and excluded/unresolved cases; do not repair them by inventing prices or assumptions.
- OHLC stop/target touches do not establish intrabar order, queue position, execution price, partial fill, or actual order fill. Retain all previously documented ambiguity and gap limitations.

## 6. Discovery measures

For each family, asset, side, and available entry scenario, summarize only measures already present in frozen outputs:
- opportunity / reference availability and delay;
- entry-reference price displacement and waiting-path favourable/adverse excursion where defined;
- first barrier state (stop-first, target-first, no barrier/expiry, mixed cluster, ambiguous/censored);
- time-to-first-event where available;
- cluster consistency and asset concentration;
- sensitivity to the existing stop/target geometry variants, without selecting a winner from a post-hoc sweep.

No new parameter grid, threshold search, stop optimization, target optimization, or trade-management optimization is permitted in this discovery screen.

## 7. Decision criteria

A family may be labelled **FOLLOW-UP CANDIDATE** only if:
- the direction and event definition are causal under the frozen candidate contract;
- evidence exists in more than one asset and more than one independent overlap cluster;
- the apparent opportunity is not driven almost entirely by one asset, one side, or a small number of repeated clusters;
- the conclusion remains interpretable across the available scenario labels without treating unverified touch as fill;
- limitations and counter-evidence do not invalidate the proposed follow-up question.

A family is **WEAKENED / DO NOT PROMOTE** if the apparent opportunity is materially concentrated, inconsistent across assets/sides, dominated by adverse first events, or dependent on an unverified fill assumption.

A family is **UNRESOLVED** when available evidence cannot distinguish the competing explanations. Do not force a winner. These are qualitative screening decisions, not statistical significance tests.

## 8. Explicit exclusions

This protocol does not authorize or support:
- PnL, win rate, expectancy, realized R, drawdown, profitability, or live-readiness claims;
- strategy selection for deployment or portfolio combination;
- a claim that Gate 0 passed or Gates 2–7 are complete;
- verified fills, execution-grade replay, or historical account-specific cost attribution;
- final out-of-sample tuning or inspection of a reserved OOS set;
- repeated fee/funding/L2/source-provenance audits already covered by the accepted scope decision.

G0-03 and G0-08 remain unresolved; G0-07 and G0-09 are accepted only as research limitations. Gate 0 remains CONDITIONAL HOLD. Existing baseline costs may be mentioned as assumptions only, not used to claim net performance.

## 9. Stopping rule

Stop this discovery screen when all four families have a complete evidence table with candidate/cluster/asset/side denominators, scenario caveats, concentration checks, and an explicit disposition. Do not add entry variants or expand the cohort to obtain a preferred result.

If none qualifies, record that outcome and move to the user decision on restricted Phase 3 scope; do not invent additional tests. If one or more qualify, specify at most one narrowly bounded follow-up question per qualifying family, using existing data and frozen definitions. Any new test requires its own protocol before outcome inspection.

## 10. Expected practical consequence

The output will tell us whether Phase 3 contains one or more plausible price-action hypotheses worth a later execution-validation programme, which families should be deprioritized, and what remains unknowable under research-only evidence. It will not decide whether a strategy is profitable.

## 11. Required closeout

Publish a plain-language report and machine-readable summary containing:
- exact code/input/artifact provenance;
- family-by-family and asset/side/cluster evidence;
- denominators, missingness, invalid geometry and unresolved scenarios;
- contradictory findings and concentration risks;
- one disposition per family: FOLLOW-UP CANDIDATE, WEAKENED / DO NOT PROMOTE, or UNRESOLVED;
- no PnL/profitability claims;
- one recommended next research question or an explicit stop.

**Protocol freeze:** This document is the pre-analysis contract. Any material deviation requires a dated amendment committed before the affected outcome analysis.

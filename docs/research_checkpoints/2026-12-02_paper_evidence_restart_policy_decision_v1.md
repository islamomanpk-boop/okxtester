# Paper Evidence Restart Policy Decision V1

**Date:** 2026-12-02  
**Scope:** Prospective public-market evidence collector, Stage B  
**Decision:** Fail closed across an interrupted capture session. No automatic continuation or reconstruction of in-memory compacted buckets in V1.

## Why this is the safe V1 choice

The compacted collector holds pending ticker buckets, trade aggregates, and trade-ID deduplication state in memory. A process crash can destroy that state. Restoring only part of it could duplicate trades, omit observations, or make an incomplete interval appear continuous.

A checkpoint implementation is not accepted until it can prove that the restored state is complete, integrity-protected, bounded, and equivalent to uninterrupted processing. A best-effort checkpoint is not sufficient evidence.

## V1 restart rules

1. Every capture run must have a unique session identity and explicit start/completion lifecycle evidence.
2. A session without a verified completion record is interrupted/incomplete, not successful.
3. A subsequent run starts a new session. It must not silently resume the old compactor buffers or claim coverage through the downtime.
4. The interruption boundary is an explicit coverage gap. Missing market observations are not backfilled or synthesized.
5. Existing ledger files remain immutable evidence. No automatic truncation, repair, deletion, or rewriting is permitted.
6. Any damaged ledger tail is preserved unchanged and quarantined for a separate forensic recovery procedure.
7. Session identity, lifecycle state, and interruption detection must be tested against abrupt process termination before any unattended capture is considered.

## Deferred checkpoint requirements

A later checkpoint design may be considered only if it includes:
- versioned state schema and strict validation;
- atomic checkpoint replacement with file and directory durability where supported;
- binding to the exact capture session and last committed evidence position;
- complete pending ticker/trade buckets and deduplication state;
- explicit handling of replayed/overlapping trade messages;
- crash-injection tests at each persistence boundary;
- equivalence tests against uninterrupted processing;
- resource and storage accounting within the configured ceiling.

## Operational boundary

This decision does not authorize scheduled or persistent capture, 30-day observation, paper candidates, paper orders, simulated fills, or live/demo trading. The current bounded pilot remains an engineering test only. Stage D paper-order rules remain a separate prerequisite.

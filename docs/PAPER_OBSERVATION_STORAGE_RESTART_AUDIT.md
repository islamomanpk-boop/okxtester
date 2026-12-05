# Paper Observation — Storage and Restart Safeguard Audit

Date: 2026-12-05  
Branch: `paper-observation-v2`

## Reviewed components

- `src/paper_observation_storage_guard.py`
- `src/paper_observation_restart_recovery.py`
- `src/paper_observation_segment_lifecycle.py`
- `src/paper_observation_manifest_chain.py`
- `src/okx_public_market_observation_collector.py`
- Corresponding offline unit tests

## Verified design properties

1. **Bounded capture:** requested duration is constrained to 30–600 seconds. The writer enforces a per-segment byte ceiling before writing each JSONL record.
2. **Disk protection:** when thresholds are configured, each record write checks filesystem free space. Reaching the hard threshold stops capture; an unavailable disk-space check also stops the write.
3. **Durability:** each JSONL record is flushed; segment close calls `fsync`. Manifest is flushed and synced before the daily chain append and lifecycle-marker finalization.
4. **Incomplete-segment visibility:** an `.inprogress` marker is created for a segment. Normal finalization requires both raw segment and manifest. Failed finalization restores/retains the marker.
5. **Manifest chain:** daily append validates the existing chain and uses a file lock; append flushes and syncs the chain file.
6. **Restart helper boundary:** restart records link identities of finalized files and reject reuse of the same segment path. This is an offline record helper, not an automated crash-recovery supervisor.

## Remaining operational limitations

- The process/feed health helper is a pure assessment function; no external watchdog currently supervises a live process or sends alerts.
- The storage guard returns `LOW_SPACE` before the hard stop, but no notification sender is wired to that state. The collector continues until the hard free-space threshold is reached.
- A forced kill or power loss can bypass normal close/manifest/chain creation. The incomplete marker is the recovery signal; automatic reconstruction is not implemented.
- Segment filenames have UTC-second precision. A second invocation in the same output directory within the same second fails safely on exclusive file creation rather than overwriting, but there is no automatic unique-name retry.
- A real filesystem pressure test, forced-kill recovery test, and multi-process contention test have not been run against an actual capture directory.
- Existing unit tests are offline/synthetic. They verify guard decisions and helper behavior, not actual VPS disk behavior or long-running process supervision.

## Readiness decision

Status: **OFFLINE SAFEGUARD CONTRACTS TESTED; OPERATIONAL WATCHDOG AND REAL-FILESYSTEM VALIDATION OPEN.**

The safeguards are adequate to proceed to a separately authorized, bounded smoke-capture readiness review, provided the run uses conservative byte and disk reserves and an operator can inspect the output immediately afterward. This audit does not authorize unattended or sustained capture.

## Required checks before any bounded smoke capture

1. Confirm the target filesystem's current free space and set conservative `--min-free-bytes` and `--hard-free-bytes` values.
2. Use a fresh output directory and a short bounded duration; preserve all output files.
3. After capture, verify raw file SHA/size against the manifest, daily chain integrity, marker absence on successful finalization, and raw reconciliation results.
4. If the process is interrupted, treat the marker as incomplete; do not rename, delete, or silently accept that segment.
5. Review actual event rates and bytes/second before estimating any longer retention budget.

No network connection, capture, process supervision, deletion, or persistent service was started during this audit.

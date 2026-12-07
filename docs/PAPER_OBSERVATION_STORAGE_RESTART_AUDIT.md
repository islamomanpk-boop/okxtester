# Paper Observation — Storage and Restart Safeguard Audit

Date: 2026-12-05  
Branch: \`paper-observation-v2\`

## Reviewed components

- \`src/paper_observation_storage_guard.py\`
- \`src/paper_observation_restart_recovery.py\`
- \`src/paper_observation_segment_lifecycle.py\`
- \`src/paper_observation_manifest_chain.py\`
- \`src/okx_public_market_observation_collector.py\`
- Corresponding offline unit tests

## Verified design properties

1. **Bounded capture:** requested duration is constrained to 30–600 seconds. The writer enforces a per-segment byte ceiling before writing each JSONL record.
2. **Disk protection:** when thresholds are configured, each record write checks filesystem free space. Reaching the hard threshold stops capture; an unavailable disk-space check also stops the write.
3. **Durability:** each JSONL record is flushed; segment close calls \`fsync\`. Manifest is flushed and synced before the daily chain append and lifecycle-marker finalization.
4. **Incomplete-segment visibility:** an \`.inprogress\` marker is created for a segment. Normal finalization requires both raw segment and manifest. Failed finalization restores/retains the marker.
5. **Manifest chain:** daily append validates the existing chain and uses a file lock; append flushes and syncs the chain file.
6. **Restart helper boundary:** restart records link identities of finalized files and reject reuse of the same segment path. This is an offline record helper, not an automated crash-recovery supervisor.

## Remaining operational limitations

- The process/feed health helper is a pure assessment function; no external watchdog currently supervises a live process or sends alerts.
- The storage guard returns \`LOW_SPACE\` before the hard stop, but no notification sender is wired to that state. The collector continues until the hard free-space threshold is reached.
- A forced kill or power loss can bypass normal close/manifest/chain creation. The incomplete marker is the recovery signal; automatic reconstruction is not implemented.
- Segment filenames have UTC-second precision. A second invocation in the same output directory within the same second fails safely on exclusive file creation rather than overwriting, but there is no automatic unique-name retry.
- A real filesystem pressure test and multi-process contention test have not been run against an actual capture directory.
- Existing unit tests are offline/synthetic. They verify guard decisions and helper behavior, not actual VPS disk behavior or long-running process supervision.

## Readiness decision

Status: **OFFLINE SAFEGUARD CONTRACTS TESTED; OPERATIONAL WATCHDOG AND REAL-FILESYSTEM VALIDATION OPEN.**

The safeguards are adequate to proceed to a separately authorized, bounded smoke-capture readiness review, provided the run uses conservative byte and disk reserves and an operator can inspect the output immediately afterward. This audit does not authorize unattended or sustained capture.

No network connection, capture, process supervision, deletion, or persistent service was started during this audit.

## Forced-kill integration test

Added \`src/test_paper_observation_forced_kill.py\` and wired it into \`.github/workflows/paper-observation-collector-tests.yml\`.

- The test launches only a tiny helper subprocess in a temporary directory on Linux.
- The helper creates an incomplete marker, writes and fsyncs a small partial JSONL file, then waits.
- The parent sends SIGKILL and verifies the process died, the partial bytes remain byte-for-byte unchanged, and the \`.inprogress\` marker remains.
- The test never launches the OKX collector, opens a network connection, accesses the VPS capture directories, or changes existing evidence.
- This proves crash visibility and preservation for the isolated lifecycle contract. It does **not** prove automatic recovery, collector-level crash behavior, actual VPS filesystem pressure handling, or unattended supervision.

Validation: **PASS** — GitHub Actions run [47855955587](https://github.com/islamomanpk-boop/okxtester/actions/runs/47855955587) completed successfully on commit \`f135dceaeef69163f117631d726587041213f864\`. Both compilation and the complete offline contract-test step passed.

## Passive watchdog snapshot (new)

Added \`src/paper_observation_watchdog.py\` and \`src/test_paper_observation_watchdog.py\`.

- Produces a **single read-only snapshot** for an explicitly supplied PID, raw JSONL path, disk path, and disk thresholds.
- Verifies that the PID command line contains the expected collector script name; checks the age of the last complete JSONL record using collector UTC timestamp fields; checks free space through \`shutil.disk_usage\`; and reads NTP synchronization through \`timedatectl\`.
- Reads at most the last 64 KiB of the raw file. If the final nonblank JSONL record is incomplete, malformed, lacks a supported timestamp, or has a future timestamp, the feed check fails closed.
- Reuses the existing pure storage/process assessment functions and emits a local alert payload only.
- Returns a nonzero exit code when a safe stop is recommended.
- Does not signal, stop, restart, launch, or connect to any process; does not send NTFY or other notifications; does not create files; and does not run periodically as a service.
- A process PID must be obtained and supplied by an operator; PID discovery/management and long-running scheduling are not implemented.

Example one-shot invocation (replace the PID and raw-file path with the active capture's actual values):

\`\`\`bash
python src/paper_observation_watchdog.py \\
  --pid 12345 \\
  --raw-file "$HOME/observation-output/market_events_ACTIVE.jsonl" \\
  --disk-path "$HOME" \\
  --min-free-bytes 13958643712 \\
  --hard-free-bytes 13958643712 \\
  --max-event-age-seconds 30
\`\`\`

The example is documentation only; it was not executed. Validation: **PASS** — GitHub Actions run [47857006901](https://github.com/islamomanpk-boop/okxtester/actions/runs/47857006901) completed successfully on commit `a051faec1e0948a546a9f9c3fd0b5c47f6c50b5`. Python compilation and the complete offline contract suite passed (83 tests). A subsequent documentation-only commit updated this audit.


## Market-data freshness correction (2026-12-07)

The one-shot watchdog freshness check now selects the latest `record_type=market_data` row in its bounded 64 KiB tail. A newer lifecycle/control/baseline/integrity row can no longer make a stalled market-data feed appear fresh. A tail with no market-data row fails closed. The final nonblank JSONL row must still parse as a JSON object; an incomplete final row remains a hard feed-health error.

Regression coverage includes a later lifecycle row masking an old market-data row, a control-only tail, and future timestamps. GitHub Actions run [47858112032](https://github.com/islamomanpk-boop/okxtester/actions/runs/47858112032) completed successfully on commit `a3a876661c7df1218f0c32cb43a14271b4c3856e`; compile and the complete offline suite passed (86 tests).

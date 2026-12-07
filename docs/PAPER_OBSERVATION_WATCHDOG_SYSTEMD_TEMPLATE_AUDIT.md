# Passive Paper Observation Watchdog — Inactive systemd templates

Date: 2026-12-07  
Branch: `paper-observation-v2`  
Status: **TEMPLATE ONLY — NOT INSTALLED, NOT ENABLED, NOT RUN**

## Scope

This change prepares an optional systemd oneshot service and timer for the existing read-only watchdog:

- `deploy/systemd/okx-observation-watchdog.service`
- `deploy/systemd/okx-observation-watchdog.timer`
- `deploy/systemd/okx-observation-watchdog.env.example`

The service invokes `src/paper_observation_watchdog.py` from the existing observation virtual environment. It relies on the watchdog's procfs discovery and requires exactly one collector whose `--output-dir` matches the parent directory of the explicitly configured raw JSONL file.

## Deliberate safety properties

1. **Explicit absolute paths:** the system service uses the known `/home/researchadmin` paths. It deliberately avoids the `%h` specifier because a system-level unit's home-directory expansion can refer to the system manager's user (typically root), not the `User=researchadmin` account.
2. **Exact file selection:** `RAW_FILE` must name one exact active `market_events_*.jsonl` file. No glob, newest-file heuristic, symlink convention, or automatic capture-directory selection is used.
3. **Read-only:** the watchdog reads procfs, the bounded raw-file tail, disk usage, and host clock-sync state. The service has no process-control, collector-launch, restart, or notification command.
4. **No network access:** the unit restricts address families to Unix sockets. No OKX connection or notification sender is part of this service.
5. **No automatic remediation:** no restart policy, signal, stop action, deletion, rotation, or recovery action is configured.
6. **No active installation:** these files are repository templates only. They have not been copied to `/etc/systemd/system`, loaded by systemd, enabled, started, or tested on the VPS.
7. **Safe-stop reporting:** watchdog exit code 2 means a safe-stop recommendation. `SuccessExitStatus=2` lets systemd record the oneshot execution as completed while the structured warning remains visible in the journal. This does not stop the collector.
8. **Operator-controlled thresholds:** the example uses a 14 GiB preferred reserve and 13 GiB hard reserve. These are sample values, not a fresh disk measurement or authorization to change the collector's own thresholds.

## Operational limitation

The collector creates a timestamped raw filename inside its configured output directory. The exact filename is not known until a capture has started. An operator would therefore need to supply the exact file path in the environment file before enabling the timer. If the collector is not active, or if the path is wrong, the watchdog fails closed and reports a safe-stop recommendation. The timer should only be considered during a separately authorized capture window; unattended capture is not authorized.

The unit runs once per minute when enabled. It is not enabled by these files. The watchdog only emits local structured output to the systemd journal; it does not send NTFY or any other alert.

## Validation boundary

- Existing watchdog code and its 10 VPS unit tests were already verified by the user on commit `5bdc91a`.
- This template addition has not yet been installed or executed by systemd.
- A read-only `systemd-analyze verify` of both unit templates was subsequently run on the VPS after the directive correction; it exited without warnings or errors. This verifies unit-file syntax only, not service runtime behavior or sandbox compatibility.
- No new capture, process, network connection, disk-pressure test, or notification was initiated.
- PR #18 remains Draft/Open/Unmerged; PR #19 remains Draft/Open/Unmerged.

## Deployment gate

Do not install, daemon-reload, enable, or start these units without explicit user approval. Before any later deployment, review the exact `RAW_FILE`, thresholds, systemd version, service sandbox compatibility, and the current free-space reserve. Preserve at least 13 GiB free disk space.


## systemd 255 directive correction

A read-only `systemd-analyze verify` on the VPS reported that the initial `ConditionPathIsExecutable=` spelling was unknown. The service template was corrected to `ConditionFileIsExecutable=`, which is the documented systemd unit condition (available since systemd 244). This correction is committed. The later read-only VPS `systemd-analyze verify` of both the service and timer completed without warnings or errors. No unit was installed, loaded, enabled, or started.

Reference: [systemd 255 unit documentation](https://www.freedesktop.org/software/systemd/man/255/systemd.unit.html).


## Required environment file (fail-closed)

The service now uses a required `EnvironmentFile=/home/researchadmin/.config/okx-observation-watchdog.env` (without the optional `-` prefix). This prevents systemd from attempting to launch the watchdog with missing `RAW_FILE`, `MIN_FREE_BYTES`, or `HARD_FREE_BYTES` values when the configuration file is absent. The example file remains a template only; it is not copied into the user's home directory and contains a placeholder raw-file path. Before any separately approved deployment, an operator must create the real environment file with the exact active JSONL path and reviewed thresholds. No environment file, unit installation, daemon reload, enablement, or service execution has been performed.


## VPS syntax verification evidence

The user subsequently reported that `systemd-analyze verify` was run against both `okx-observation-watchdog.service` and `okx-observation-watchdog.timer` on the VPS and exited with no warnings or errors. At that time, `git status --short` was clean, HEAD was `72e8d4a`, and free disk space was `15,115,833,344` bytes (about 14.07 GiB), above the 13 GiB reserve. This is operator-provided verification evidence; it does not demonstrate that the service can execute successfully under its sandbox, and the units remain inactive templates.

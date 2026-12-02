# Durable observation store filesystem and writer-lock contract — proposal v1

Date: 2026-12-02
Branch: `detector-warmstart-v1`
Status: proposal; no implementation authorization

## Decision proposed

Support only a **single-host, single-writer store on a local POSIX filesystem** whose documented behavior provides:
- atomic same-filesystem rename/replace;
- effective file `fsync` and directory `fsync` durability;
- advisory exclusive `flock` semantics for cooperating processes.

Do not claim power-loss durability until the actual VPS filesystem, mount options, and storage stack are identified and tested. The current environment notes establish Ubuntu 24.04.5, but do not establish the store directory's filesystem or mount behavior.

Explicitly unsupported for v1: NFS, SMB, FUSE/object-store mounts, cloud-synchronized folders, multi-host writers, and filesystems where rename/locking/fsync guarantees are unknown.

## Lock lifecycle proposal

- Open a stable lock file inside the configured store directory and acquire an exclusive, non-blocking advisory lock on its open file descriptor before reading or mutating store state.
- Keep that descriptor open for the entire transaction and recovery operation.
- If acquisition fails, report BUSY and make no store changes.
- Treat the kernel-held lock—not the existence or contents of the lock file—as ownership. A persistent lock file after process exit is not by itself stale or erroneous.
- Do not unlink or replace the lock file during normal operation; unlinking can create inode races between competing processes.
- Process termination should release the OS lock. After restart, a new process must acquire the lock and then validate the manifest/journal/checkpoint from disk; it must never infer transaction completion from lock-file contents.
- Lock acquisition errors, unsupported locking, or uncertain ownership fail closed. No automatic lock stealing or timeout-based takeover.

This is a local cooperative-process guarantee, not distributed consensus or protection against non-cooperating writers.

## Transaction durability boundaries

Candidate order: append journal → fsync journal → write/fsync/rename immutable checkpoint → fsync checkpoint directory → write/fsync/replace manifest → fsync manifest directory → revalidate → acknowledge.

The manifest replacement is the logical commit point, but acknowledgment requires directory-fsync confirmation and successful revalidation. A visible replacement alone does not prove durable commit. If manifest replacement succeeds but directory fsync fails or completion is unknown:
- do not acknowledge; report durability-unknown;
- preserve all evidence; do not automatically roll back, truncate, delete, or infer commit from visible files;
- enter non-writing recovery hold on restart until a separately approved recovery procedure resolves the outcome.

The recovery mechanism for this ambiguous state remains **BLOCKED**. “Accept only state proven by the manifest” is insufficient to resolve this case and must not be interpreted as permission to accept the currently visible manifest.

A successful `fsync` is not a universal guarantee against every hardware/controller failure. The implementation must state the supported failure model and avoid claiming stronger durability than the deployed stack provides.

## Deployment checks required before implementation acceptance

1. Identify the exact store path, filesystem type, mount options, and whether it is local.
2. Verify same-directory rename and directory-fsync behavior on that filesystem.
3. Run two-process lock contention tests, including process kill while holding the lock and reacquisition after exit.
4. Run crash/failpoint tests around every protocol boundary; verify committed bytes remain unchanged and uncommitted tails are not accepted.
5. Confirm the store is not on a network, FUSE, or synchronization mount.
6. Document disk-full and read-only remount behavior; both must fail closed without acknowledgment.
7. Confirm only one host is authorized to access the store.
8. Test manifest-replace-success/directory-fsync-failure and restart behavior against the approved recovery protocol.

## Still open

- Actual VPS mount/filesystem facts are not yet verified.
- Whether the selected filesystem and storage stack meet the proposed durability model is unproven.
- Lock behavior under the exact deployment environment needs tests.
- Journal rotation/size policy and recovery/quarantine limits remain unresolved.
- Ambiguous manifest durability recovery is not designed or approved.

This is a design proposal only. It changes no source code, workflow, VPS state, or trading permissions.

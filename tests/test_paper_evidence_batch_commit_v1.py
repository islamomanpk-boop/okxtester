import errno
import fcntl
import json
import os
import subprocess
import sys
import tempfile
import unittest
from unittest import mock
from pathlib import Path

from okx_paper_event_compactor_v1 import MarketEventCompactor
from paper_evidence_batch_commit_v1 import (
    commit_current_batch,
    recover_pending_batch,
)
from paper_evidence_ledger_v1 import PaperEvidenceLedger, verify_ledger


def msg(channel, rows):
    arg = {"channel": channel}
    raw = json.dumps({"arg": arg, "data": rows}, sort_keys=True)
    return {"arg": arg, "data": rows}, raw


def populated_compactor():
    c = MarketEventCompactor()
    ticker, raw = msg("tickers", [{
        "instId": "BTC-USDT-SWAP", "ts": "1796112000900", "bidPx": "99",
    }])
    trade, raw2 = msg("trades", [{
        "instId": "ETH-USDT-SWAP", "tradeId": "recover-1",
        "ts": "1796112000200", "px": "10.25", "sz": "2", "side": "buy",
    }])
    c.ingest(ticker, raw, "2026-12-01T08:00:01Z")
    c.ingest(trade, raw2, "2026-12-01T08:00:02Z")
    return c


class PaperEvidenceBatchCommitTests(unittest.TestCase):
    def test_commit_and_recovery_refuse_an_existing_directory_writer(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            ledger = root / "events.jsonl"
            checkpoint = root / "state.json"
            lock_path = root / ".paper-evidence.lock"
            with lock_path.open("a+") as lock_handle:
                fcntl.flock(lock_handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
                try:
                    with self.assertRaisesRegex(RuntimeError, "already has an active writer"):
                        commit_current_batch(populated_compactor(), ledger, checkpoint)
                    with self.assertRaisesRegex(RuntimeError, "already has an active writer"):
                        recover_pending_batch(ledger, checkpoint)
                    self.assertFalse(ledger.exists())
                    self.assertFalse(checkpoint.exists())
                finally:
                    fcntl.flock(lock_handle.fileno(), fcntl.LOCK_UN)
            result = commit_current_batch(populated_compactor(), ledger, checkpoint)
            self.assertEqual(result["events_expected"], 2)
            self.assertEqual(verify_ledger(ledger)["rows"], 2)

    def test_cross_process_writer_lock_excludes_batch_commit(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            lock_path = root / ".paper-evidence.lock"
            script = (
                "import fcntl,sys; "
                "f=open(sys.argv[1],'a+'); "
                "fcntl.flock(f.fileno(),fcntl.LOCK_EX|fcntl.LOCK_NB); "
                "print('LOCKED',flush=True); "
                "sys.stdin.readline(); "
                "fcntl.flock(f.fileno(),fcntl.LOCK_UN); f.close()"
            )
            child = subprocess.Popen(
                [sys.executable, "-c", script, str(lock_path)],
                stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                stderr=subprocess.PIPE, text=True,
            )
            try:
                self.assertEqual(child.stdout.readline().strip(), "LOCKED")
                with self.assertRaisesRegex(RuntimeError, "already has an active writer"):
                    commit_current_batch(
                        populated_compactor(), root / "events.jsonl",
                        root / "state.json",
                    )
                self.assertFalse((root / "events.jsonl").exists())
                self.assertFalse((root / "state.json").exists())
            finally:
                child.stdin.write("\\n")
                child.stdin.flush()
                child.stdin.close()
                child.wait(timeout=10)
            stderr_text = child.stderr.read()
            child.stdout.close()
            child.stderr.close()
            self.assertEqual(child.returncode, 0, stderr_text)

    def test_normal_batch_commits_and_advances_checkpoint(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            result = commit_current_batch(
                populated_compactor(), root / "events.jsonl", root / "state.json"
            )
            self.assertEqual(result["events_expected"], 2)
            self.assertEqual(verify_ledger(root / "events.jsonl")["rows"], 2)
            recovered = recover_pending_batch(root / "events.jsonl", root / "state.json")
            self.assertEqual(recovered["events_expected"], 0)
            self.assertEqual(verify_ledger(root / "events.jsonl")["rows"], 2)

    def test_replay_after_each_append_boundary_has_no_duplicates(self):
        for stop_stage in ("after_prepare", "after_append_1", "after_append_2",
                           "after_all_appends", "after_ledger_verify",
                           "after_compactor_commit"):
            with self.subTest(stop_stage=stop_stage), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                def fail(stage):
                    if stage == stop_stage:
                        raise RuntimeError("injected interruption")
                with self.assertRaisesRegex(RuntimeError, "injected interruption"):
                    commit_current_batch(
                        populated_compactor(), root / "events.jsonl",
                        root / "state.json", fault_hook=fail,
                    )
                result = recover_pending_batch(
                    root / "events.jsonl", root / "state.json"
                )
                self.assertEqual(result["events_expected"], 2)
                self.assertEqual(verify_ledger(root / "events.jsonl")["rows"], 2)

    def test_checkpoint_write_failure_boundaries_recover(self):
        stages = (
            "pre_after_temp_write", "pre_after_file_fsync",
            "pre_after_replace", "pre_after_directory_fsync",
            "post_after_temp_write", "post_after_file_fsync",
            "post_after_replace", "post_after_directory_fsync",
        )
        for stop_stage in stages:
            with self.subTest(stop_stage=stop_stage), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                def fail(stage):
                    if stage == stop_stage:
                        raise RuntimeError("injected checkpoint interruption")
                with self.assertRaisesRegex(RuntimeError, "injected checkpoint interruption"):
                    commit_current_batch(
                        populated_compactor(), root / "events.jsonl",
                        root / "state.json", fault_hook=fail,
                    )
                # A failed pre-checkpoint write may leave no valid checkpoint.
                # A failed post-checkpoint write leaves either the pre-state or
                # the post-state; both are safe to replay or confirm.
                state = root / "state.json"
                if state.exists():
                    result = recover_pending_batch(
                        root / "events.jsonl", state
                    )
                    self.assertIn(result["events_expected"], (0, 2))
                self.assertTrue(verify_ledger(root / "events.jsonl")["valid"])
                self.assertLessEqual(verify_ledger(root / "events.jsonl")["rows"], 2)

    def test_storage_limit_pause_can_resume_without_duplicate_rows(self):
        with tempfile.TemporaryDirectory() as tmp, tempfile.TemporaryDirectory() as probe_tmp:
            root = Path(tmp)
            compactor = populated_compactor()
            batch = compactor.prepare_batch()
            first = batch["events"][0]
            probe_path = Path(probe_tmp) / "probe.jsonl"
            probe = PaperEvidenceLedger(probe_path)
            probe.append_idempotent(
                first["event_type"], first["payload"],
                event_time_utc=first["event_time_utc"],
                received_at_utc=first["received_at_utc"],
                instrument=first["instrument"], event_id=first["event_id"],
            )
            one_row_limit = probe_path.stat().st_size

            ledger_path = root / "events.jsonl"
            checkpoint_path = root / "state.json"
            with self.assertRaisesRegex(ValueError, "exceed the configured"):
                commit_current_batch(
                    populated_compactor(), ledger_path, checkpoint_path,
                    max_file_bytes=one_row_limit,
                )
            partial = verify_ledger(ledger_path)
            self.assertTrue(partial["valid"])
            self.assertEqual(partial["rows"], 1)

            resumed = recover_pending_batch(
                ledger_path, checkpoint_path, max_file_bytes=1_000_000
            )
            self.assertEqual(resumed["events_expected"], 2)
            final = verify_ledger(ledger_path)
            self.assertTrue(final["valid"])
            self.assertEqual(final["rows"], 2)

    def test_recovery_refsyncs_existing_ledger_after_append_fsync_failure(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            ledger = root / "events.jsonl"
            checkpoint = root / "state.json"
            real_fsync = os.fsync
            failed = [False]

            def fail_first_ledger_fsync(fd):
                target = os.readlink(f"/proc/self/fd/{fd}")
                if target == str(ledger.resolve()) and not failed[0]:
                    failed[0] = True
                    raise OSError(errno.ENOSPC, "injected ledger fsync failure")
                return real_fsync(fd)

            with mock.patch(
                "paper_evidence_ledger_v1.os.fsync",
                side_effect=fail_first_ledger_fsync,
            ):
                with self.assertRaisesRegex(OSError, "injected ledger fsync failure"):
                    commit_current_batch(
                        populated_compactor(), ledger, checkpoint
                    )

            self.assertTrue(failed[0])
            partial = verify_ledger(ledger)
            self.assertTrue(partial["valid"])
            self.assertEqual(partial["rows"], 1)

            recovery_fsyncs = []

            def record_recovery_fsync(fd):
                target = os.readlink(f"/proc/self/fd/{fd}")
                if target == str(ledger.resolve()):
                    recovery_fsyncs.append(target)
                return real_fsync(fd)

            with mock.patch(
                "paper_evidence_ledger_v1.os.fsync",
                side_effect=record_recovery_fsync,
            ):
                result = recover_pending_batch(ledger, checkpoint)

            self.assertGreaterEqual(len(recovery_fsyncs), 2)
            self.assertEqual(result["events_expected"], 2)
            final = verify_ledger(ledger)
            self.assertTrue(final["valid"])
            self.assertEqual(final["rows"], 2)

    def test_recovery_fails_closed_when_existing_ledger_fsync_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            ledger = root / "events.jsonl"
            checkpoint = root / "state.json"

            def stop_after_all_appends(stage):
                if stage == "after_all_appends":
                    raise RuntimeError("stop before verification")

            with self.assertRaisesRegex(RuntimeError, "stop before verification"):
                commit_current_batch(
                    populated_compactor(), ledger, checkpoint,
                    fault_hook=stop_after_all_appends,
                )

            ledger_before = ledger.read_bytes()
            checkpoint_before = checkpoint.read_bytes()
            real_fsync = os.fsync

            def fail_recovery_ledger_fsync(fd):
                target = os.readlink(f"/proc/self/fd/{fd}")
                if target == str(ledger.resolve()):
                    raise OSError(errno.EIO, "injected recovery ledger fsync failure")
                return real_fsync(fd)

            with mock.patch(
                "paper_evidence_ledger_v1.os.fsync",
                side_effect=fail_recovery_ledger_fsync,
            ):
                with self.assertRaisesRegex(
                    OSError, "injected recovery ledger fsync failure"
                ):
                    recover_pending_batch(ledger, checkpoint)

            self.assertEqual(ledger.read_bytes(), ledger_before)
            self.assertEqual(checkpoint.read_bytes(), checkpoint_before)
            verified = verify_ledger(ledger)
            self.assertTrue(verified["valid"])
            self.assertEqual(verified["rows"], 2)

    def test_directory_fsync_failure_after_appends_blocks_post_checkpoint(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            ledger = root / "events.jsonl"
            checkpoint = root / "state.json"
            checkpoint_before = []

            def capture_pre_checkpoint(stage):
                if stage == "after_pre_checkpoint":
                    checkpoint_before.append(checkpoint.read_bytes())

            real_fsync = os.fsync
            directory_fsyncs = []

            def fail_second_directory_fsync(fd):
                target = os.readlink(f"/proc/self/fd/{fd}")
                if target == str(root.resolve()):
                    directory_fsyncs.append(target)
                    # The first directory fsync belongs to the pre-checkpoint.
                    # The second is the ledger directory sync after all appends.
                    if len(directory_fsyncs) == 2:
                        raise OSError(
                            errno.EIO, "injected ledger directory fsync failure"
                        )
                return real_fsync(fd)

            with mock.patch(
                "paper_evidence_ledger_v1.os.fsync",
                side_effect=fail_second_directory_fsync,
            ):
                with self.assertRaisesRegex(
                    OSError, "injected ledger directory fsync failure"
                ):
                    commit_current_batch(
                        populated_compactor(), ledger, checkpoint,
                        fault_hook=capture_pre_checkpoint,
                    )

            self.assertEqual(len(checkpoint_before), 1)
            self.assertEqual(len(directory_fsyncs), 2)
            self.assertEqual(checkpoint.read_bytes(), checkpoint_before[0])
            verified = verify_ledger(ledger)
            self.assertTrue(verified["valid"])
            self.assertEqual(verified["rows"], 2)

    def test_new_ledger_directory_entry_is_synced_before_post_checkpoint(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            ledger = root / "events.jsonl"
            checkpoint = root / "state.json"
            real_fsync = os.fsync
            fsync_targets = []

            def record_fsync(fd):
                fsync_targets.append(os.readlink(f"/proc/self/fd/{fd}"))
                return real_fsync(fd)

            with mock.patch(
                "paper_evidence_ledger_v1.os.fsync",
                side_effect=record_fsync,
            ):
                commit_current_batch(
                    populated_compactor(), ledger, checkpoint
                )

            ledger_target = str(ledger.resolve())
            directory_target = str(root.resolve())
            checkpoint_temp_prefix = str(root / ".state.json.")
            ledger_fsyncs = [
                i for i, target in enumerate(fsync_targets)
                if target == ledger_target
            ]
            directory_fsyncs = [
                i for i, target in enumerate(fsync_targets)
                if target == directory_target
            ]
            checkpoint_temp_fsyncs = [
                i for i, target in enumerate(fsync_targets)
                if target.startswith(checkpoint_temp_prefix) and target.endswith(".tmp")
            ]

            self.assertTrue(ledger_fsyncs, fsync_targets)
            self.assertTrue(directory_fsyncs, fsync_targets)
            self.assertTrue(checkpoint_temp_fsyncs, fsync_targets)
            last_ledger_fsync = max(ledger_fsyncs)
            ledger_directory_fsync = min(
                i for i in directory_fsyncs if i > last_ledger_fsync
            )
            post_checkpoint_file_fsync = min(
                i for i in checkpoint_temp_fsyncs
                if i > ledger_directory_fsync
            )
            self.assertLess(last_ledger_fsync, ledger_directory_fsync)
            self.assertLess(ledger_directory_fsync, post_checkpoint_file_fsync)
            self.assertEqual(verify_ledger(ledger)["rows"], 2)

    def test_damaged_ledger_is_preserved_and_recovery_fails_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            state = root / "state.json"
            ledger = root / "events.jsonl"
            commit_current_batch(populated_compactor(), ledger, state)
            original = ledger.read_bytes() + b'{"torn":'
            ledger.write_bytes(original)
            before = ledger.read_bytes()
            with self.assertRaises(ValueError):
                recover_pending_batch(ledger, state)
            self.assertEqual(ledger.read_bytes(), before)

    def test_prepared_batch_replay_is_idempotent(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            def stop_after_all(stage):
                if stage == "after_all_appends":
                    raise RuntimeError("stop")
            with self.assertRaises(RuntimeError):
                commit_current_batch(
                    populated_compactor(), root / "events.jsonl",
                    root / "state.json", fault_hook=stop_after_all,
                )
            first = verify_ledger(root / "events.jsonl")
            recover_pending_batch(root / "events.jsonl", root / "state.json")
            second = verify_ledger(root / "events.jsonl")
            self.assertEqual(first["rows"], second["rows"])
            self.assertEqual(first["head_hash"], second["head_hash"])


    def test_unresolved_checkpoint_cannot_be_overwritten_by_new_batch(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            ledger = root / "events.jsonl"
            state = root / "state.json"

            def interrupt(stage):
                if stage == "after_append_1":
                    raise RuntimeError("simulated process stop")

            with self.assertRaises(RuntimeError):
                commit_current_batch(
                    populated_compactor(), ledger, state, fault_hook=interrupt
                )
            before = state.read_bytes()
            with self.assertRaisesRegex(RuntimeError, "unresolved pending checkpoint"):
                commit_current_batch(populated_compactor(), ledger, state)
            self.assertEqual(state.read_bytes(), before)
            result = recover_pending_batch(ledger, state)
            self.assertEqual(result["events_expected"], 2)
            self.assertEqual(verify_ledger(ledger)["rows"], 2)


if __name__ == "__main__":
    unittest.main()

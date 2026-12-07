import hashlib
import tempfile
import unittest
from pathlib import Path

from paper_observation_restart_recovery import (
    build_restart_record,
    file_identity,
    verify_restart_record,
)


class RestartRecoveryTests(unittest.TestCase):
    def setUp(self):
        self.previous = {"path": "segment-001.jsonl", "bytes": 17, "sha256": "a" * 64}
        self.new = {"path": "segment-002.jsonl", "bytes": 0, "sha256": "b" * 64}

    def test_file_identity_reports_exact_bytes_and_digest(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "segment.jsonl"
            path.write_bytes(b"raw\nsegment\n")
            self.assertEqual(file_identity(path), {
                "path": "segment.jsonl",
                "bytes": 12,
                "sha256": hashlib.sha256(b"raw\nsegment\n").hexdigest(),
            })

    def test_rejects_boolean_byte_count(self):
        bad = dict(self.previous, bytes=True)
        with self.assertRaisesRegex(ValueError, "non-negative integer"):
            build_restart_record(bad, self.new, "restart")

    def test_links_preserved_finalized_segment_to_distinct_new_segment(self):
        record = build_restart_record(self.previous, self.new, "process restarted")
        self.assertEqual(record["status"], "NEW_SEGMENT_LINKED")
        self.assertTrue(record["previous_segment_preserved"])
        self.assertEqual(record["previous_finalized_segment"], self.previous)
        self.assertEqual(record["new_segment"], self.new)
        self.assertTrue(verify_restart_record(record))

    def test_rejects_same_path_to_prevent_overwrite(self):
        with self.assertRaisesRegex(ValueError, "distinct segment path"):
            build_restart_record(self.previous, self.previous, "restart")

    def test_rejects_missing_or_invalid_identity(self):
        bad = dict(self.previous, sha256="not-a-hash")
        with self.assertRaisesRegex(ValueError, "lowercase SHA-256"):
            build_restart_record(bad, self.new, "restart")

    def test_rejects_missing_reason(self):
        with self.assertRaisesRegex(ValueError, "reason is required"):
            build_restart_record(self.previous, self.new, " ")

    def test_tampered_record_fails_verification(self):
        record = build_restart_record(self.previous, self.new, "restart")
        record["previous_segment_preserved"] = False
        self.assertFalse(verify_restart_record(record))


    def test_offline_restart_preserves_finalized_segment_and_opens_new_segment(self):
        import json

        from paper_observation_manifest_chain import (
            append_daily_chain_record,
            verify_chain_record,
            verify_raw_segment_recovery,
        )
        from paper_observation_segment_lifecycle import (
            create_incomplete_marker,
            finalize_segment_marker,
            is_segment_incomplete,
        )

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            previous_path = root / "segment-001.jsonl"
            previous_path.write_bytes(b'{"event":"first"}\\n')
            create_incomplete_marker(previous_path, "2026-12-07T00:00:00Z")

            previous_identity = file_identity(previous_path)
            manifest = {
                "ended_at_utc": "2026-12-07T00:01:00Z",
                "raw_segment": previous_path.name,
                "raw_segment_bytes": previous_identity["bytes"],
                "raw_segment_sha256": previous_identity["sha256"],
            }
            manifest_path = root / "manifest_001.json"
            manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
            chain_path = root / "manifest_chain_2026-12-07.jsonl"
            chain_record = append_daily_chain_record(chain_path, manifest)
            finalize_segment_marker(previous_path, manifest_path)

            self.assertFalse(is_segment_incomplete(previous_path))
            self.assertTrue(verify_raw_segment_recovery(
                previous_path,
                previous_identity["sha256"],
                previous_identity["bytes"],
            ))

            # Simulate a new process starting a fresh segment after restart.
            new_path = root / "segment-002.jsonl"
            create_incomplete_marker(new_path, "2026-12-07T00:02:00Z")
            new_path.write_bytes(b'{"event":"after-restart"}\\n')
            new_identity = file_identity(new_path)
            restart = build_restart_record(
                previous_identity, new_identity, "simulated process restart"
            )

            self.assertTrue(verify_restart_record(restart))
            self.assertTrue(restart["previous_segment_preserved"])
            self.assertTrue(is_segment_incomplete(new_path))
            self.assertFalse(is_segment_incomplete(previous_path))
            self.assertEqual(file_identity(previous_path), previous_identity)
            self.assertTrue(verify_raw_segment_recovery(
                previous_path,
                previous_identity["sha256"],
                previous_identity["bytes"],
            ))
            self.assertTrue(verify_chain_record(chain_record))
            self.assertEqual(
                json.loads(chain_path.read_text(encoding="utf-8"))["manifest_sha256"],
                chain_record["manifest_sha256"],
            )


if __name__ == "__main__":
    unittest.main()


if __name__ == "__main__":
    unittest.main()

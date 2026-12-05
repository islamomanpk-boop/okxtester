import json
import tempfile
import unittest
from pathlib import Path

from paper_observation_manifest_chain import (
    build_chain_record,
    sha256_file,
    verify_chain_record,
    verify_raw_segment_recovery,
    append_daily_chain_record,
)


class ManifestChainTests(unittest.TestCase):
    def test_chain_record_is_deterministic_and_verifiable(self):
        manifest = {"ended_at_utc": "2026-12-05T08:00:00Z", "raw_segment_sha256": "a" * 64}
        first = build_chain_record(manifest)
        repeated = build_chain_record(manifest)
        self.assertEqual(first, repeated)
        self.assertTrue(verify_chain_record(first))
        self.assertFalse(verify_chain_record(first, "b" * 64))

    def test_next_record_links_to_previous_digest(self):
        first = build_chain_record({"ended_at_utc": "2026-12-05T08:00:00Z"})
        second = build_chain_record(
            {"ended_at_utc": "2026-12-06T08:00:00Z"},
            first["manifest_sha256"],
        )
        self.assertTrue(verify_chain_record(second, first["manifest_sha256"]))
        self.assertFalse(verify_chain_record(second, None))

    def test_tampered_chain_record_fails(self):
        record = build_chain_record({"ended_at_utc": "2026-12-05T08:00:00Z"})
        record["manifest"]["raw_segment_sha256"] = "f" * 64
        self.assertFalse(verify_chain_record(record))

    def test_restart_recovery_accepts_only_matching_finalized_segment(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "segment.jsonl"
            path.write_bytes(b'{"record_type":"test"}\n')
            digest = sha256_file(path)
            self.assertTrue(verify_raw_segment_recovery(path, digest, path.stat().st_size))
            self.assertFalse(verify_raw_segment_recovery(path, digest, path.stat().st_size + 1))
            path.write_bytes(b"tampered\n")
            self.assertFalse(verify_raw_segment_recovery(path, digest, path.stat().st_size))


    def test_append_creates_and_extends_verified_daily_chain(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "chain_2026-12-05.jsonl"
            first = append_daily_chain_record(path, {"ended_at_utc": "2026-12-05T08:00:00Z", "n": 1})
            second = append_daily_chain_record(path, {"ended_at_utc": "2026-12-05T09:00:00Z", "n": 2})
            records = [json.loads(line) for line in path.read_text().splitlines()]
            self.assertEqual(len(records), 2)
            self.assertTrue(verify_chain_record(records[0]))
            self.assertTrue(verify_chain_record(records[1], first["manifest_sha256"]))
            self.assertEqual(second["previous_manifest_sha256"], first["manifest_sha256"])

    def test_append_fails_closed_on_tampered_existing_chain(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "chain.jsonl"
            first = append_daily_chain_record(path, {"ended_at_utc": "2026-12-05T08:00:00Z"})
            first["manifest"]["tampered"] = True
            path.write_text(json.dumps(first) + "\\n")
            with self.assertRaisesRegex(ValueError, "broken chain"):
                append_daily_chain_record(path, {"ended_at_utc": "2026-12-05T09:00:00Z"})

    def test_append_rejects_mixed_utc_days(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "chain.jsonl"
            append_daily_chain_record(path, {"ended_at_utc": "2026-12-05T08:00:00Z"})
            with self.assertRaisesRegex(ValueError, "different UTC day"):
                append_daily_chain_record(path, {"ended_at_utc": "2026-12-06T08:00:00Z"})


if __name__ == "__main__":
    unittest.main()

import unittest

from paper_observation_restart_recovery import (
    build_restart_record,
    verify_restart_record,
)


class RestartRecoveryTests(unittest.TestCase):
    def setUp(self):
        self.previous = {"path": "segment-001.jsonl", "bytes": 17, "sha256": "a" * 64}
        self.new = {"path": "segment-002.jsonl", "bytes": 0, "sha256": "b" * 64}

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


if __name__ == "__main__":
    unittest.main()

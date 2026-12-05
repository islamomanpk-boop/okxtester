import json
import tempfile
from unittest.mock import patch
import unittest
from pathlib import Path

from paper_observation_segment_lifecycle import (
    create_incomplete_marker,
    finalize_segment_marker,
    is_segment_incomplete,
    marker_path_for,
)


class SegmentLifecycleTests(unittest.TestCase):
    def test_marker_marks_segment_incomplete_and_clean_finalize_removes_it(self):
        with tempfile.TemporaryDirectory() as temp:
            raw = Path(temp) / "events.jsonl"
            manifest = Path(temp) / "manifest.json"
            raw.write_text('{"event":1}\n', encoding="utf-8")
            marker = create_incomplete_marker(raw, "2026-01-01T00:00:00Z")
            self.assertTrue(is_segment_incomplete(raw))
            self.assertEqual(json.loads(marker.read_text())["raw_segment"], raw.name)
            manifest.write_text('{"raw_segment":"events.jsonl"}\n', encoding="utf-8")
            finalize_segment_marker(raw, manifest)
            self.assertFalse(is_segment_incomplete(raw))

    def test_exclusive_creation_refuses_existing_marker(self):
        with tempfile.TemporaryDirectory() as temp:
            raw = Path(temp) / "events.jsonl"
            create_incomplete_marker(raw)
            with self.assertRaises(FileExistsError):
                create_incomplete_marker(raw)

    def test_finalize_requires_raw_and_manifest(self):
        with tempfile.TemporaryDirectory() as temp:
            raw = Path(temp) / "events.jsonl"
            manifest = Path(temp) / "manifest.json"
            create_incomplete_marker(raw)
            with self.assertRaises(FileNotFoundError):
                finalize_segment_marker(raw, manifest)
            self.assertTrue(is_segment_incomplete(raw))

    def test_finalize_rejects_marker_for_different_segment(self):
        with tempfile.TemporaryDirectory() as temp:
            raw = Path(temp) / "events.jsonl"
            manifest = Path(temp) / "manifest.json"
            raw.write_text("", encoding="utf-8")
            manifest.write_text("{}", encoding="utf-8")
            marker = create_incomplete_marker(raw)
            marker.write_text(json.dumps({"raw_segment": "other.jsonl"}), encoding="utf-8")
            with self.assertRaises(ValueError):
                finalize_segment_marker(raw, manifest)
            self.assertTrue(marker_path_for(raw).exists())


    def test_directory_sync_failure_restores_incomplete_marker(self):
        with tempfile.TemporaryDirectory() as temp:
            raw = Path(temp) / "events.jsonl"
            manifest = Path(temp) / "manifest.json"
            raw.write_text("", encoding="utf-8")
            manifest.write_text("{}", encoding="utf-8")
            marker = create_incomplete_marker(raw)
            with patch("paper_observation_segment_lifecycle.os.fsync",
                       side_effect=[OSError("directory sync failed"), None]):
                with self.assertRaisesRegex(OSError, "directory sync failed"):
                    finalize_segment_marker(raw, manifest)
            self.assertTrue(marker.exists())
            self.assertTrue(is_segment_incomplete(raw))


    def test_directory_open_failure_restores_incomplete_marker(self):
        with tempfile.TemporaryDirectory() as temp:
            raw = Path(temp) / "events.jsonl"
            manifest = Path(temp) / "manifest.json"
            raw.write_text("", encoding="utf-8")
            manifest.write_text("{}", encoding="utf-8")
            marker = create_incomplete_marker(raw)
            with patch("paper_observation_segment_lifecycle.os.open",
                       side_effect=OSError("directory open failed")):
                with self.assertRaisesRegex(OSError, "directory open failed"):
                    finalize_segment_marker(raw, manifest)
            self.assertTrue(marker.exists())
            self.assertTrue(is_segment_incomplete(raw))


if __name__ == "__main__":
    unittest.main()

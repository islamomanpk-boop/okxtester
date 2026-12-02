"""Cross-process safety tests for the paper evidence directory lock."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from okx_paper_market_capture_v1 import DailyLedgerRouter


class PaperEvidenceWriterProcessTests(unittest.TestCase):
    def test_second_operating_system_process_cannot_acquire_writer_lock(self):
        child_code = """
import sys
from pathlib import Path
from okx_paper_market_capture_v1 import DailyLedgerRouter
try:
    router = DailyLedgerRouter(Path(sys.argv[1]), max_bytes=5_000_000)
except RuntimeError as exc:
    if "already held" in str(exc):
        raise SystemExit(0)
    raise
else:
    router.close()
    raise SystemExit(2)
"""
        with tempfile.TemporaryDirectory() as temp:
            parent = DailyLedgerRouter(Path(temp), max_bytes=5_000_000)
            try:
                result = subprocess.run(
                    [sys.executable, "-c", child_code, temp],
                    capture_output=True,
                    text=True,
                    timeout=10,
                    check=False,
                )
                self.assertEqual(
                    result.returncode, 0,
                    msg=f"child stdout={result.stdout!r} stderr={result.stderr!r}",
                )
            finally:
                parent.close()


if __name__ == "__main__":
    unittest.main()

"""Linux integration test for crash-visible raw-segment state.

This kills an isolated helper process in a temporary directory. It does not
launch or kill the real OKX collector and does not test automatic recovery.
"""
import os
import select
import signal
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from paper_observation_restart_recovery import file_identity
from paper_observation_segment_lifecycle import is_segment_incomplete


CHILD = r"""
import os
import sys
import time
from pathlib import Path
from paper_observation_segment_lifecycle import create_incomplete_marker

raw = Path(sys.argv[1])
create_incomplete_marker(raw, "2026-12-07T00:00:00Z")
with raw.open("xb") as handle:
    handle.write(b'{"event":"partial-before-crash"}\\n')
    handle.flush()
    os.fsync(handle.fileno())
print("READY", flush=True)
while True:
    time.sleep(1)
"""


class ForcedKillRecoveryBoundaryTests(unittest.TestCase):
    @unittest.skipUnless(sys.platform.startswith("linux"), "requires Linux SIGKILL semantics")
    def test_sigkill_preserves_partial_file_and_incomplete_marker(self):
        with tempfile.TemporaryDirectory(prefix="okx-observation-crash-test-") as directory:
            root = Path(directory)
            raw = root / "crash-segment.jsonl"
            process = subprocess.Popen(
                [sys.executable, "-c", CHILD, str(raw)],
                cwd=Path(__file__).resolve().parent,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
            )
            try:
                ready, _, _ = select.select([process.stdout], [], [], 5)
                self.assertTrue(ready, "isolated child did not reach ready state within 5 seconds")
                self.assertEqual(process.stdout.readline().strip(), "READY")
                self.assertTrue(raw.is_file())
                self.assertTrue(is_segment_incomplete(raw))
                before_kill = file_identity(raw)

                process.kill()
                return_code = process.wait(timeout=5)
                self.assertEqual(return_code, -signal.SIGKILL)

                self.assertTrue(raw.is_file(), "partial raw segment must remain preserved")
                self.assertTrue(is_segment_incomplete(raw), "crash marker must remain after SIGKILL")
                self.assertEqual(file_identity(raw), before_kill)
                self.assertGreater(before_kill["bytes"], 0)
            finally:
                if process.poll() is None:
                    process.kill()
                    process.wait(timeout=5)
                if process.stdout:
                    process.stdout.close()
                if process.stderr:
                    process.stderr.close()


if __name__ == "__main__":
    unittest.main()

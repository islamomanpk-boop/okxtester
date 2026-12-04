import tempfile
import unittest
from pathlib import Path

from okx_paper_event_compactor_v1 import MarketEventCompactor
from paper_compactor_checkpoint_v1 import (
    restore_compactor_checkpoint,
    save_compactor_checkpoint,
)


class AtomicCompactorCheckpointTests(unittest.TestCase):
    def test_atomic_save_and_restore_preserves_pending_trade_state(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "state" / "compactor.json"
            original = MarketEventCompactor()
            import json
            raw = json.dumps({
                "arg": {"channel": "trades"},
                "data": [{
                    "instId": "BTC-USDT-SWAP", "tradeId": "atomic-1",
                    "ts": "1796112000100", "px": "10.5", "sz": "2",
                    "side": "buy",
                }],
            }, sort_keys=True)
            message = json.loads(raw)
            original.ingest(message, raw, "2026-12-01T08:00:01Z")
            save_compactor_checkpoint(path, original)
            self.assertTrue(path.exists())
            self.assertEqual(list(path.parent.glob("*.tmp")), [])

            restored = MarketEventCompactor()
            restore_compactor_checkpoint(path, restored)
            self.assertEqual(restored.flush(), original.flush())

    def test_incomplete_or_corrupt_checkpoint_is_rejected_without_rewrite(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "compactor.json"
            path.write_bytes(b'{"partial":')
            original = path.read_bytes()
            with self.assertRaises(ValueError):
                restore_compactor_checkpoint(path, MarketEventCompactor())
            self.assertEqual(path.read_bytes(), original)


    def test_enospc_file_fsync_preserves_previous_checkpoint(self):
        import errno
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "compactor.json"
            original = MarketEventCompactor()
            save_compactor_checkpoint(path, original)
            previous = path.read_bytes()
            changed = MarketEventCompactor()
            with patch("paper_compactor_checkpoint_v1.os.fsync",
                       side_effect=OSError(errno.ENOSPC, "injected file fsync disk full")):
                with self.assertRaises(OSError) as caught:
                    save_compactor_checkpoint(path, changed)
            self.assertEqual(caught.exception.errno, errno.ENOSPC)
            self.assertEqual(path.read_bytes(), previous)
            self.assertEqual(list(path.parent.glob(".*.tmp")), [])

    def test_enospc_directory_fsync_after_replace_is_recoverable(self):
        import errno
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "compactor.json"
            compactor = MarketEventCompactor()
            real_fsync = __import__("os").fsync
            calls = {"count": 0}
            def fail_directory_fsync(fd):
                calls["count"] += 1
                if calls["count"] == 2:
                    raise OSError(errno.ENOSPC, "injected directory fsync disk full")
                return real_fsync(fd)
            with patch("paper_compactor_checkpoint_v1.os.fsync",
                       side_effect=fail_directory_fsync):
                with self.assertRaises(OSError) as caught:
                    save_compactor_checkpoint(path, compactor)
            self.assertEqual(caught.exception.errno, errno.ENOSPC)
            # replace already happened: file is present and must validate on restore.
            self.assertTrue(path.exists())
            restored = MarketEventCompactor()
            restore_compactor_checkpoint(path, restored)
            self.assertEqual(restored.export_checkpoint(), compactor.export_checkpoint())


if __name__ == "__main__":
    unittest.main()

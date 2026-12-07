import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock
from paper_observation_process_supervisor import run_supervised, run_collector_with_graceful_timeout

class SupervisorTests(unittest.TestCase):
    def test_success_does_not_retry(self):
        with tempfile.TemporaryDirectory() as d:
            runner = Mock(return_value=type("R", (), {"returncode": 0})())
            sleep = Mock()
            self.assertEqual(run_supervised(30, d, max_restarts=2, runner=runner, sleep=sleep), 0)
            self.assertEqual(runner.call_count, 1)
            sleep.assert_not_called()

    def test_retries_are_bounded_and_logged(self):
        with tempfile.TemporaryDirectory() as d:
            runner = Mock(side_effect=[type("R", (), {"returncode": 1})(),
                                       type("R", (), {"returncode": 1})(),
                                       type("R", (), {"returncode": 0})()])
            sleep = Mock()
            self.assertEqual(run_supervised(30, d, max_restarts=2, runner=runner, sleep=sleep), 0)
            self.assertEqual(runner.call_count, 3)
            self.assertEqual([c.args[0] for c in sleep.call_args_list], [1, 2])
            events = [json.loads(x) for x in (Path(d) / "supervisor_events.jsonl").read_text().splitlines()]
            self.assertEqual(events[-1]["status"], "SUCCESS")
            self.assertEqual(events[-1]["attempts"], 3)

    def test_hard_timeout_is_logged_and_retry_is_bounded(self):
        import subprocess
        with tempfile.TemporaryDirectory() as d:
            runner = Mock(side_effect=[subprocess.TimeoutExpired("collector", 120),
                                       type("R", (), {"returncode": 0})()])
            sleep = Mock()
            self.assertEqual(run_supervised(30, d, max_restarts=1, runner=runner, sleep=sleep), 0)
            self.assertEqual(runner.call_count, 2)
            self.assertEqual(runner.call_args_list[0].kwargs["timeout"], 120)
            events = [json.loads(x) for x in (Path(d) / "supervisor_events.jsonl").read_text().splitlines()]
            self.assertTrue(any(event["event"] == "attempt_timeout" for event in events))

    def test_zero_restarts_means_one_attempt(self):
        with tempfile.TemporaryDirectory() as d:
            runner = Mock(return_value=type("R", (), {"returncode": 7})())
            self.assertEqual(run_supervised(30, d, max_restarts=0, runner=runner, sleep=Mock()), 7)
            self.assertEqual(runner.call_count, 1)

    def test_rejects_restart_limit_above_three(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaisesRegex(ValueError, "0 to 3"):
                run_supervised(30, d, max_restarts=4, runner=Mock())

    def test_never_reuses_attempt_directory(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "attempt_01").mkdir()
            with self.assertRaises(FileExistsError):
                run_supervised(30, d, max_restarts=0, runner=Mock())


    def test_disk_thresholds_are_forwarded_to_collector(self):
        with tempfile.TemporaryDirectory() as d:
            runner = Mock(return_value=type("R", (), {"returncode": 0})())
            self.assertEqual(
                run_supervised(
                    30, d, max_restarts=0, min_free_bytes=500,
                    hard_free_bytes=100, runner=runner, sleep=Mock()
                ),
                0,
            )
            command = runner.call_args.args[0]
            self.assertIn("--min-free-bytes", command)
            self.assertIn("500", command)
            self.assertIn("--hard-free-bytes", command)
            self.assertIn("100", command)

    def test_disk_thresholds_must_be_supplied_as_a_pair(self):
        with tempfile.TemporaryDirectory() as d:
            runner = Mock()
            with self.assertRaisesRegex(ValueError, "both disk-space thresholds"):
                run_supervised(
                    30, d, max_restarts=0, min_free_bytes=500,
                    runner=runner, sleep=Mock()
                )
            runner.assert_not_called()


    def test_timeout_sends_terminate_and_waits_for_graceful_exit(self):
        import subprocess
        process = Mock()
        process.wait.side_effect = [subprocess.TimeoutExpired("collector", 120), -15]
        factory = Mock(return_value=process)
        with self.assertRaises(subprocess.TimeoutExpired):
            run_collector_with_graceful_timeout(
                ["collector"], 120, popen_factory=factory, terminate_grace_seconds=10
            )
        process.terminate.assert_called_once()
        process.wait.assert_any_call(timeout=10)
        process.kill.assert_not_called()

    def test_timeout_kills_only_after_terminate_grace_expires(self):
        import subprocess
        process = Mock()
        process.wait.side_effect = [
            subprocess.TimeoutExpired("collector", 120),
            subprocess.TimeoutExpired("collector", 10),
            -9,
        ]
        factory = Mock(return_value=process)
        with self.assertRaises(subprocess.TimeoutExpired):
            run_collector_with_graceful_timeout(
                ["collector"], 120, popen_factory=factory, terminate_grace_seconds=10
            )
        process.terminate.assert_called_once()
        process.kill.assert_called_once()
        process.wait.assert_called_with()

if __name__ == "__main__":
    unittest.main()

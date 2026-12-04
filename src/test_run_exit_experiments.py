import csv
import tempfile
import unittest
from unittest.mock import patch
from array import array
from pathlib import Path

from compact_bar_series import CompactBarSeries
from run_exit_experiments import (
    load_funding_contract,
    trim_series_to_window,
    write_rows,
    run_one_experiment,
)
from exit_experiment_config import build_baseline_experiments


class TestExitExperimentRunner(unittest.TestCase):
    def make_bars(self):
        bars = CompactBarSeries()
        for i in range(5):
            price = 100.0 + i
            bars.append(
                1_000_000 + i * 60_000,
                price, price + 1, price - 1, price + 0.5, 10
            )
        return bars

    def test_trim_keeps_inclusive_common_window(self):
        bars = self.make_bars()
        trim_series_to_window(
            bars, 1_060_000, 1_180_000
        )
        self.assertEqual(
            list(bars.timestamps),
            [1_060_000, 1_120_000, 1_180_000],
        )
        self.assertEqual(len(bars), 3)

    def test_trim_rejects_empty_window(self):
        bars = self.make_bars()
        with self.assertRaises(ValueError):
            trim_series_to_window(bars, 2_000_000, 3_000_000)

    def test_funding_contract_verifies_manifest_and_loads_full_history(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "funding.csv"
            with path.open("w", newline="", encoding="utf-8") as handle:
                writer = csv.DictWriter(
                    handle,
                    fieldnames=["instrument_name", "funding_rate", "funding_time"],
                )
                writer.writeheader()
                writer.writerows([
                    {
                        "instrument_name": "BTC-USDT-SWAP",
                        "funding_rate": "0.0001",
                        "funding_time": "1000",
                    },
                    {
                        "instrument_name": "BTC-USDT-SWAP",
                        "funding_rate": "-0.0002",
                        "funding_time": "2000",
                    },
                    {
                        "instrument_name": "BTC-USDT-SWAP",
                        "funding_rate": "0.0003",
                        "funding_time": "3000",
                    },
                ])

            import hashlib
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            manifest_asset = {
                "sha256": digest,
                "instrument_name": "BTC-USDT-SWAP",
                "rows": 3,
                "first_timestamp_ms": 1000,
                "last_timestamp_ms": 3000,
                "expected_interval_ms": 1000,
            }

            loaded = load_funding_contract(path, "BTC", manifest_asset)
            self.assertEqual(
                [event["funding_time"] for event in loaded["events"]],
                [1000, 2000, 3000],
            )
            self.assertAlmostEqual(
                loaded["events"][1]["funding_rate"], -0.0002
            )
            self.assertEqual(loaded["coverage"]["source_sha256"], digest)
            self.assertEqual(loaded["coverage"]["schedule_interval_ms"], 1000)

            manifest_asset["sha256"] = "0" * 64
            with self.assertRaisesRegex(ValueError, "SHA-256"):
                load_funding_contract(path, "BTC", manifest_asset)

    def test_write_rows_creates_csv(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "result.csv"
            write_rows(path, [{"a": 1, "b": 2}], ["a", "b"])
            with path.open(newline="") as handle:
                rows = list(csv.DictReader(handle))
            self.assertEqual(rows, [{"a": "1", "b": "2"}])

    def test_runner_invokes_detailed_performance_reporting(self):
        bars = self.make_bars()
        candidate = {
            "asset": "BTC",
            "side": "LONG",
            "signal_available_at": 1_000_000,
            "signal_priority": 1,
            "stop_distance_atr": 1.0,
        }
        result = {
            "decisions": [], "trades": [], "trade_count": 0,
            "initial_equity": 1000.0, "final_equity": 1000.0,
            "net_pnl": 0.0, "return_pct": 0.0,
            "max_drawdown_pct": 0.0, "total_gross_pnl": 0.0,
            "total_fees": 0.0, "total_funding_pnl": 0.0,
            "equity_curve": [], "daily_equity_marks": [],
            "max_drawdown_amount": 0.0,
            "start_ts": 1_000_000, "end_ts": 1_240_000,
        }
        experiment = build_baseline_experiments()[0]
        with tempfile.TemporaryDirectory() as folder:
            with patch("run_exit_experiments.load_inputs", return_value=(
                {"BTC": bars}, {"BTC": []}, [candidate], 1_000_000, 1_240_000,
                "a" * 64,
            )), patch("run_exit_experiments.run_portfolio_backtest", return_value=result), patch(
                "run_exit_experiments.write_performance_reports"
            ) as report_writer, patch("run_exit_experiments.Path.home", return_value=Path(folder)):
                run_one_experiment(experiment)
        report_writer.assert_called_once()
        kwargs = report_writer.call_args.kwargs
        self.assertEqual(kwargs["metadata"]["execution_timeframe"], "1m")
        self.assertEqual(kwargs["metadata"]["equity_curve_storage"], "summary-only")
        self.assertEqual(kwargs["metadata"]["taker_fee_rate_per_side"], 0.0005)

    def test_empty_trade_output_still_has_headers(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "trades.csv"
            write_rows(path, [], ["asset", "net_pnl"])
            with path.open(newline="") as handle:
                self.assertEqual(handle.readline().strip(), "asset,net_pnl")


if __name__ == "__main__":
    unittest.main()

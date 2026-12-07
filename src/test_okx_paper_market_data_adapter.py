import unittest

from okx_paper_market_data_adapter import (
    ConfirmedCandle1mStream,
    parse_confirmed_candle1m_message,
    parse_mark_price_message,
)


def candle_payload(rows, inst_id="BTC-USDT-SWAP", channel="candle1m"):
    return {"arg": {"channel": channel, "instId": inst_id}, "data": rows}


def candle(ts, confirm="1", **overrides):
    row = [
        str(ts), "100", "102", "99", "101",
        "2.5", "250", "252.5", str(confirm),
    ]
    for index, value in overrides.items():
        row[int(index)] = value
    return row


class ConfirmedCandleParserTests(unittest.TestCase):
    def test_parses_confirmed_candle_with_open_timestamp_ms(self):
        result = parse_confirmed_candle1m_message(
            candle_payload([candle(1_800_000_000_000)])
        )
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["inst_id"], "BTC-USDT-SWAP")
        self.assertEqual(result[0]["ts"], 1_800_000_000_000)
        self.assertEqual(result[0]["open"], 100.0)
        self.assertEqual(result[0]["high"], 102.0)
        self.assertEqual(result[0]["low"], 99.0)
        self.assertEqual(result[0]["close"], 101.0)
        self.assertEqual(result[0]["vol"], 2.5)
        self.assertEqual(result[0]["confirm"], 1)

    def test_discards_unconfirmed_partial_candle(self):
        self.assertEqual(
            parse_confirmed_candle1m_message(
                candle_payload([candle(1_800_000_000_000, "0")])
            ),
            [],
        )

    def test_mixed_partial_and_confirmed_rows_returns_only_confirmed(self):
        result = parse_confirmed_candle1m_message(candle_payload([
            candle(1_800_000_000_000, "0"),
            candle(1_800_000_060_000, "1"),
        ]))
        self.assertEqual([item["ts"] for item in result], [1_800_000_060_000])

    def test_rejects_wrong_channel_or_missing_instrument(self):
        with self.assertRaisesRegex(ValueError, "Expected OKX candle1m"):
            parse_confirmed_candle1m_message(
                candle_payload([candle(1_800_000_000_000)], channel="candle5m")
            )
        with self.assertRaisesRegex(ValueError, "arg.instId"):
            parse_confirmed_candle1m_message({
                "arg": {"channel": "candle1m"},
                "data": [candle(1_800_000_000_000)],
            })

    def test_rejects_invalid_row_shape_and_confirm_flag(self):
        with self.assertRaisesRegex(ValueError, "at least 9 fields"):
            parse_confirmed_candle1m_message(candle_payload([["1", "2"]]))
        with self.assertRaisesRegex(ValueError, "confirm"):
            parse_confirmed_candle1m_message(
                candle_payload([candle(1_800_000_000_000, "2")])
            )

    def test_rejects_non_minute_aligned_timestamp(self):
        with self.assertRaisesRegex(ValueError, "minute-aligned"):
            parse_confirmed_candle1m_message(
                candle_payload([candle(1_800_000_000_001)])
            )

    def test_rejects_invalid_ohlc_and_negative_volume(self):
        with self.assertRaisesRegex(ValueError, "low exceeds high"):
            parse_confirmed_candle1m_message(
                candle_payload([candle(1_800_000_000_000, **{"2": "98"})])
            )
        with self.assertRaisesRegex(ValueError, "cannot be negative"):
            parse_confirmed_candle1m_message(
                candle_payload([candle(1_800_000_000_000, **{"5": "-1"})])
            )

    def test_rejects_non_finite_or_non_positive_prices(self):
        with self.assertRaisesRegex(ValueError, "finite"):
            parse_confirmed_candle1m_message(
                candle_payload([candle(1_800_000_000_000, **{"1": "nan"})])
            )
        with self.assertRaisesRegex(ValueError, "positive"):
            parse_confirmed_candle1m_message(
                candle_payload([candle(1_800_000_000_000, **{"4": "0"})])
            )


class ConfirmedCandleStreamTests(unittest.TestCase):
    def setUp(self):
        self.stream = ConfirmedCandle1mStream()
        self.start = 1_800_000_000_000

    def test_accepts_exactly_contiguous_confirmed_minutes(self):
        result = self.stream.ingest(candle_payload([
            candle(self.start), candle(self.start + 60_000),
        ]))
        self.assertEqual(len(result), 2)
        self.assertEqual(self.stream.last_timestamp("BTC-USDT-SWAP"),
                         self.start + 60_000)

    def test_duplicate_candle_rejected_without_advancing_state(self):
        self.stream.ingest(candle_payload([candle(self.start)]))
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            self.stream.ingest(candle_payload([candle(self.start)]))
        self.assertEqual(self.stream.last_timestamp("BTC-USDT-SWAP"), self.start)

    def test_out_of_order_candle_rejected_without_advancing_state(self):
        self.stream.ingest(candle_payload([candle(self.start + 60_000)]))
        with self.assertRaisesRegex(ValueError, "Out-of-order"):
            self.stream.ingest(candle_payload([candle(self.start)]))
        self.assertEqual(
            self.stream.last_timestamp("BTC-USDT-SWAP"), self.start + 60_000
        )

    def test_missing_minute_rejected_without_advancing_state(self):
        self.stream.ingest(candle_payload([candle(self.start)]))
        with self.assertRaisesRegex(ValueError, "Missing 1m"):
            self.stream.ingest(candle_payload([candle(self.start + 120_000)]))
        self.assertEqual(self.stream.last_timestamp("BTC-USDT-SWAP"), self.start)

    def test_invalid_batch_is_atomic(self):
        with self.assertRaisesRegex(ValueError, "Missing 1m"):
            self.stream.ingest(candle_payload([
                candle(self.start), candle(self.start + 120_000),
            ]))
        self.assertIsNone(self.stream.last_timestamp("BTC-USDT-SWAP"))


class MarkPriceParserTests(unittest.TestCase):
    def test_normalizes_mark_price_to_gateway_quote_contract(self):
        result = parse_mark_price_message({
            "arg": {"channel": "mark-price", "instId": "BTC-USDT-SWAP"},
            "data": [{"markPx": "65000.5", "ts": "1800000000123"}],
        })
        self.assertEqual(result, {
            "BTC-USDT-SWAP": {
                "price": 65000.5,
                "timestamp": 1800000000.123,
            }
        })

    def test_uses_newest_timestamp_in_message(self):
        result = parse_mark_price_message({
            "arg": {"channel": "mark-price", "instId": "BTC-USDT-SWAP"},
            "data": [
                {"markPx": "65000", "ts": "1800000000000"},
                {"markPx": "65001", "ts": "1800000001000"},
            ],
        })
        self.assertEqual(result["BTC-USDT-SWAP"]["price"], 65001.0)

    def test_rejects_missing_timestamp_or_invalid_mark_price(self):
        base = {"arg": {"channel": "mark-price", "instId": "BTC-USDT-SWAP"}}
        with self.assertRaisesRegex(ValueError, "integer millisecond"):
            parse_mark_price_message({**base, "data": [{"markPx": "100"}]})
        with self.assertRaisesRegex(ValueError, "positive"):
            parse_mark_price_message({
                **base, "data": [{"markPx": "0", "ts": "1800000000000"}]
            })

    def test_rejects_wrong_channel(self):
        with self.assertRaisesRegex(ValueError, "Expected OKX mark-price"):
            parse_mark_price_message({
                "arg": {"channel": "trades", "instId": "BTC-USDT-SWAP"},
                "data": [{"markPx": "100", "ts": "1800000000000"}],
            })


if __name__ == "__main__":
    unittest.main()

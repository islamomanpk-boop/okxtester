import unittest

from okx_instrument_ws_monitor import (
    INST_IDS,
    decode_json_object,
    instrument_request_path,
    is_okx_heartbeat_ping,
    is_okx_heartbeat_pong,
    message_targets_project_instruments,
    sha256_hex,
)


class InstrumentWebSocketMonitorTests(unittest.TestCase):
    def test_decode_requires_json_object(self):
        with self.assertRaises(ValueError):
            decode_json_object("[]")
        with self.assertRaises(ValueError):
            decode_json_object("{bad")

    def test_okx_text_heartbeat_is_recognized(self):
        self.assertTrue(is_okx_heartbeat_ping("ping"))
        self.assertTrue(is_okx_heartbeat_ping(b"ping"))
        self.assertFalse(is_okx_heartbeat_ping("pong"))
        self.assertFalse(is_okx_heartbeat_ping('{"event":"subscribe"}'))
        self.assertTrue(is_okx_heartbeat_pong("pong"))
        self.assertTrue(is_okx_heartbeat_pong(b"pong"))
        self.assertFalse(is_okx_heartbeat_pong("ping"))

    def test_target_filter_accepts_project_instrument(self):
        message = {"arg": {"channel": "instruments"}, "data": [{"instId": "BTC-USDT-SWAP"}]}
        self.assertTrue(message_targets_project_instruments(message))

    def test_target_filter_rejects_other_instrument(self):
        message = {"arg": {"channel": "instruments"}, "data": [{"instId": "XRP-USDT-SWAP"}]}
        self.assertFalse(message_targets_project_instruments(message))

    def test_control_events_are_retained(self):
        self.assertTrue(message_targets_project_instruments({"event": "subscribe", "connId": "abc"}))
        self.assertTrue(message_targets_project_instruments({"event": "error", "code": "60012"}))

    def test_all_five_project_ids_are_explicit(self):
        self.assertEqual(
            INST_IDS,
            ("BTC-USDT-SWAP", "ETH-USDT-SWAP", "SOL-USDT-SWAP",
             "DOGE-USDT-SWAP", "AVAX-USDT-SWAP"),
        )

    def test_rest_request_is_scoped_to_exact_swap(self):
        path = instrument_request_path("BTC-USDT-SWAP")
        self.assertIn("instType=SWAP", path)
        self.assertIn("instId=BTC-USDT-SWAP", path)

    def test_raw_hash_is_stable(self):
        self.assertEqual(
            sha256_hex('{"event":"subscribe"}'),
            "4585245a0c1a1f1c32b80ad951715a01187e9c0496776f66790d9a1c15233b83",
        )


if __name__ == "__main__":
    unittest.main()

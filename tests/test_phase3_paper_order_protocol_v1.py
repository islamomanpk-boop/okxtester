"""Synthetic tests for fail-closed Stage 3 paper-order protocol."""
import unittest
from unittest.mock import patch
import phase3_paper_order_protocol_v1 as protocol

from phase3_paper_order_protocol_v1 import (
    ORDER_EMISSION_ENABLED,
    PaperOrderProtocolError,
    classify_order_readiness,
    order_activation_time,
    order_expiry_time,
    paper_order_emission_gate,
)


class PaperOrderProtocolTests(unittest.TestCase):
    def test_e0_activates_at_signal_availability(self):
        self.assertEqual(order_activation_time("E0", 1000), ("ACTIVATE_AFTER_SIGNAL", 1000))

    def test_e1_and_e2_activate_at_signal_availability(self):
        for method in ("E1", "E2"):
            with self.subTest(method=method):
                self.assertEqual(order_activation_time(method, 1000), ("ACTIVATE_AFTER_SIGNAL", 1000))

    def test_e3_waits_without_completed_confirmation(self):
        for method in ("E3_3M", "E3_5M"):
            with self.subTest(method=method):
                self.assertEqual(
                    order_activation_time(method, 1000),
                    ("WAIT_FOR_COMPLETED_CONFIRMATION", None),
                )

    def test_e3_activates_only_at_confirmation_availability(self):
        self.assertEqual(
            order_activation_time("E3_3M", 1000, 4000),
            ("ACTIVATE_AFTER_CONFIRMATION", 4000),
        )

    def test_confirmation_cannot_precede_signal(self):
        with self.assertRaises(PaperOrderProtocolError):
            order_activation_time("E3_5M", 4000, 3000)

    def test_unknown_method_rejected(self):
        with self.assertRaises(PaperOrderProtocolError):
            order_activation_time("E4", 1000)

    def test_order_is_not_active_before_signal(self):
        self.assertEqual(
            classify_order_readiness("E0", signal_available_at_ms=1000, observation_at_ms=999),
            "NOT_YET_ACTIVE",
        )

    def test_e3_is_not_active_before_confirmation(self):
        self.assertEqual(
            classify_order_readiness(
                "E3_5M", signal_available_at_ms=1000,
                confirmation_available_at_ms=4000, observation_at_ms=3999,
            ),
            "NOT_YET_ACTIVE",
        )

    def test_e3_no_confirmation_remains_waiting(self):
        self.assertEqual(
            classify_order_readiness("E3_3M", signal_available_at_ms=1000, observation_at_ms=9000),
            "WAIT_FOR_COMPLETED_CONFIRMATION",
        )

    def test_expiry_uses_earliest_applicable_cap(self):
        self.assertEqual(
            order_expiry_time(
                1000, source_expiry_at_ms=20000,
                family_invalidation_at_ms=9000, max_wait_ms=10000,
            ),
            9000,
        )

    def test_source_expiry_caps_timeout(self):
        self.assertEqual(
            order_expiry_time(1000, source_expiry_at_ms=5000, max_wait_ms=10000),
            5000,
        )

    def test_invalidation_is_terminal_at_or_before_observation(self):
        self.assertEqual(
            classify_order_readiness(
                "E1", signal_available_at_ms=1000, observation_at_ms=5000,
                family_invalidation_at_ms=4000,
            ),
            "INVALIDATED",
        )

    def test_expiry_is_exclusive(self):
        self.assertEqual(
            classify_order_readiness(
                "E2", signal_available_at_ms=1000, observation_at_ms=61000,
                max_wait_ms=60000,
            ),
            "EXPIRED",
        )

    def test_earlier_source_expiry_wins_over_later_invalidation(self):
        self.assertEqual(
            classify_order_readiness(
                "E1", signal_available_at_ms=1000, observation_at_ms=9000,
                source_expiry_at_ms=5000, family_invalidation_at_ms=8000,
                max_wait_ms=10000,
            ),
            "EXPIRED",
        )

    def test_earlier_timeout_wins_over_later_invalidation(self):
        self.assertEqual(
            classify_order_readiness(
                "E2", signal_available_at_ms=1000, observation_at_ms=9000,
                family_invalidation_at_ms=8000, max_wait_ms=3000,
            ),
            "EXPIRED",
        )

    def test_invalidation_wins_when_it_sets_earliest_expiry(self):
        self.assertEqual(
            classify_order_readiness(
                "E1", signal_available_at_ms=1000, observation_at_ms=9000,
                source_expiry_at_ms=10000, family_invalidation_at_ms=5000,
                max_wait_ms=20000,
            ),
            "INVALIDATED",
        )

    def test_e0_e3_are_reference_proxies_not_fills(self):
        self.assertEqual(
            classify_order_readiness("E0", signal_available_at_ms=1000, observation_at_ms=1000),
            "MARKET_REFERENCE_PROXY_ONLY",
        )
        self.assertEqual(
            classify_order_readiness(
                "E3_3M", signal_available_at_ms=1000,
                confirmation_available_at_ms=2000, observation_at_ms=2000,
            ),
            "MARKET_REFERENCE_PROXY_ONLY",
        )

    def test_e1_e2_are_hypotheses_without_fill_claim(self):
        for method in ("E1", "E2"):
            with self.subTest(method=method):
                self.assertEqual(
                    classify_order_readiness(method, signal_available_at_ms=1000, observation_at_ms=1000),
                    "LIMIT_HYPOTHESIS_ACTIVE_NO_FILL_CLAIM",
                )

    def test_order_emission_is_disabled_even_if_external_flags_true(self):
        self.assertFalse(ORDER_EMISSION_ENABLED)
        with patch.object(protocol, "ORDER_EMISSION_ENABLED", True), \
             patch.object(protocol, "POSITION_SIZING_POLICY", {"synthetic": True}), \
             patch.object(protocol, "MAX_CONCURRENT_POSITIONS", 99):
            self.assertFalse(paper_order_emission_gate(
                protocol_accepted=True, risk_policy_accepted=True,
                explicit_paper_venue_approved=True,
            ))

    def test_invalid_timestamps_and_expiry_rejected(self):
        for value in (True, 0, -1, 1.5, "1000"):
            with self.subTest(value=value):
                with self.assertRaises(PaperOrderProtocolError):
                    order_activation_time("E0", value)
        with self.assertRaises(PaperOrderProtocolError):
            order_expiry_time(1000, source_expiry_at_ms=1000)


if __name__ == "__main__":
    unittest.main()

"""Stage 3B risk-policy readiness guard tests."""
import unittest

from phase3_paper_risk_policy_v1 import (
    REQUIRED_FIELDS,
    assess_stage3b_readiness,
    validate_risk_policy_record,
)


def complete_policy():
    return {
        "policy_id": "SYNTHETIC-TEST-ONLY",
        "policy_version": "v1",
        "scope": "PHASE3_PROSPECTIVE_PAPER_ONLY",
        "equity_basis": "FIXED_HYPOTHETICAL_USDT",
        "equity_currency": "USDT",
        "equity_source": "SYNTHETIC_TEST_ONLY",
        "equity_reset_policy": "SYNTHETIC_TEST_ONLY",
        "equity_replenishment_policy": "SYNTHETIC_TEST_ONLY",
        "drawdown_treatment": "SYNTHETIC_TEST_ONLY",
        "fixed_hypothetical_equity_amount": "10000",
        "risk_fraction_per_position": "0.005",
        "max_gross_leverage": "1",
        "max_total_open_risk_fraction": "0.005",
        "max_concurrent_positions": 2,
        "max_positions_per_asset": 1,
        "max_positions_per_overlap_cluster": 1,
        "max_overlap_cluster_exposure_fraction": "0.005",
        "risk_budget_includes_fees_and_slippage": True,
        "stop_trigger_reference": "last",
        "taker_fee_rate": "0.0005",
        "slippage_stress_bps": "2",
        "instrument_metadata_effective_date_required": True,
        "contract_rounding_policy": "FLOOR_LOT_REJECT_BELOW_MIN",
        "portfolio_conflict_policy": "ONE_POSITION_PER_ASSET",
        "approval_reference": "SYNTHETIC-TEST-ONLY-NOT-AN-APPROVAL",
    }


class Stage3BRiskPolicyTests(unittest.TestCase):
    def test_no_policy_is_blocked_and_lists_required_fields(self):
        result = assess_stage3b_readiness()
        self.assertFalse(result["ready"])
        self.assertEqual(result["status"], "BLOCKED_POLICY_NOT_DEFINED")
        self.assertEqual(set(result["missing_fields"]), set(REQUIRED_FIELDS))
        self.assertFalse(result["position_sizing_enabled"])
        self.assertFalse(result["order_emission_enabled"])

    def test_partial_policy_is_blocked(self):
        result = assess_stage3b_readiness({"policy_id": "partial"})
        self.assertFalse(result["ready"])
        self.assertEqual(result["status"], "BLOCKED_POLICY_INCOMPLETE_OR_INVALID")
        self.assertIn("risk_fraction_per_position", result["missing_fields"])

    def test_complete_synthetic_policy_is_valid_but_not_approved(self):
        policy = complete_policy()
        self.assertTrue(validate_risk_policy_record(policy)["valid"])
        result = assess_stage3b_readiness(policy)
        self.assertFalse(result["ready"])
        self.assertEqual(result["status"], "BLOCKED_REQUIRES_SEPARATE_POLICY_APPROVAL")
        self.assertFalse(result["position_sizing_enabled"])
        self.assertFalse(result["order_emission_enabled"])

    def test_owner_confirmed_risk_contract_is_required_and_costs_are_inside_budget(self):
        policy = complete_policy()
        self.assertTrue(validate_risk_policy_record(policy)["valid"])
        self.assertEqual(assess_stage3b_readiness(policy)["approval_status"], "OWNER_CONFIRMED_RISK_LIMITS_ONLY")
        for field, value in (
            ("risk_fraction_per_position", "0.004"),
            ("max_gross_leverage", "2"),
            ("taker_fee_rate", "0.0004"),
            ("slippage_stress_bps", "3"),
            ("risk_budget_includes_fees_and_slippage", False),
        ):
            with self.subTest(field=field):
                changed = complete_policy()
                changed[field] = value
                self.assertFalse(validate_risk_policy_record(changed)["valid"])

    def test_fixed_equity_requires_positive_explicit_amount(self):
        policy = complete_policy()
        policy.pop("fixed_hypothetical_equity_amount")
        self.assertIn(
            "fixed_hypothetical_equity_amount must be a finite decimal",
            validate_risk_policy_record(policy)["errors"],
        )
        policy["fixed_hypothetical_equity_amount"] = "0"
        self.assertIn(
            "fixed_hypothetical_equity_amount must be positive",
            validate_risk_policy_record(policy)["errors"],
        )

    def test_paper_venue_equity_requires_source_not_fixed_amount(self):
        policy = complete_policy()
        policy["equity_basis"] = "PAPER_VENUE_EQUITY"
        policy["equity_source"] = "SYNTHETIC_PAPER_VENUE_BALANCE_FEED"
        policy.pop("fixed_hypothetical_equity_amount")
        self.assertTrue(validate_risk_policy_record(policy)["valid"])
        policy["fixed_hypothetical_equity_amount"] = "10000"
        self.assertIn(
            "paper-venue equity must not include a fixed hypothetical equity amount",
            validate_risk_policy_record(policy)["errors"],
        )

    def test_equity_reset_replenishment_and_drawdown_rules_are_required(self):
        for field in ("equity_reset_policy", "equity_replenishment_policy", "drawdown_treatment"):
            with self.subTest(field=field):
                policy = complete_policy()
                policy[field] = ""
                self.assertIn(
                    f"{field} must be a non-empty string",
                    validate_risk_policy_record(policy)["errors"],
                )

    def test_per_position_risk_cannot_exceed_total_open_risk(self):
        policy = complete_policy()
        policy["risk_fraction_per_position"] = "0.02"
        self.assertIn(
            "per-position risk cannot exceed total open-risk cap",
            validate_risk_policy_record(policy)["errors"],
        )

    def test_risk_fractions_cannot_exceed_one(self):
        policy = complete_policy()
        policy["max_total_open_risk_fraction"] = "1.1"
        self.assertIn(
            "risk fractions must not exceed 1",
            validate_risk_policy_record(policy)["errors"],
        )

    def test_boolean_is_not_a_valid_decimal_or_integer_limit(self):
        policy = complete_policy()
        policy["risk_fraction_per_position"] = True
        policy["max_concurrent_positions"] = True
        result = validate_risk_policy_record(policy)
        self.assertFalse(result["valid"])
        self.assertTrue(any("risk_fraction_per_position" in e for e in result["errors"]))
        self.assertTrue(any("max_concurrent_positions" in e for e in result["errors"]))

    def test_zero_and_negative_limits_are_rejected(self):
        for field, value in (
            ("max_gross_leverage", "0"),
            ("max_concurrent_positions", 0),
            ("slippage_stress_bps", "-1"),
        ):
            with self.subTest(field=field):
                policy = complete_policy()
                policy[field] = value
                self.assertFalse(validate_risk_policy_record(policy)["valid"])

    def test_unknown_stop_trigger_reference_rejected(self):
        policy = complete_policy()
        policy["stop_trigger_reference"] = "ohlc"
        self.assertIn(
            "stop_trigger_reference must be an explicitly selected last, mark, or index model",
            validate_risk_policy_record(policy)["errors"],
        )

    def test_effective_dated_metadata_is_mandatory(self):
        policy = complete_policy()
        policy["instrument_metadata_effective_date_required"] = False
        self.assertIn(
            "effective-dated instrument metadata must be required",
            validate_risk_policy_record(policy)["errors"],
        )

    def test_contract_quantity_must_floor_and_reject_below_minimum(self):
        policy = complete_policy()
        policy["contract_rounding_policy"] = "ROUND_UP_TO_MIN"
        self.assertIn(
            "contract rounding must floor to lot size and reject below minimum",
            validate_risk_policy_record(policy)["errors"],
        )

    def test_unknown_portfolio_conflict_policy_rejected(self):
        policy = complete_policy()
        policy["portfolio_conflict_policy"] = "WHATEVER_FITS"
        self.assertIn(
            "portfolio_conflict_policy must be explicit",
            validate_risk_policy_record(policy)["errors"],
        )

    def test_policy_version_is_required_and_nonempty(self):
        policy = complete_policy()
        policy.pop("policy_version")
        self.assertIn("policy_version", validate_risk_policy_record(policy)["missing_fields"])
        policy = complete_policy()
        policy["policy_version"] = " "
        self.assertIn("policy_version must be a non-empty string", validate_risk_policy_record(policy)["errors"])

    def test_scope_must_be_prospective_paper_only(self):
        policy = complete_policy()
        policy["scope"] = "LIVE_TRADING"
        self.assertIn("scope must be PHASE3_PROSPECTIVE_PAPER_ONLY", validate_risk_policy_record(policy)["errors"])

    def test_missing_approval_reference_rejected(self):
        policy = complete_policy()
        policy["approval_reference"] = ""
        self.assertIn(
            "approval_reference must be a non-empty string",
            validate_risk_policy_record(policy)["errors"],
        )


if __name__ == "__main__":
    unittest.main()

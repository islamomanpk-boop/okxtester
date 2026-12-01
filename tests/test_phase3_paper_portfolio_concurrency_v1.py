"""Synthetic-only tests for portfolio concurrency validation."""
import unittest
from phase3_paper_portfolio_concurrency_v1 import validate_portfolio_concurrency


def policy():
    return {"policy_id":"SYNTHETIC-ONLY","policy_version":"v-test-1",
        "max_concurrent_positions":3,"max_positions_per_asset":2,
        "max_positions_per_overlap_cluster":2,"max_overlap_cluster_exposure_fraction":"0.60",
        "max_total_open_risk_fraction":"0.03","max_gross_leverage":"2",
        "portfolio_conflict_policy":"INDEPENDENT_HEDGED_POSITIONS"}


def pos(pid="p1", asset="BTC-USDT-SWAP", cluster="MAJORS", direction="LONG",
        risk="0.01", gross="0.40", version="v-test-1"):
    return {"position_id":pid,"policy_version":version,"asset":asset,
        "overlap_cluster":cluster,"direction":direction,"risk_fraction":risk,
        "gross_exposure_fraction":gross}


class PortfolioConcurrencyTests(unittest.TestCase):
    def test_empty_portfolio_passes_validation_only(self):
        r=validate_portfolio_concurrency(policy(),[])
        self.assertTrue(r["valid"]); self.assertEqual(r["status"],"VALIDATION_ONLY_PASS")
        self.assertFalse(r["position_sizing_enabled"]); self.assertFalse(r["order_emission_enabled"])

    def test_aggregate_risk_cap(self):
        r=validate_portfolio_concurrency(policy(),[pos("a",risk="0.02"),
            pos("b","ETH-USDT-SWAP","ALT",risk="0.02")])
        self.assertIn("aggregate open-risk cap exceeded",r["errors"])

    def test_aggregate_gross_cap(self):
        r=validate_portfolio_concurrency(policy(),[pos("a",gross="1.1"),
            pos("b","ETH-USDT-SWAP","ALT",gross="1.0")])
        self.assertIn("aggregate gross leverage cap exceeded",r["errors"])

    def test_concurrent_position_cap(self):
        ps=[pos("a"),pos("b","ETH-USDT-SWAP","ALT"),
            pos("c","SOL-USDT-SWAP","ALT"),pos("d","DOGE-USDT-SWAP","ALT")]
        self.assertIn("maximum concurrent positions exceeded",
                      validate_portfolio_concurrency(policy(),ps)["errors"])

    def test_per_asset_cap(self):
        p=policy(); p["max_positions_per_asset"]=1
        r=validate_portfolio_concurrency(p,[pos("a"),pos("b",cluster="SECONDARY",direction="SHORT")])
        self.assertIn("maximum positions per asset exceeded: BTC-USDT-SWAP",r["errors"])

    def test_one_position_per_asset_policy(self):
        p=policy(); p["portfolio_conflict_policy"]="ONE_POSITION_PER_ASSET"
        r=validate_portfolio_concurrency(p,[pos("a"),pos("b")])
        self.assertIn("one-position-per-asset conflict: BTC-USDT-SWAP",r["errors"])

    def test_net_policy_blocks_ambiguous_opposing_signals(self):
        p=policy(); p["portfolio_conflict_policy"]="NET_BY_ASSET"
        r=validate_portfolio_concurrency(p,[pos("a"),pos("b",direction="SHORT")])
        self.assertTrue(any("opposing directions" in e for e in r["errors"]))

    def test_hedged_positions_still_count_gross_and_risk(self):
        r=validate_portfolio_concurrency(policy(),[pos("a"),pos("b",cluster="SECONDARY",direction="SHORT")])
        self.assertTrue(r["valid"]); self.assertEqual(r["metrics"]["aggregate_gross_exposure_fraction"],"0.80")

    def test_overlap_cluster_count_and_exposure(self):
        p=policy(); p["max_positions_per_overlap_cluster"]=1
        r=validate_portfolio_concurrency(p,[pos("a"),pos("b",asset="ETH-USDT-SWAP")])
        self.assertTrue(any("maximum positions per overlap cluster" in e for e in r["errors"]))
        p["max_positions_per_overlap_cluster"]=2
        r=validate_portfolio_concurrency(p,[pos("a"),pos("b",asset="ETH-USDT-SWAP",gross="0.30")])
        self.assertTrue(any("overlap-cluster exposure cap exceeded" in e for e in r["errors"]))

    def test_missing_cluster_blocks(self):
        p=pos(); p["overlap_cluster"]=""
        self.assertIn("positions[0] overlap cluster mapping is required",
                      validate_portfolio_concurrency(policy(),[p])["errors"])

    def test_duplicate_identity_blocks(self):
        r=validate_portfolio_concurrency(policy(),[pos("same"),
            pos("same","ETH-USDT-SWAP","ALT")])
        self.assertTrue(any("duplicate position_id" in e for e in r["errors"]))

    def test_stale_policy_version_blocks(self):
        r=validate_portfolio_concurrency(policy(),[pos(version="old")])
        self.assertIn("positions[0] policy version mismatch",r["errors"])

    def test_missing_policy_limit_blocks(self):
        p=policy(); p.pop("max_total_open_risk_fraction")
        self.assertEqual(validate_portfolio_concurrency(p,[])["status"],"BLOCKED_POLICY_INCOMPLETE")

    def test_fraction_caps_above_one_are_rejected(self):
        for field in ("max_total_open_risk_fraction", "max_overlap_cluster_exposure_fraction"):
            with self.subTest(field=field):
                p=policy(); p[field]="1.01"
                with self.assertRaises(ValueError):
                    validate_portfolio_concurrency(p,[])

    def test_individual_risk_fraction_above_one_blocks(self):
        r=validate_portfolio_concurrency(policy(),[pos(risk="1.01")])
        self.assertFalse(r["valid"])
        self.assertIn("positions[0] risk_fraction must not exceed 1",r["errors"])

    def test_invalid_decimal_and_direction_block(self):
        p=pos(); p["risk_fraction"]="NaN"; p["direction"]="SIDEWAYS"
        r=validate_portfolio_concurrency(policy(),[p])
        self.assertFalse(r["valid"]); self.assertTrue(any("finite" in e for e in r["errors"]))
        self.assertTrue(any("direction must be LONG or SHORT" in e for e in r["errors"]))


if __name__=="__main__":
    unittest.main()

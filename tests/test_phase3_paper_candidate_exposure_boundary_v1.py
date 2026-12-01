"""Synthetic boundary tests; candidate schema validator is mocked only in unit fixtures."""
import unittest
from unittest.mock import patch

from src.phase3_paper_candidate_exposure_boundary_v1 import (
    assess_candidate_exposure_boundary,
)


def policy():
    return {"policy_id":"SYNTHETIC","policy_version":"v1",
        "max_concurrent_positions":3,"max_positions_per_asset":2,
        "max_positions_per_overlap_cluster":2,"max_overlap_cluster_exposure_fraction":"0.8",
        "max_total_open_risk_fraction":"0.03","max_gross_leverage":"2",
        "portfolio_conflict_policy":"INDEPENDENT_HEDGED_POSITIONS"}


def candidate(cid="c1", asset="BTC", side="LONG", cluster="cluster-a"):
    return {"candidate_id":cid,"candidate_state":"ELIGIBLE",
        "candidate_status":"ELIGIBLE_FOR_FURTHER_VALIDATION",
        "overlap_cluster_status":"FINALIZED","overlap_cluster_id":cluster,
        "asset":asset,"instrument_id":f"{asset}-USDT-SWAP","side":side}


def exposure(cid="c1", asset="BTC", direction="LONG", cluster="cluster-a"):
    return {"candidate_id":cid,"position_id":f"position-{cid}",
        "policy_version":"v1","asset":asset,"instrument":f"{asset}-USDT-SWAP",
        "direction":direction,"overlap_cluster":cluster,
        "risk_fraction":"0.01","gross_exposure_fraction":"0.2"}


class CandidateExposureBoundaryTests(unittest.TestCase):
    def test_valid_binding_still_does_not_approve_or_enable_execution(self):
        with patch("src.phase3_paper_candidate_exposure_boundary_v1.validate_candidate_event"):
            result=assess_candidate_exposure_boundary([candidate()],[exposure()],policy())
        self.assertEqual(result["status"],"BLOCKED_REQUIRES_SEPARATE_POLICY_APPROVAL")
        self.assertFalse(result["valid"])
        self.assertFalse(result["position_sizing_enabled"])
        self.assertFalse(result["order_emission_enabled"])
        self.assertEqual(result["candidate_count"],1)

    def test_candidate_schema_validation_is_mandatory(self):
        result=assess_candidate_exposure_boundary([candidate()],[exposure()],policy())
        self.assertFalse(result["valid"])
        self.assertIn("failed frozen event validation",result["errors"][0])

    def test_pending_candidate_is_not_accepted(self):
        c=candidate(); c["candidate_state"]="PENDING_FIRST_MINUTE"
        with patch("src.phase3_paper_candidate_exposure_boundary_v1.validate_candidate_event"):
            result=assess_candidate_exposure_boundary([c],[exposure()],policy())
        self.assertIn("is not eligible",result["errors"][0])

    def test_unfinalized_overlap_cluster_is_not_accepted(self):
        c=candidate(); c["overlap_cluster_status"]="PENDING"; c["overlap_cluster_id"]=None
        with patch("src.phase3_paper_candidate_exposure_boundary_v1.validate_candidate_event"):
            result=assess_candidate_exposure_boundary([c],[exposure(cluster=None)],policy())
        self.assertIn("overlap cluster is not finalized",result["errors"][0])

    def test_missing_exposure_binding_blocks(self):
        with patch("src.phase3_paper_candidate_exposure_boundary_v1.validate_candidate_event"):
            result=assess_candidate_exposure_boundary([candidate()],[],policy())
        self.assertIn("complete one-to-one set",result["errors"][0])

    def test_duplicate_exposure_binding_blocks(self):
        with patch("src.phase3_paper_candidate_exposure_boundary_v1.validate_candidate_event"):
            result=assess_candidate_exposure_boundary([candidate()],[exposure(),exposure()],policy())
        self.assertTrue(any("duplicate exposure binding" in e for e in result["errors"]))

    def test_asset_direction_and_cluster_mismatch_block(self):
        bad=exposure(asset="ETH",direction="SHORT",cluster="other")
        with patch("src.phase3_paper_candidate_exposure_boundary_v1.validate_candidate_event"):
            result=assess_candidate_exposure_boundary([candidate()],[bad],policy())
        self.assertEqual(sum("does not match" in e for e in result["errors"]),4)

    def test_candidate_without_finalized_cluster_blocks_even_with_position(self):
        c=candidate(); c["overlap_cluster_id"]=""
        with patch("src.phase3_paper_candidate_exposure_boundary_v1.validate_candidate_event"):
            result=assess_candidate_exposure_boundary([c],[exposure(cluster="")],policy())
        self.assertTrue(any("overlap cluster is not finalized" in e for e in result["errors"]))


if __name__=="__main__":
    unittest.main()

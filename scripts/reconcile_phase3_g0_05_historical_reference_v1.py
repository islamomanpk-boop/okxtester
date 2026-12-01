#!/usr/bin/env python3
"""Read-only G0-04/G0-05 historical reference reconciliation.

This audits frozen historical artifacts only. It does not call the prospective
candidate engine, emit prospective events, write a paper ledger, or imply fills.
"""
from __future__ import annotations
import argparse, csv, hashlib, json
from collections import Counter
from pathlib import Path

EXPECTED_MANIFEST = "8458ca73f07db7d3ff4517123dd0d6b33acb39e99174ecd39056b585a9988c82"
EXPECTED_FAMILIES = {
    "SUPPORT_REJECTION": 558,
    "RESISTANCE_REJECTION": 596,
    "BREAKOUT_CONTINUATION": 2861,
    "FAILED_BREAKOUT_REVERSAL": 932,
}
EXPECTED_DISPOSITIONS = {
    "ELIGIBLE_FOR_FURTHER_VALIDATION": 2856,
    "REJECTED": 1884,
    "EXPIRED": 207,
    "CENSORED": 0,
}


def fail(message: str) -> None:
    raise RuntimeError("HISTORICAL REFERENCE RECONCILIATION FAIL-CLOSED: " + message)


def read_csv(path: Path) -> list[dict[str, str]]:
    if not path.is_file():
        fail(f"missing required artifact file: {path}")
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if not reader.fieldnames:
            fail(f"missing CSV header: {path}")
        return list(reader)


def norm(value) -> str:
    return "" if value is None else str(value).strip()


def candidate_id(source_event_id: str, family: str, rule_version: str) -> str:
    payload = "\x1f".join((source_event_id, family, rule_version)).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--g004-dir", type=Path, required=True)
    ap.add_argument("--g005-dir", type=Path, required=True)
    ap.add_argument("--output", type=Path, required=True)
    args = ap.parse_args()

    canonical = read_csv(args.g005_dir / "canonical" / "g0_05_canonical_candidate_ledger.csv")
    if len(canonical) != 4947:
        fail(f"canonical row count {len(canonical)} != 4947")

    by_key, breakout_candidates = {}, {}
    candidate_ids, family_counts, disposition_counts = set(), Counter(), Counter()
    for index, row in enumerate(canonical, 2):
        family, source_id = norm(row.get("family")), norm(row.get("source_event_id"))
        cid, rule = norm(row.get("candidate_id")), norm(row.get("candidate_rule_version"))
        if not family or not source_id or not cid or not rule:
            fail(f"canonical row {index} has missing identity fields")
        key = (family, source_id)
        if key in by_key or cid in candidate_ids:
            fail(f"duplicate canonical family/source identity or candidate ID at row {index}")
        expected_id = candidate_id(source_id, family, rule)
        if expected_id != cid:
            fail(f"candidate ID formula mismatch at row {index}")
        if norm(row.get("source_sha256_manifest_id")) != EXPECTED_MANIFEST:
            fail(f"source manifest mismatch at canonical row {index}")
        by_key[key] = row
        candidate_ids.add(cid)
        family_counts[family] += 1
        disposition_counts[norm(row.get("candidate_status"))] += 1
        if family == "BREAKOUT_CONTINUATION":
            breakout_candidates[source_id] = row

    if dict(family_counts) != EXPECTED_FAMILIES:
        fail(f"family totals differ: {dict(family_counts)}")
    actual_dispositions = {key: disposition_counts.get(key, 0) for key in EXPECTED_DISPOSITIONS}
    if actual_dispositions != EXPECTED_DISPOSITIONS:
        fail(f"disposition totals differ: {actual_dispositions}")

    source_files = {
        "rejection": args.g005_dir / "rejection_source_dispositions.csv",
        "breakout": args.g005_dir / "breakout_source_dispositions.csv",
        "failed_breakout": args.g005_dir / "failed_breakout_source_dispositions.csv",
    }
    expected_source_rows = {"rejection": 1154, "breakout": 2861, "failed_breakout": 932}
    source_rows = {name: read_csv(path) for name, path in source_files.items()}
    for name, rows in source_rows.items():
        if len(rows) != expected_source_rows[name]:
            fail(f"{name} source row count {len(rows)} != {expected_source_rows[name]}")

    shared_fields = (
        "family", "asset", "side", "boundary_side", "snapshot_id",
        "snapshot_available_at_ts_ms", "snapshot_valid_from_ts_ms",
        "snapshot_valid_until_ts_ms", "frozen_upper_boundary", "frozen_lower_boundary",
        "channel_width_pct", "threshold_policy_id", "threshold_population_id",
        "threshold_value", "threshold_percentile", "threshold_calibration_start_ts_ms",
        "threshold_calibration_end_ts_ms", "threshold_prior_observation_count",
        "efficiency_value", "efficiency_limit", "overlap_value", "overlap_minimum",
        "source_sha256_manifest_id", "signal_candle_open_ts_ms",
        "signal_candle_close_ts_ms", "signal_available_at_ts_ms", "confirmation_rule_id",
        "confirmation_bar_interval_ms", "confirmation_status", "event_observed_at_ts_ms",
        "decluster_policy_id", "expiry_rule_id", "expiry_ts_ms",
        "source_reconciliation_status", "source_join_cardinality",
    )
    allowed_families = {
        "rejection": {"SUPPORT_REJECTION", "RESISTANCE_REJECTION"},
        "breakout": {"BREAKOUT_CONTINUATION"},
        "failed_breakout": {"FAILED_BREAKOUT_REVERSAL"},
    }
    matched, eligible_first_minute, noneligible_first_minute_blank = Counter(), 0, 0

    for name, rows in source_rows.items():
        for n, source in enumerate(rows, 2):
            family = norm(source.get("family"))
            if family not in allowed_families[name]:
                fail(f"unexpected {name} family {family!r} at row {n}")
            if name == "failed_breakout":
                linked_breakout = breakout_candidates.get(norm(source.get("source_breakout_source_event_id")))
                if linked_breakout is None:
                    fail(f"failed-breakout source row {n} has no linked canonical breakout source")
                confirmation_identity = (
                    norm(source.get("confirmation_ts_ms"))
                    if norm(source.get("confirmation_status")) == "CONFIRMED"
                    else "NO_CONFIRMATION"
                )
                canonical_source_id = "|".join((
                    norm(linked_breakout.get("candidate_id")),
                    confirmation_identity,
                    norm(source.get("candidate_rule_version")),
                ))
            else:
                canonical_source_id = norm(source.get("source_event_id"))
            target = by_key.get((family, canonical_source_id))
            if target is None:
                fail(f"{name} source row {n} has no canonical family/source match")
            for field in shared_fields:
                left, right = norm(source.get(field)), norm(target.get(field))
                if left != right:
                    fail(f"{name} row {n} field {field} differs: source={left!r} canonical={right!r}")
            if norm(source.get("disposition")) != norm(target.get("candidate_status")):
                fail(f"{name} row {n} disposition differs from canonical status")
            first_minute = norm(target.get("first_eligible_execution_bar_open_ts_ms"))
            available = norm(target.get("signal_available_at_ts_ms"))
            if norm(target.get("candidate_status")) == "ELIGIBLE_FOR_FURTHER_VALIDATION":
                if not first_minute or first_minute != available:
                    fail(f"eligible {name} row {n} first-minute timestamp is not exact")
                eligible_first_minute += 1
            else:
                if first_minute not in {"", "NOT_APPLICABLE", "NONE"}:
                    fail(f"noneligible {name} row {n} improperly exposes first-minute timestamp")
                noneligible_first_minute_blank += 1
            matched[name] += 1

    raw_crossings = read_csv(args.g004_dir / "unique_raw_crossing_events_with_six_variants.csv")
    thresholds = read_csv(args.g004_dir / "causal_thresholds_by_context.csv")
    if len(raw_crossings) != 2861:
        fail(f"G0-04 raw crossing count {len(raw_crossings)} != 2861")
    breakout_by_key = {
        (norm(x["asset"]), norm(x["direction"]), norm(x["signal_time_ms"]),
         norm(x["snapshot_available_at_ts_ms"])): x
        for x in source_rows["breakout"]
    }
    if len(breakout_by_key) != 2861:
        fail("G0-05 breakout source identities are not unique")
    threshold_by_key = {
        (norm(x["asset"]), norm(x["snapshot_ms"]), norm(x["policy"]), norm(x["population"])): x
        for x in thresholds
    }
    raw_joined = threshold_values_checked = 0
    for n, raw in enumerate(raw_crossings, 2):
        key = (norm(raw["asset"]), norm(raw["direction"]), norm(raw["signal_time_ms"]),
               norm(raw["context_snapshot_ms"]))
        source = breakout_by_key.get(key)
        if source is None:
            fail(f"G0-04 raw crossing row {n} has no exact G0-05 source match")
        tkey = (norm(raw["asset"]), norm(raw["context_snapshot_ms"]),
                "EXPANDING_PRIOR", "UNIQUE_4H_FEATURE_ROWS")
        threshold = threshold_by_key.get(tkey)
        for raw_field, source_field in (
            ("upper", "frozen_upper_boundary"),
            ("lower", "frozen_lower_boundary"),
            ("channel_width_pct", "channel_width_pct"),
        ):
            if norm(raw[raw_field]) != norm(source[source_field]):
                fail(f"{raw_field} mismatch at raw crossing row {n}")
        raw_strict = norm(raw["EXPANDING_PRIOR__UNIQUE_4H_FEATURE_ROWS__strict"]).lower() == "true"
        raw_broad = norm(raw["EXPANDING_PRIOR__UNIQUE_4H_FEATURE_ROWS__broad"]).lower() == "true"
        if threshold is None:
            expected_label = "WARMUP"
            if norm(source["threshold_value"]) not in {"", "NOT_APPLICABLE"}:
                fail(f"warmup row {n} unexpectedly carries a threshold value")
        else:
            prior = int(norm(threshold["prior_context_count"]))
            if prior < 180:
                fail(f"threshold table contains immature prior at raw crossing row {n}")
            expected_label = "STRICT_P25" if raw_strict else "BROAD_ONLY" if raw_broad else "NOT_ELIGIBLE"
            percentile = "25" if expected_label == "STRICT_P25" else "40"
            expected_threshold = norm(threshold["p25"] if percentile == "25" else threshold["p40"])
            if norm(source["threshold_percentile"]) != percentile:
                fail(f"threshold percentile mismatch at raw crossing row {n}")
            if norm(source["threshold_value"]) != expected_threshold:
                fail(f"expanding-prior threshold value mismatch at raw crossing row {n}")
            threshold_values_checked += 1
        if norm(source["causal_cohort_label"]) != expected_label:
            fail(f"causal cohort label mismatch at raw crossing row {n}")
        raw_joined += 1

    failed_links = 0
    for n, source in enumerate(source_rows["failed_breakout"], 2):
        breakout = breakout_candidates.get(norm(source.get("source_breakout_source_event_id")))
        if breakout is None:
            fail(f"failed-breakout source row {n} has no linked canonical breakout")
        confirmation_identity = (
            norm(source.get("confirmation_ts_ms"))
            if norm(source.get("confirmation_status")) == "CONFIRMED"
            else "NO_CONFIRMATION"
        )
        failed_source_id = "|".join((
            norm(breakout.get("candidate_id")),
            confirmation_identity,
            norm(source.get("candidate_rule_version")),
        ))
        target = by_key.get(("FAILED_BREAKOUT_REVERSAL", failed_source_id))
        if target is None:
            fail(f"failed-breakout canonical identity missing at row {n}")
        if norm(target.get("source_breakout_candidate_id")) != norm(breakout.get("candidate_id")):
            fail(f"failed-breakout canonical link mismatch at row {n}")
        if norm(target.get("repeated_signal_group_id")) != norm(breakout.get("repeated_signal_group_id")):
            fail(f"failed-breakout repeated-signal group inheritance mismatch at row {n}")
        failed_links += 1

    result = {
        "status": "PHASE3_G0_05_HISTORICAL_REFERENCE_RECONCILIATION_PASS",
        "mode": "READ_ONLY_HISTORICAL_REFERENCE_ONLY",
        "prospective_engine_invoked": False,
        "prospective_candidate_events_emitted": 0,
        "paper_ledger_written": False,
        "canonical_rows": len(canonical),
        "family_counts": dict(family_counts),
        "disposition_counts": actual_dispositions,
        "source_to_canonical_matches": dict(matched),
        "eligible_first_minute_timestamps_checked": eligible_first_minute,
        "noneligible_first_minute_fields_blank": noneligible_first_minute_blank,
        "g004_raw_crossings_joined_to_g005": raw_joined,
        "expanding_prior_threshold_values_checked": threshold_values_checked,
        "failed_breakout_source_links_checked": failed_links,
        "exact_15m_minute_event_hash_manifests": "NOT_PRESENT_IN_G0_04_G0_05_REFERENCE_ARTIFACTS; NOT_CLAIMED",
        "limitations": [
            "This is source-to-canonical historical reference reconciliation, not a replay of the prospective engine.",
            "The archived G0-04/G0-05 artifacts do not contain the prospective candle-ledger event IDs/hashes needed to compare original 15m source manifests.",
            "No historical row is assigned PROSPECTIVE_MARKET_OBSERVATION origin.",
            "No orders, fills, PnL, or execution conclusions are produced.",
        ],
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

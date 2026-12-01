"""Pure causal projections from shared incremental structure and ER/RV observations."""
from __future__ import annotations

ER_CHOPPY_MAX = 0.25
ER_EXPANSION_MIN = 0.50


def phase1_label(structure_state):
    if structure_state == "INSUFFICIENT_STRUCTURE":
        return "INSUFFICIENT_STRUCTURE"
    return "BULLISH_STRUCTURE" if structure_state == "BULLISH_STRUCTURE" else "NOT_BULLISH_STRUCTURE"


def phase2_label(structure_state):
    if structure_state == "INSUFFICIENT_STRUCTURE":
        return "INSUFFICIENT_STRUCTURE"
    return "BEARISH_STRUCTURE" if structure_state == "BEARISH_STRUCTURE" else "NOT_BEARISH_STRUCTURE"


def phase4_label(structure_state, metrics):
    if structure_state == "INSUFFICIENT_STRUCTURE" or metrics.get("regime") != "READY":
        return "INSUFFICIENT_HISTORY"
    if (structure_state == "NEUTRAL_STRUCTURE"
        and metrics["er"] <= ER_CHOPPY_MAX
        and metrics["rv"] >= metrics["rv_threshold"]):
        return "CHOPPY_HIGH_VOL"
    return "NOT_CHOPPY_HIGH_VOL"


def phase5_label(metrics):
    if metrics.get("regime") != "READY":
        return "INSUFFICIENT_HISTORY"
    if metrics["er"] >= ER_EXPANSION_MIN:
        displacement = metrics.get("displacement_24bar_pct")
        if displacement is None or displacement == 0:
            return "INSUFFICIENT_HISTORY"
        return "UPWARD_EXPANSION" if displacement > 0 else "DOWNWARD_EXPANSION"
    return "NOT_EXPANSION"


def project_observation(structure_observation, metrics_observation):
    """Join same-asset/same-4H evidence without using any future bar."""
    for key in ("asset", "bar_ts_ms", "available_ts_ms"):
        if structure_observation.get(key) != metrics_observation.get(key):
            raise ValueError(f"structure/metrics {key} mismatch")
    structure = structure_observation["structure_state"]
    return {
        "asset": structure_observation["asset"],
        "bar_ts_ms": structure_observation["bar_ts_ms"],
        "available_ts_ms": structure_observation["available_ts_ms"],
        "structure_state": structure,
        **{key: structure_observation.get(key) for key in (
            "high_pivot_1_ts_ms", "high_pivot_2_ts_ms",
            "high_pivot_1_confirmed_ts_ms", "high_pivot_2_confirmed_ts_ms",
            "low_pivot_1_ts_ms", "low_pivot_2_ts_ms",
            "low_pivot_1_confirmed_ts_ms", "low_pivot_2_confirmed_ts_ms",
        )},
        "phase1_label": phase1_label(structure),
        "phase2_label": phase2_label(structure),
        "phase4_label": phase4_label(structure, metrics_observation),
        "phase5_label": phase5_label(metrics_observation),
        "er": metrics_observation.get("er"),
        "rv": metrics_observation.get("rv"),
        "rv_threshold": metrics_observation.get("rv_threshold"),
        "rv_percentile_rank": metrics_observation.get("rv_percentile_rank"),
        "displacement_24bar_pct": metrics_observation.get("displacement_24bar_pct"),
        "prior_rv_count": metrics_observation.get("prior_rv_count"),
        "observation_status": (
            "GAP_RESET" if "GAP_RESET" in (
                structure_observation.get("observation_status"),
                metrics_observation.get("observation_status"),
            ) else "OK"
        ),
    }

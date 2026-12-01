"""Frozen repeated-signal and interval-graph dependence metadata for Phase 3.

Grouping is metadata only. It never filters, merges, or changes candidate status.
"""
from __future__ import annotations

from collections import defaultdict
from typing import Any

MINUTE_MS = 60_000
REJECTION_WINDOW_MS = 24 * 60 * MINUTE_MS
BREAKOUT_WINDOW_MS = 12 * 60 * MINUTE_MS
FOUR_HOURS_MS = 4 * 60 * 60 * 1000
ASSETS = ("BTC", "ETH", "SOL", "DOGE", "AVAX")
DECLUSTER_POLICY_ID = "G0_05_INTERVAL_GRAPH_METADATA_V1"


class DependenceMetadataError(ValueError):
    """Invalid source identity or overlap-window input."""


def rejection_repeated_signal_group_id(
    asset: str, direction: str, snapshot_index: int, segment_id: int,
) -> str:
    if asset not in ASSETS or not isinstance(direction, str) or direction.lower() not in {"upper", "lower"}:
        raise DependenceMetadataError("rejection repeated-group identity is incomplete")
    direction = direction.lower()
    if isinstance(snapshot_index, bool) or isinstance(segment_id, bool):
        raise DependenceMetadataError("snapshot_index and segment_id must be integers")
    try:
        snapshot_index, segment_id = int(snapshot_index), int(segment_id)
    except (TypeError, ValueError, OverflowError) as exc:
        raise DependenceMetadataError("snapshot_index and segment_id must be integers") from exc
    if snapshot_index < 0 or segment_id < 0:
        raise DependenceMetadataError("snapshot_index and segment_id cannot be negative")
    # G0-05 canonical rejection group IDs preserve lowercase source direction.
    return (
        f"{asset}|rejection|{direction.lower()}|snapshot_{snapshot_index}|segment_{segment_id}"
    )


def breakout_repeated_signal_group_id(
    asset: str, direction: str, snapshot_ms: int,
) -> str:
    if asset not in ASSETS or direction not in {"UPPER", "LOWER"}:
        raise DependenceMetadataError("breakout repeated-group identity is incomplete")
    if isinstance(snapshot_ms, bool):
        raise DependenceMetadataError("snapshot_ms must be an integer")
    try:
        snapshot_ms = int(snapshot_ms)
    except (TypeError, ValueError, OverflowError) as exc:
        raise DependenceMetadataError("snapshot_ms must be an integer") from exc
    if snapshot_ms <= 0 or snapshot_ms % FOUR_HOURS_MS:
        raise DependenceMetadataError("snapshot_ms must be a positive 4H-aligned timestamp")
    return f"{asset}|breakout|{direction}|snapshot_{snapshot_ms}"


def failed_breakout_repeated_signal_group_id(source_breakout_group_id: str) -> str:
    if not isinstance(source_breakout_group_id, str) or not source_breakout_group_id.strip():
        raise DependenceMetadataError("failed breakout must inherit its source breakout group")
    return source_breakout_group_id


def _exact_int(value: Any, field: str) -> int:
    if isinstance(value, bool):
        raise DependenceMetadataError(f"{field} must be an exact integer")
    try:
        result = int(value)
    except (TypeError, ValueError, OverflowError) as exc:
        raise DependenceMetadataError(f"{field} must be an exact integer") from exc
    if result != value:
        raise DependenceMetadataError(f"{field} must be an exact integer")
    return result


def assign_interval_graph_clusters(
    events: list[dict],
    *,
    start_field: str = "overlap_window_start_ts_ms",
    observed_bars_field: str = "observed_bars",
    interval_ms_field: str = "bar_interval_ms",
) -> tuple[dict[str, dict], dict]:
    """Reproduce the accepted per-asset half-open interval-graph sweep exactly."""
    by_asset: dict[str, list[dict]] = defaultdict(list)
    seen_ids: set[str] = set()
    for event in events:
        if not isinstance(event, dict):
            raise DependenceMetadataError("cluster event must be an object")
        asset = event.get("asset")
        event_id = event.get("event_id")
        if asset not in ASSETS:
            raise DependenceMetadataError("cluster event asset is outside the frozen five-asset universe")
        if not isinstance(event_id, str) or not event_id.strip():
            raise DependenceMetadataError("cluster event_id is missing")
        if event_id in seen_ids:
            raise DependenceMetadataError("duplicate event_id in overlap-cluster input")
        seen_ids.add(event_id)
        start = _exact_int(event.get(start_field), start_field)
        observed = _exact_int(event.get(observed_bars_field), observed_bars_field)
        interval = _exact_int(event.get(interval_ms_field), interval_ms_field)
        if start <= 0 or start % MINUTE_MS or observed <= 0 or observed > 1440 or interval != MINUTE_MS:
            raise DependenceMetadataError("overlap window must have a minute-aligned start and 1–1440 observed 1m bars")
        by_asset[asset].append({
            "asset": asset, "event_id": event_id,
            "start": start, "end": start + observed * interval,
        })

    mapping: dict[str, dict] = {}
    largest = 0
    size_distribution: dict[str, int] = defaultdict(int)
    clusters_by_asset: dict[str, int] = {}
    for asset in sorted(by_asset):
        ordered = sorted(
            by_asset[asset], key=lambda item: (item["start"], item["event_id"])
        )
        cluster_number = 0
        active: list[dict] = []
        cluster_start: int | None = None
        cluster_end: int | None = None

        def finalize() -> None:
            nonlocal largest
            if not active:
                return
            size = len(active)
            largest = max(largest, size)
            size_distribution[str(size)] += 1
            cluster_id = f"{asset}|overlap|{cluster_number:04d}"
            for item in active:
                mapping[item["event_id"]] = {
                    "overlap_cluster_id": cluster_id,
                    "overlap_cluster_size": size,
                    "overlap_window_start_ts_ms": cluster_start,
                    "overlap_window_end_ts_ms": cluster_end,
                    "decluster_policy_id": DECLUSTER_POLICY_ID,
                }

        for item in ordered:
            start, end = item["start"], item["end"]
            if active and start >= cluster_end:
                finalize()
                active = []
                cluster_start = None
                cluster_end = None
            if not active:
                cluster_number += 1
                cluster_start = start
                cluster_end = end
            else:
                cluster_end = max(cluster_end, end)
            active.append(item)
        finalize()
        clusters_by_asset[asset] = cluster_number

    if len(mapping) != len(events):
        raise DependenceMetadataError("overlap clustering did not assign every event exactly once")
    return mapping, {
        "total": sum(clusters_by_asset.values()),
        "by_asset": clusters_by_asset,
        "largest_cluster_size": largest,
        "size_distribution": dict(
            sorted(size_distribution.items(), key=lambda item: int(item[0]))
        ),
        "physical_event_count": len(events),
        "metadata_only": True,
    }

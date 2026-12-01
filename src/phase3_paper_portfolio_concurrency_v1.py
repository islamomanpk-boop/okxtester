"""Offline fail-closed portfolio concurrency validator. No sizing or orders."""
from decimal import Decimal, InvalidOperation


class PortfolioConcurrencyError(ValueError):
    pass


def _decimal(value, field):
    if isinstance(value, bool):
        raise PortfolioConcurrencyError(f"{field} must be a finite decimal")
    try:
        result = Decimal(str(value))
    except (InvalidOperation, TypeError, ValueError) as exc:
        raise PortfolioConcurrencyError(f"{field} must be a finite decimal") from exc
    if not result.is_finite():
        raise PortfolioConcurrencyError(f"{field} must be finite")
    return result


def validate_portfolio_concurrency(policy, positions):
    """Validate supplied position exposure inputs; never approves or activates."""
    required_policy = ("policy_id", "policy_version", "max_concurrent_positions",
        "max_positions_per_asset", "max_positions_per_overlap_cluster",
        "max_overlap_cluster_exposure_fraction", "max_total_open_risk_fraction",
        "max_gross_leverage", "portfolio_conflict_policy")
    if not isinstance(policy, dict):
        raise PortfolioConcurrencyError("policy must be an object")
    missing = [k for k in required_policy if policy.get(k) is None]
    if missing:
        return {"valid": False, "status": "BLOCKED_POLICY_INCOMPLETE",
                "errors": [f"missing policy field: {k}" for k in missing]}
    for field in ("policy_id", "policy_version"):
        if not isinstance(policy[field], str) or not policy[field].strip():
            raise PortfolioConcurrencyError(f"{field} must be non-empty")
    conflict = policy["portfolio_conflict_policy"]
    if not isinstance(conflict, str) or conflict not in {"ONE_POSITION_PER_ASSET", "NET_BY_ASSET",
                         "INDEPENDENT_HEDGED_POSITIONS"}:
        raise PortfolioConcurrencyError("unknown portfolio conflict policy")
    integer_caps = ("max_concurrent_positions", "max_positions_per_asset",
                    "max_positions_per_overlap_cluster")
    for field in integer_caps:
        value = policy[field]
        if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
            raise PortfolioConcurrencyError(f"{field} must be a positive integer")
    risk_cap = _decimal(policy["max_total_open_risk_fraction"], "max_total_open_risk_fraction")
    gross_cap = _decimal(policy["max_gross_leverage"], "max_gross_leverage")
    cluster_cap = _decimal(policy["max_overlap_cluster_exposure_fraction"],
                           "max_overlap_cluster_exposure_fraction")
    if min(risk_cap, gross_cap, cluster_cap) <= 0:
        raise PortfolioConcurrencyError("all exposure caps must be positive")
    if risk_cap > 1 or cluster_cap > 1:
        raise PortfolioConcurrencyError("risk and overlap-cluster fractions must not exceed 1")
    if not isinstance(positions, (list, tuple)):
        raise PortfolioConcurrencyError("positions must be a list or tuple")

    required = ("position_id", "policy_version", "asset", "overlap_cluster",
                "direction", "risk_fraction", "gross_exposure_fraction")
    ids, assets, clusters, directions = set(), {}, {}, {}
    total_risk, total_gross, errors = Decimal("0"), Decimal("0"), []
    for i, pos in enumerate(positions):
        prefix = f"positions[{i}]"
        if not isinstance(pos, dict):
            errors.append(f"{prefix} must be an object")
            continue
        absent = [k for k in required if pos.get(k) is None]
        if absent:
            errors.extend(f"{prefix} missing {k}" for k in absent)
            continue
        pid, asset, cluster, direction = (pos["position_id"], pos["asset"],
                                           pos["overlap_cluster"], pos["direction"])
        if not isinstance(pid, str) or not pid.strip():
            errors.append(f"{prefix} position_id must be non-empty")
        elif pid in ids:
            errors.append(f"duplicate position_id: {pid}")
        else:
            ids.add(pid)
        if pos["policy_version"] != policy["policy_version"]:
            errors.append(f"{prefix} policy version mismatch")
        if not isinstance(asset, str) or not asset.strip():
            errors.append(f"{prefix} asset must be non-empty")
        if not isinstance(cluster, str) or not cluster.strip():
            errors.append(f"{prefix} overlap cluster mapping is required")
        if not isinstance(direction, str) or direction not in {"LONG", "SHORT"}:
            errors.append(f"{prefix} direction must be LONG or SHORT")
        if not isinstance(asset, str) or not asset.strip() or not isinstance(cluster, str) or not cluster.strip():
            continue
        try:
            risk = _decimal(pos["risk_fraction"], f"{prefix}.risk_fraction")
            gross = _decimal(pos["gross_exposure_fraction"], f"{prefix}.gross_exposure_fraction")
            if risk <= 0 or gross <= 0:
                errors.append(f"{prefix} risk and gross exposure must be positive")
            if risk > 1:
                errors.append(f"{prefix} risk_fraction must not exceed 1")
        except PortfolioConcurrencyError as exc:
            errors.append(str(exc))
            continue
        total_risk += risk
        total_gross += gross
        assets.setdefault(asset, []).append(pid)
        clusters.setdefault(cluster, []).append(gross)
        directions.setdefault(asset, set()).add(direction)

    if errors:
        return {"valid": False, "status": "BLOCKED_INVALID_OR_AMBIGUOUS_INPUT",
                "errors": errors}
    if len(ids) > policy["max_concurrent_positions"]:
        errors.append("maximum concurrent positions exceeded")
    for asset, members in assets.items():
        if len(members) > policy["max_positions_per_asset"]:
            errors.append(f"maximum positions per asset exceeded: {asset}")
        if conflict == "ONE_POSITION_PER_ASSET" and len(members) > 1:
            errors.append(f"one-position-per-asset conflict: {asset}")
        if conflict == "NET_BY_ASSET" and len(directions[asset]) > 1:
            errors.append(f"opposing directions require explicit netting semantics: {asset}")
    for cluster, exposures in clusters.items():
        if len(exposures) > policy["max_positions_per_overlap_cluster"]:
            errors.append(f"maximum positions per overlap cluster exceeded: {cluster}")
        if sum(exposures, Decimal("0")) > cluster_cap:
            errors.append(f"overlap-cluster exposure cap exceeded: {cluster}")
    if total_risk > risk_cap:
        errors.append("aggregate open-risk cap exceeded")
    if total_gross > gross_cap:
        errors.append("aggregate gross leverage cap exceeded")
    return {
        "valid": not errors,
        "status": "VALIDATION_ONLY_PASS" if not errors else "BLOCKED_POLICY_LIMIT_EXCEEDED",
        "errors": errors,
        "metrics": {"position_count": len(ids),
            "aggregate_risk_fraction": str(total_risk),
            "aggregate_gross_exposure_fraction": str(total_gross),
            "cluster_exposure_fractions": {k: str(sum(v, Decimal("0")))
                                           for k, v in sorted(clusters.items())}},
        "position_sizing_enabled": False, "order_emission_enabled": False,
    }

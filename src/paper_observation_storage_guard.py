"""Pure, non-destructive storage and process-health guards for observation capture."""


def assess_storage(free_bytes, total_bytes, min_free_bytes, hard_free_bytes):
    """Return deterministic storage status; never deletes or modifies files."""
    values = (free_bytes, total_bytes, min_free_bytes, hard_free_bytes)
    if any(not isinstance(v, int) or isinstance(v, bool) for v in values):
        return {"status": "INVALID", "safe_stop": True, "reason": "integer inputs required"}
    if total_bytes <= 0 or free_bytes < 0 or free_bytes > total_bytes:
        return {"status": "INVALID", "safe_stop": True, "reason": "invalid disk capacity"}
    if min_free_bytes < 0 or hard_free_bytes < 0 or hard_free_bytes > min_free_bytes:
        return {"status": "INVALID", "safe_stop": True, "reason": "invalid thresholds"}
    if free_bytes <= hard_free_bytes:
        status, stop = "HARD_LIMIT", True
    elif free_bytes <= min_free_bytes:
        status, stop = "LOW_SPACE", False
    else:
        status, stop = "OK", False
    return {
        "status": status,
        "safe_stop": stop,
        "free_bytes": free_bytes,
        "total_bytes": total_bytes,
        "free_ratio": free_bytes / total_bytes,
        "reason": "hard free-space limit reached" if stop else (
            "below preferred free-space reserve" if status == "LOW_SPACE" else "within configured reserve"
        ),
    }


def assess_process_health(process_alive, last_event_age_seconds, max_event_age_seconds):
    """Fail closed on missing process/feed health; does not signal or restart processes."""
    if not isinstance(process_alive, bool):
        return {"status": "INVALID", "safe_stop": True, "reason": "process_alive must be boolean"}
    if (not isinstance(last_event_age_seconds, (int, float))
            or isinstance(last_event_age_seconds, bool)
            or not isinstance(max_event_age_seconds, (int, float))
            or isinstance(max_event_age_seconds, bool)
            or last_event_age_seconds < 0 or max_event_age_seconds < 0):
        return {"status": "INVALID", "safe_stop": True, "reason": "event ages must be nonnegative numbers"}
    if not process_alive:
        return {"status": "PROCESS_DOWN", "safe_stop": True, "reason": "collector process is not alive"}
    if last_event_age_seconds > max_event_age_seconds:
        return {"status": "STALE_FEED", "safe_stop": True, "reason": "latest event exceeds age limit"}
    return {"status": "OK", "safe_stop": False, "reason": "process and feed age within limits"}


def build_alert_payload(storage, process):
    """Create a local structured alert description; sending is intentionally out of scope."""
    return {
        "alert_version": "PAPER_OBSERVATION_GUARD_ALERT_V1",
        "safe_stop": bool(storage.get("safe_stop") or process.get("safe_stop")),
        "storage_status": storage.get("status", "UNKNOWN"),
        "process_status": process.get("status", "UNKNOWN"),
    }

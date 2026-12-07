"""Independent raw JSONL to normalized-record reconciliation; read-only."""
import hashlib
import json


RAW_PAYLOAD_REQUIRED_TYPES = {
    "websocket_control",
    "websocket_unclassified",
    "rest_instrument_baseline",
    "market_data",
}


def reconcile_records(records):
    """Validate raw bytes/hash and verify normalized fields against a raw data row.

    Connection lifecycle and integrity-event records intentionally reference
    transport/source events without embedding raw_payload. They are excluded
    from raw-payload validation. This checks linkage and raw integrity, not
    every normalized market-data field.
    """
    checked = 0
    issues = []
    for line_number, record in enumerate(records, 1):
        checked += 1
        record_type = record.get("record_type")
        raw = record.get("raw_payload")

        if record_type not in RAW_PAYLOAD_REQUIRED_TYPES and raw is None:
            continue
        if not isinstance(raw, str):
            issues.append({"line": line_number, "issue": "raw_payload_missing_or_not_text"})
            continue
        if record.get("raw_sha256") != hashlib.sha256(raw.encode("utf-8")).hexdigest():
            issues.append({"line": line_number, "issue": "raw_sha256_mismatch"})
            continue
        try:
            payload = json.loads(raw)
        except json.JSONDecodeError:
            issues.append({"line": line_number, "issue": "raw_payload_invalid_json"})
            continue
        if not isinstance(payload, dict):
            issues.append({"line": line_number, "issue": "raw_payload_not_object"})
            continue
        if record_type != "market_data":
            continue

        arg = payload.get("arg") or {}
        channel, data = arg.get("channel"), payload.get("data")
        if not isinstance(data, list) or not data:
            issues.append({"line": line_number, "issue": "market_data_rows_missing"})
            continue
        if any(not isinstance(row, dict) for row in data):
            issues.append({"line": line_number, "issue": "market_data_row_not_object"})
            continue

        # Per-instrument OKX subscriptions carry instId in arg; books rows
        # commonly omit it. Prefer row-level instId, then use the envelope.
        envelope_inst_id = arg.get("instId")
        matches = [
            row for row in data
            if (row.get("instId") or envelope_inst_id) == record.get("inst_id")
            and row.get("ts") == record.get("exchange_ts")
        ]
        if not matches:
            issues.append({"line": line_number, "issue": "normalized_row_not_found_in_raw"})
            continue
        if record.get("channel") != channel:
            issues.append({"line": line_number, "issue": "channel_mismatch"})
        if record.get("action") != payload.get("action"):
            issues.append({"line": line_number, "issue": "action_mismatch"})
    return {"records_checked": checked, "issue_count": len(issues), "issues": issues}


def reconcile_jsonl(path):
    """Read a JSONL segment without modifying it."""
    records = []
    with open(path, "r", encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, 1):
            try:
                value = json.loads(line)
            except json.JSONDecodeError:
                records.append({"record_type": "invalid_line", "line": line_number})
                continue
            if isinstance(value, dict):
                records.append(value)
            else:
                records.append({"record_type": "invalid_record", "line": line_number})
    return reconcile_records(records)

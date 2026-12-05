"""Independent raw JSONL to normalized-record reconciliation; read-only."""
import hashlib
import json


def reconcile_records(records):
    """Validate each stored raw payload/hash and compare normalized envelope fields."""
    checked = 0
    issues = []
    for line_number, record in enumerate(records, 1):
        checked += 1
        raw = record.get("raw_payload")
        if not isinstance(raw, str):
            issues.append({"line": line_number, "issue": "raw_payload_missing_or_not_text"})
            continue
        actual_hash = hashlib.sha256(raw.encode("utf-8")).hexdigest()
        if record.get("raw_sha256") != actual_hash:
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
        if record.get("record_type") != "market_data":
            continue
        arg = payload.get("arg") or {}
        channel = arg.get("channel")
        data = payload.get("data")
        if not isinstance(data, list) or len(data) != 1:
            issues.append({"line": line_number, "issue": "market_data_row_count_not_one"})
            continue
        row = data[0]
        if not isinstance(row, dict):
            issues.append({"line": line_number, "issue": "market_data_row_not_object"})
            continue
        comparisons = {
            "channel": channel,
            "inst_id": row.get("instId"),
            "exchange_ts": row.get("ts"),
            "action": payload.get("action"),
        }
        for field, raw_value in comparisons.items():
            if record.get(field) != raw_value:
                issues.append({"line": line_number, "issue": field + "_mismatch"})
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

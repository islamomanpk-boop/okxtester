"""Independent raw JSONL to normalized-record reconciliation; read-only."""
import hashlib
import json
from pathlib import Path


RAW_PAYLOAD_REQUIRED_TYPES = {
    "websocket_control",
    "websocket_unclassified",
    "rest_instrument_baseline",
    "market_data",
}
KNOWN_RECORD_TYPES = RAW_PAYLOAD_REQUIRED_TYPES | {
    "connection_lifecycle", "integrity_event"
}

# Required structural contract, not an exhaustive allow-list. New exchange
# fields are retained and accepted; only stable required fields are checked.
CHANNEL_ROW_SCHEMA = {
    "books": {
        "asks": list, "bids": list, "ts": str,
        "seqId": int, "prevSeqId": int,
    },
    "trades": {
        "px": str, "sz": str, "side": str, "tradeId": str, "ts": str,
    },
    "mark-price": {"markPx": str, "ts": str},
    "funding-rate": {"fundingRate": str, "ts": str},
    "instruments": {"instId": str, "instType": str},
}


def _issue(issues, line, code):
    issues.append({"line": line, "issue": code})


def _is_expected_type(value, expected):
    # bool is a subclass of int in Python; do not accept it as a sequence ID.
    if expected is int:
        return isinstance(value, int) and not isinstance(value, bool)
    return isinstance(value, expected)


def _validate_channel_row(channel, row, line, issues):
    schema = CHANNEL_ROW_SCHEMA.get(channel)
    if schema is None:
        _issue(issues, line, "unsupported_market_data_channel")
        return
    for field, expected_type in schema.items():
        if field not in row:
            _issue(issues, line, "market_data_field_missing:" + field)
        elif not _is_expected_type(row[field], expected_type):
            _issue(issues, line, "market_data_field_type_invalid:" + field)

    # OKX books levels are arrays; preserve their native string values.
    if channel == "books":
        for side in ("asks", "bids"):
            levels = row.get(side)
            if isinstance(levels, list) and any(not isinstance(level, list) for level in levels):
                _issue(issues, line, "book_level_not_array:" + side)


def _book_sequence_status(previous, row, action):
    if action == "snapshot":
        return "SNAPSHOT_RESET", row.get("seqId")
    if action != "update":
        return "UNCLASSIFIED_ACTION", previous
    prev_seq_id, seq_id = row.get("prevSeqId"), row.get("seqId")
    if previous is None or prev_seq_id is None or seq_id is None:
        return "SEQUENCE_UNAVAILABLE", seq_id
    if (not isinstance(previous, int) or isinstance(previous, bool)
            or not isinstance(prev_seq_id, int) or isinstance(prev_seq_id, bool)
            or not isinstance(seq_id, int) or isinstance(seq_id, bool)):
        return "SEQUENCE_INVALID", previous
    if seq_id < prev_seq_id:
        return "SEQUENCE_RESET", seq_id
    if prev_seq_id != previous:
        return "SEQUENCE_GAP", seq_id
    return "SEQUENCE_OK", seq_id


def reconcile_records(records):
    """Validate raw integrity, REST baselines, and channel-specific row contracts.

    This verifies the stored normalized metadata against raw rows. It does not
    claim that every exchange field is separately materialized as a normalized
    column: the full original exchange row remains in raw_payload.
    """
    checked = 0
    issues = []
    book_state = {}

    for line_number, record in enumerate(records, 1):
        checked += 1
        record_type = record.get("record_type")

        if record_type == "__invalid_jsonl_line__":
            _issue(issues, record.get("line", line_number), "jsonl_invalid_json")
            continue
        if record_type == "__invalid_jsonl_record__":
            _issue(issues, record.get("line", line_number), "jsonl_record_not_object")
            continue
        if record_type not in KNOWN_RECORD_TYPES:
            _issue(issues, line_number, "record_type_missing_or_unknown")
            continue

        raw = record.get("raw_payload")
        if record_type not in RAW_PAYLOAD_REQUIRED_TYPES and raw is None:
            continue
        if not isinstance(raw, str):
            _issue(issues, line_number, "raw_payload_missing_or_not_text")
            continue
        if record.get("raw_sha256") != hashlib.sha256(raw.encode("utf-8")).hexdigest():
            _issue(issues, line_number, "raw_sha256_mismatch")
            continue
        try:
            payload = json.loads(raw)
        except (TypeError, json.JSONDecodeError):
            _issue(issues, line_number, "raw_payload_invalid_json")
            continue
        if not isinstance(payload, dict):
            _issue(issues, line_number, "raw_payload_not_object")
            continue

        if record_type == "rest_instrument_baseline":
            if str(payload.get("code")) != "0":
                _issue(issues, line_number, "baseline_api_code_invalid")
            data = payload.get("data")
            if not isinstance(data, list) or len(data) != 1 or not isinstance(data[0], dict):
                _issue(issues, line_number, "baseline_data_shape_invalid")
                continue
            raw_instrument = data[0]
            normalized_instrument = record.get("instrument")
            expected_id = record.get("inst_id")
            if raw_instrument.get("instId") != expected_id:
                _issue(issues, line_number, "baseline_raw_inst_id_mismatch")
            if not isinstance(normalized_instrument, dict):
                _issue(issues, line_number, "baseline_instrument_missing_or_not_object")
            elif normalized_instrument != raw_instrument:
                _issue(issues, line_number, "baseline_instrument_raw_mismatch")
            continue

        if record_type == "websocket_control":
            if "event" not in payload:
                _issue(issues, line_number, "websocket_control_event_missing")
            if record.get("connection_id") != payload.get("connId"):
                _issue(issues, line_number, "websocket_control_connection_id_mismatch")
            continue

        if record_type == "websocket_unclassified":
            if isinstance(payload.get("data"), list):
                _issue(issues, line_number, "unclassified_payload_has_data_rows")
            continue

        if record_type != "market_data":
            continue

        arg = payload.get("arg") or {}
        if not isinstance(arg, dict):
            _issue(issues, line_number, "market_data_arg_not_object")
            continue
        channel, data = arg.get("channel"), payload.get("data")
        if not isinstance(data, list) or not data:
            _issue(issues, line_number, "market_data_rows_missing")
            continue
        if any(not isinstance(row, dict) for row in data):
            _issue(issues, line_number, "market_data_row_not_object")
            continue

        envelope_inst_id = arg.get("instId")
        for row in data:
            _validate_channel_row(channel, row, line_number, issues)

        matches = [
            row for row in data
            if (row.get("instId") or envelope_inst_id) == record.get("inst_id")
            and row.get("ts") == record.get("exchange_ts")
        ]
        if not matches:
            _issue(issues, line_number, "normalized_row_not_found_in_raw")
            continue
        if record.get("channel") != channel:
            _issue(issues, line_number, "channel_mismatch")
        if record.get("action") != payload.get("action"):
            _issue(issues, line_number, "action_mismatch")

        if channel == "books":
            row = matches[0]
            status, next_sequence = _book_sequence_status(
                book_state.get(record.get("inst_id")), row, payload.get("action")
            )
            book_state[record.get("inst_id")] = next_sequence
            if record.get("book_sequence_status") != status:
                _issue(issues, line_number, "book_sequence_status_mismatch")

    return {"records_checked": checked, "issue_count": len(issues), "issues": issues}


def reconcile_jsonl(path):
    """Read a JSONL segment without modifying it."""
    records = []
    with Path(path).open("r", encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, 1):
            try:
                value = json.loads(line)
            except json.JSONDecodeError:
                records.append({"record_type": "__invalid_jsonl_line__", "line": line_number})
                continue
            if isinstance(value, dict):
                records.append(value)
            else:
                records.append({"record_type": "__invalid_jsonl_record__", "line": line_number})
    return reconcile_records(records)

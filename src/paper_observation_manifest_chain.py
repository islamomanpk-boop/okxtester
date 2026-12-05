"""Deterministic daily manifest-chain helpers for paper observation."""
import hashlib
import json
from pathlib import Path


def canonical_json(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def sha256_file(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def build_chain_record(manifest, previous_digest=None):
    """Build a reproducible chain envelope; first record uses a null predecessor."""
    if previous_digest is not None and (
        not isinstance(previous_digest, str)
        or len(previous_digest) != 64
        or any(ch not in "0123456789abcdef" for ch in previous_digest)
    ):
        raise ValueError("previous_digest must be a lowercase SHA-256 hex digest")
    day = str(manifest.get("ended_at_utc", ""))[:10]
    if len(day) != 10 or day[4] != "-" or day[7] != "-":
        raise ValueError("manifest ended_at_utc must begin with YYYY-MM-DD")
    body = {
        "chain_version": "PAPER_OBSERVATION_DAILY_CHAIN_V1",
        "day_utc": day,
        "previous_manifest_sha256": previous_digest,
        "manifest": manifest,
    }
    body["manifest_sha256"] = hashlib.sha256(canonical_json(body).encode("utf-8")).hexdigest()
    return body


def verify_chain_record(record, expected_previous_digest=None):
    """Verify both the record digest and its link to the expected predecessor."""
    if record.get("previous_manifest_sha256") != expected_previous_digest:
        return False
    supplied = record.get("manifest_sha256")
    body = {key: value for key, value in record.items() if key != "manifest_sha256"}
    expected = hashlib.sha256(canonical_json(body).encode("utf-8")).hexdigest()
    return isinstance(supplied, str) and supplied == expected


def verify_raw_segment_recovery(path, expected_sha256, expected_bytes):
    """Read-only restart check: finalized raw segment must match its recorded identity."""
    path = Path(path)
    if not path.is_file():
        return False
    if path.stat().st_size != expected_bytes:
        return False
    return sha256_file(path) == expected_sha256

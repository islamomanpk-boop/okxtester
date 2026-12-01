#!/usr/bin/env python3
"""Replay verified prospective candle ledgers through the Phase 3 candidate engine.

This is an offline deterministic processor. It does not connect to an exchange,
create orders, model fills, or calculate PnL.
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.paper_evidence_ledger_v1 import PaperEvidenceLedger, verify_ledger
from src.phase3_prospective_candidate_engine_v1 import (
    Phase3ProspectiveCandidatePortfolio,
)
from src.phase3_range_context_v1 import build_threshold_seed, verify_threshold_seed


def atomic_write_json(path: Path, value: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    encoded = json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n"
    with temporary.open("w", encoding="utf-8") as handle:
        handle.write(encoded)
        handle.flush()
        os.fsync(handle.fileno())
    os.replace(temporary, path)
    directory_fd = os.open(path.parent, os.O_RDONLY)
    try:
        os.fsync(directory_fd)
    finally:
        os.close(directory_fd)


def load_verified_records(path: Path):
    with path.open("r", encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, 1):
            if not line.strip():
                raise ValueError(f"{path}:{line_number}: blank ledger line")
            yield json.loads(line)


CHECKPOINT_SCHEMA = "PAPER_CANDIDATE_REPLAY_CHECKPOINT_V1"
ZERO_HASH = "0" * 64


def ledger_prefix_head(path: Path, rows: int) -> str:
    if rows == 0:
        return ZERO_HASH
    seen = 0
    with path.open("r", encoding="utf-8") as handle:
        for line in handle:
            seen += 1
            if seen == rows:
                return json.loads(line)["event_hash"]
    raise ValueError("candidate ledger is shorter than its saved checkpoint prefix")


def save_checkpoint(
    path: Path,
    portfolio: Phase3ProspectiveCandidatePortfolio,
    candidate_ledger: PaperEvidenceLedger,
) -> None:
    atomic_write_json(path, {
        "schema_version": CHECKPOINT_SCHEMA,
        "candidate_ledger_rows": candidate_ledger.sequence - 1,
        "candidate_ledger_head_hash": candidate_ledger.previous_hash,
        "portfolio": portfolio.checkpoint(),
    })


def append_candidate_events(ledger: PaperEvidenceLedger, events: list[dict]) -> None:
    for event in events:
        ledger.append_idempotent(
            event["event_type"],
            event["payload"],
            event_id=event["event_id"],
            event_time_utc=event["event_time_utc"],
            received_at_utc=event["received_at_utc"],
            instrument=event["instrument"],
        )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--threshold-seed", type=Path, required=True)
    parser.add_argument("--features-dir", type=Path, default=Path("reports/sideways_detector_original_v1"))
    parser.add_argument("--candle-ledger", type=Path, action="append", required=True)
    parser.add_argument(
        "--candidate-ledger",
        type=Path,
        default=Path.home() / "okx_paper_evidence_v1" / "candidate_events.jsonl",
    )
    parser.add_argument(
        "--checkpoint",
        type=Path,
        default=Path.home() / "okx_paper_evidence_v1" / "phase3_candidate_engine_checkpoint.json",
    )
    parser.add_argument("--checkpoint-every", type=int, default=1000)
    parser.add_argument(
        "--max-candles", type=int, default=50_000,
        help="hard replay ceiling; use 0 only when the bounded source batch has been reviewed",
    )
    parser.add_argument(
        "--finalize-source", action="store_true",
        help="censor unresolved first-minute candidates at the end of this source batch",
    )
    args = parser.parse_args()

    if args.checkpoint_every < 1 or args.max_candles < 0:
        raise ValueError("checkpoint-every must be positive and max-candles non-negative")
    seed = json.loads(args.threshold_seed.read_text(encoding="utf-8"))
    verify_threshold_seed(seed)
    rebuilt_seed = build_threshold_seed(args.features_dir)
    if rebuilt_seed["source_manifest_id"] != seed["source_manifest_id"]:
        raise ValueError("local feature files do not reproduce the supplied threshold seed manifest")

    candle_paths = sorted({Path(path).resolve() for path in args.candle_ledger})
    if not candle_paths:
        raise ValueError("at least one candle ledger is required")
    for path in candle_paths:
        if not path.is_file():
            raise FileNotFoundError(path)
        result = verify_ledger(path)
        if not result.get("valid"):
            raise ValueError(f"source candle ledger failed verification: {path}")

    source_paths_by_asset = {
        asset: [
            str((args.features_dir / f"{asset}_features_original_v1.csv").resolve()),
            str(args.threshold_seed.resolve()),
            *[str(path) for path in candle_paths],
        ]
        for asset in ("BTC", "ETH", "SOL", "DOGE", "AVAX")
    }
    candidate_ledger = PaperEvidenceLedger(args.candidate_ledger)
    if args.checkpoint.is_file():
        envelope = json.loads(args.checkpoint.read_text(encoding="utf-8"))
        if envelope.get("schema_version") != CHECKPOINT_SCHEMA:
            raise ValueError("unsupported candidate replay checkpoint schema")
        checkpoint_rows = int(envelope["candidate_ledger_rows"])
        current_rows = candidate_ledger.sequence - 1
        if current_rows < checkpoint_rows:
            raise ValueError("candidate ledger is shorter than the saved checkpoint")
        if ledger_prefix_head(args.candidate_ledger, checkpoint_rows) != envelope["candidate_ledger_head_hash"]:
            raise ValueError("candidate ledger prefix does not match the saved checkpoint")
        portfolio = Phase3ProspectiveCandidatePortfolio.restore(envelope["portfolio"], seed)
        print("Checkpoint: restored; candidate ledger prefix verified")
        if current_rows > checkpoint_rows:
            print(f"Candidate ledger has {current_rows - checkpoint_rows} durable rows beyond the checkpoint; replay will verify them idempotently")
    else:
        states = verify_threshold_seed(seed)
        portfolio = Phase3ProspectiveCandidatePortfolio(seed, source_paths_by_asset)
        print("Checkpoint: new portfolio")
        print(f"Threshold manifest: {seed['source_manifest_id']}")
        print(f"Assets seeded: {len(states)}")
    processed = 0
    skipped = 0
    event_counts: dict[str, int] = {}
    last_received_at_utc: str | None = None

    for path in candle_paths:
        for record in load_verified_records(path):
            if record.get("event_type") != "market_candle":
                continue
            instrument = record.get("instrument")
            asset = instrument.split("-", 1)[0] if isinstance(instrument, str) else None
            if asset not in source_paths_by_asset:
                raise ValueError("source candle ledger contains an out-of-scope instrument")
            minute_ts = int(record["payload"]["bar_open_ts_ms"])
            last_ts = portfolio.last_processed_minute_ms(asset)
            if last_ts is not None and minute_ts <= last_ts:
                skipped += 1
                continue

            emitted = portfolio.process_record(
                record, source_ledger_path=str(path)
            )
            append_candidate_events(candidate_ledger, emitted)
            for event in emitted:
                event_counts[event["event_type"]] = event_counts.get(event["event_type"], 0) + 1
            processed += 1
            last_received_at_utc = record["received_at_utc"]

            if processed % args.checkpoint_every == 0:
                save_checkpoint(args.checkpoint, portfolio, candidate_ledger)
                print(
                    f"Processed candles: {processed}; skipped: {skipped}; "
                    f"candidate events: {sum(event_counts.values())}; "
                    f"pending candidates: {portfolio.pending_candidate_count}"
                )
            if args.max_candles and processed >= args.max_candles:
                break
        if args.max_candles and processed >= args.max_candles:
            break

    if args.finalize_source and portfolio.pending_candidate_count:
        if last_received_at_utc is None:
            raise ValueError("cannot finalize pending candidates without a source receipt timestamp")
        final_events = portfolio.finalize_pending(
            observed_through_utc=last_received_at_utc
        )
        append_candidate_events(candidate_ledger, final_events)
        for event in final_events:
            event_counts[event["event_type"]] = event_counts.get(event["event_type"], 0) + 1

    save_checkpoint(args.checkpoint, portfolio, candidate_ledger)
    candidate_summary = verify_ledger(args.candidate_ledger)
    print("PHASE 3 PROSPECTIVE CANDIDATE REPLAY")
    print(f"Processed market candles: {processed}")
    print(f"Skipped already-checkpointed candles: {skipped}")
    print(f"Candidate events emitted: {sum(event_counts.values())}")
    print(f"Candidate event types: {json.dumps(event_counts, sort_keys=True)}")
    print(f"Pending first-minute candidates: {portfolio.pending_candidate_count}")
    print(f"Candidate ledger rows: {candidate_summary['rows']}")
    print(f"Candidate ledger valid: {candidate_summary['valid']}")
    print(f"Candidate ledger head hash: {candidate_summary['head_hash']}")
    print(f"Checkpoint: {args.checkpoint}")
    return 0 if candidate_summary["valid"] else 1


if __name__ == "__main__":
    raise SystemExit(main())

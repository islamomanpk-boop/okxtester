#!/usr/bin/env python3
"""Build the pinned five-asset causal expanding-prior threshold seed."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.phase3_range_context_v1 import build_threshold_seed, verify_threshold_seed


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--features-dir",
        type=Path,
        default=Path("reports/sideways_detector_original_v1"),
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path.home() / "okx_paper_evidence_v1" / "phase3_threshold_seed_v1.json",
    )
    parser.add_argument("--skip-git-blob-check", action="store_true")
    args = parser.parse_args()

    seed = build_threshold_seed(
        args.features_dir,
        verify_git_blobs=not args.skip_git_blob_check,
    )
    states = verify_threshold_seed(seed)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(seed, indent=2, sort_keys=True, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    print("PHASE 3 THRESHOLD SEED V1")
    print(f"Status: PASS")
    print(f"Manifest: {seed['source_manifest_id']}")
    for asset, state in states.items():
        print(
            f"{asset}: prior_contexts={state.prior_context_count} "
            f"last_snapshot={state._last_observed_snapshot_ms}"
        )
    print(f"Output: {args.output}")
    print(f"Bytes: {args.output.stat().st_size}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

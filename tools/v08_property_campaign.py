#!/usr/bin/env python3
"""Generate the deterministic v0.8 property campaign artifact.

Every case is compiled through the v0.8 compiler entry point twice, so the
artifact records the canonical semantic digest, the canonical byte hash, the
MXBC digest and the determinism verdict for each generated program.

Usage:
    python tools/v08_property_campaign.py
    python tools/v08_property_campaign.py --count 1000 --out artifacts/v08-property-campaign.jsonl
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from mx.v08_property_campaign import (  # noqa: E402
    CAMPAIGN_SEED, DEFAULT_ARTIFACT, DEFAULT_COUNT, GENERATOR_VERSION,
    run_campaign,
)


def _parse_args(argv=None):
    parser = argparse.ArgumentParser(description="Run the deterministic v0.8 property campaign.")
    parser.add_argument("--count", type=int, default=DEFAULT_COUNT,
                        help=f"number of generated cases (default: {DEFAULT_COUNT})")
    parser.add_argument("--seed", type=int, default=CAMPAIGN_SEED,
                        help=f"campaign seed (default: {CAMPAIGN_SEED})")
    parser.add_argument("--out", default=str(ROOT / DEFAULT_ARTIFACT),
                        help="artifact path (default: artifacts/v08-property-campaign.jsonl)")
    return parser.parse_args(argv)


def main(argv=None) -> int:
    args = _parse_args(argv)
    result = run_campaign(count=args.count, seed=args.seed, write_artifact=True,
                          artifact_path=args.out)
    stable = sum(1 for item in result.records
                 if all(item["determinism"].values()))
    print(json.dumps({
        "generator_version": GENERATOR_VERSION,
        "campaign_seed": args.seed,
        "cases": len(result.records),
        "failures": list(result.failures),
        "deterministic_cases": stable,
        "artifact": args.out,
    }, indent=2))
    return 1 if result.failures else 0


if __name__ == "__main__":
    raise SystemExit(main())

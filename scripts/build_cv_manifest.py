#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from curbsense.dataset import build_manifest, manifest_stats, validate_manifest, write_csv


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-root", type=Path, default=Path("data/raw/cnrpark"))
    parser.add_argument("--output", type=Path, default=Path("data/manifests/cnrpark.json"))
    parser.add_argument("--limit", type=int)
    args = parser.parse_args()
    manifest = build_manifest(args.data_root, args.output, limit=args.limit)
    records = __import__("curbsense.dataset", fromlist=["load_manifest"]).load_manifest(args.output)
    errors = validate_manifest(records, args.data_root)
    if errors:
        raise SystemExit("manifest validation failed: " + ",".join(errors))
    csv_path = args.output.with_suffix(".csv")
    write_csv(records, csv_path)
    stats = manifest_stats(records)
    stats_path = args.output.with_name(args.output.stem + "-stats.json")
    stats_path.write_text(json.dumps(stats, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"manifest": str(args.output), "csv": str(csv_path), "stats": stats, "skipped": len(manifest["validation_errors"])}, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

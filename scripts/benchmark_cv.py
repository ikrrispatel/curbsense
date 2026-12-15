#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from curbsense.dataset import grouped_split, load_manifest
from curbsense.inference import GaussianFeatureClassifier, predict_batch


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--manifest", type=Path, default=Path("data/manifests/cnrpark.json"))
    parser.add_argument("--data-root", type=Path, default=Path("data/raw/cnrpark"))
    parser.add_argument("--output", type=Path, default=Path("reports/cnrpark-benchmark.json"))
    parser.add_argument("--limit", type=int, default=250)
    args = parser.parse_args()
    records = load_manifest(args.manifest)
    train, test = grouped_split(records, 0, 2)
    model = GaussianFeatureClassifier().fit(train, args.data_root)
    sample = test[: args.limit]
    started = time.perf_counter()
    predictions = predict_batch(model, sample, args.data_root)
    wall_ms = (time.perf_counter() - started) * 1000
    latencies = sorted(prediction.latency_ms for _, prediction in predictions)
    def percentile(q: float) -> float:
        if not latencies:
            return 0.0
        return latencies[min(len(latencies) - 1, int((len(latencies) - 1) * q))]
    report = {"model": model.name, "samples": len(sample), "hardware": {"platform": __import__("platform").platform(), "machine": __import__("platform").machine(), "python": __import__("platform").python_version()}, "configuration": {"feature_image_size": [64, 64], "batch_size": 1, "sample_selection": "first held-out camera fold in manifest order"}, "preprocessing_and_inference_ms": {"p50": percentile(0.50), "p95": percentile(0.95), "p99": percentile(0.99), "wall_clock_total": wall_ms, "images_per_second": len(sample) / (wall_ms / 1000) if wall_ms else 0.0}}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

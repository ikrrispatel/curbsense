#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from curbsense.dataset import grouped_split, load_manifest, manifest_stats
from curbsense.evaluation import bootstrap_accuracy, evaluate_predictions
from curbsense.inference import GaussianFeatureClassifier, MajorityClassifier, predict_batch


def evaluate_fold(records, root: Path, fold: int, folds: int) -> dict:
    train, test = grouped_split(records, fold, folds)
    models = [MajorityClassifier().fit(train, root), GaussianFeatureClassifier().fit(train, root)]
    results = {"fold": fold, "folds": folds, "train": manifest_stats(train), "test": manifest_stats(test), "models": {}}
    for model in models:
        predictions = predict_batch(model, test, root)
        metrics = evaluate_predictions(predictions)
        metrics["accuracy_bootstrap_95"] = bootstrap_accuracy(predictions)
        results["models"][model.name] = metrics
    return results


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--manifest", type=Path, default=Path("data/manifests/cnrpark.json"))
    parser.add_argument("--data-root", type=Path, default=Path("data/raw/cnrpark"))
    parser.add_argument("--output", type=Path, default=Path("reports/cnrpark-evaluation.json"))
    parser.add_argument("--folds", type=int, default=2)
    args = parser.parse_args()
    records = load_manifest(args.manifest)
    folds = [evaluate_fold(records, args.data_root, fold, args.folds) for fold in range(args.folds)]
    report = {"schema_version": "1.0", "dataset": "CNRPark", "manifest": str(args.manifest), "data_root": str(args.data_root), "split_method": "grouped by camera_id and location_id; deterministic sha256 group order", "records": manifest_stats(records), "folds": folds, "limitations": ["CNRPark patch subset is image-space classification, not full-frame vehicle-to-slot detection.", "Two CNRPark cameras share one parking location; the held-out result is camera generalization, not city-wide geographic generalization.", "Cost values are explicit hypothetical decision weights, not measured financial savings."]}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"output": str(args.output), "records": report["records"], "folds": len(folds)}, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

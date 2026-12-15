"""Occupancy metrics, calibration, selective prediction, and risk tables."""

from __future__ import annotations

import math
import random
import statistics
from collections import Counter
from collections.abc import Iterable

from .dataset import DatasetRecord
from .inference import OccupancyPrediction


def _classified(prediction: OccupancyPrediction) -> bool:
    return prediction.predicted_label in {"occupied", "vacant"}


def _binary_stats(values: list[tuple[str, str]]) -> dict:
    tp = sum(actual == predicted == "occupied" for actual, predicted in values)
    tn = sum(actual == predicted == "vacant" for actual, predicted in values)
    fp = sum(actual == "vacant" and predicted == "occupied" for actual, predicted in values)
    fn = sum(actual == "occupied" and predicted == "vacant" for actual, predicted in values)
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    specificity = tn / (tn + fp) if tn + fp else 0.0
    return {"true_positive": tp, "true_negative": tn, "false_positive": fp, "false_negative": fn, "accuracy": (tp + tn) / len(values) if values else 0.0, "precision": precision, "recall": recall, "f1": 2 * precision * recall / (precision + recall) if precision + recall else 0.0, "balanced_accuracy": (recall + specificity) / 2}


def calibration(predictions: Iterable[tuple[DatasetRecord, OccupancyPrediction]], bins: int = 10) -> dict:
    values = list(predictions)
    rows = []
    total = len(values)
    brier = 0.0
    for record, prediction in values:
        actual = 1.0 if record.label == "occupied" else 0.0
        brier += (prediction.occupied_probability - actual) ** 2
    for index in range(bins):
        lower = index / bins
        upper = (index + 1) / bins
        bucket = [(record, prediction) for record, prediction in values if lower <= prediction.occupied_probability < upper or (index == bins - 1 and prediction.occupied_probability == 1.0)]
        if bucket:
            confidence = statistics.fmean(prediction.occupied_probability for _, prediction in bucket)
            observed = statistics.fmean(1.0 if record.label == "occupied" else 0.0 for record, _ in bucket)
            rows.append({"lower": lower, "upper": upper, "count": len(bucket), "mean_probability": confidence, "observed_rate": observed, "gap": abs(confidence - observed)})
    ece = sum(row["count"] / total * row["gap"] for row in rows) if total else 0.0
    return {"brier_score": brier / total if total else 0.0, "expected_calibration_error": ece, "bins": rows}


def evaluate_predictions(predictions: Iterable[tuple[DatasetRecord, OccupancyPrediction]], false_vacant_cost: float = 5.0, false_occupied_cost: float = 1.0, unknown_cost: float = 0.5) -> dict:
    values = list(predictions)
    classified = [(record.label, prediction.predicted_label) for record, prediction in values if _classified(prediction)]
    stats = _binary_stats(classified)
    occupied_count = sum(record.label == "occupied" for record, _ in values)
    vacant_count = sum(record.label == "vacant" for record, _ in values)
    false_vacant = sum(record.label == "occupied" and prediction.predicted_label == "vacant" for record, prediction in values)
    false_occupied = sum(record.label == "vacant" and prediction.predicted_label == "occupied" for record, prediction in values)
    unknown = sum(not _classified(prediction) for _, prediction in values)
    thresholds = []
    for threshold in [round(index / 20, 2) for index in range(1, 20)]:
        counts = Counter()
        for record, prediction in values:
            if prediction.occupied_probability >= threshold:
                predicted = "occupied"
            elif prediction.occupied_probability <= 1 - threshold:
                predicted = "vacant"
            else:
                predicted = "unknown"
            counts[(record.label, predicted)] += 1
        cost = counts[("occupied", "vacant")] * false_vacant_cost + counts[("vacant", "occupied")] * false_occupied_cost + (counts[("occupied", "unknown")] + counts[("vacant", "unknown")]) * unknown_cost
        thresholds.append({"threshold": threshold, "cost": cost, "unknown_rate": (counts[("occupied", "unknown")] + counts[("vacant", "unknown")]) / len(values) if values else 0.0, "false_vacant": counts[("occupied", "vacant")], "false_occupied": counts[("vacant", "occupied")]})
    best = min(thresholds, key=lambda row: (row["cost"], row["threshold"])) if thresholds else None
    latency = sorted(prediction.latency_ms for _, prediction in values)
    def percentile(value: float) -> float:
        if not latency:
            return 0.0
        position = (len(latency) - 1) * value
        lower, upper = math.floor(position), math.ceil(position)
        return latency[lower] + (latency[upper] - latency[lower]) * (position - lower)
    return {"samples": len(values), "class_distribution": {"occupied": occupied_count, "vacant": vacant_count}, "classified_samples": len(classified), "unknown_rate": unknown / len(values) if values else 0.0, "false_vacant_rate": false_vacant / occupied_count if occupied_count else 0.0, "false_occupied_rate": false_occupied / vacant_count if vacant_count else 0.0, "confusion": stats, "calibration": calibration(values), "latency_ms": {"p50": percentile(0.50), "p95": percentile(0.95), "p99": percentile(0.99)}, "cost_assumptions": {"false_vacant": false_vacant_cost, "false_occupied": false_occupied_cost, "unknown": unknown_cost}, "threshold_analysis": thresholds, "best_threshold_under_assumptions": best}


def bootstrap_accuracy(predictions: Iterable[tuple[DatasetRecord, OccupancyPrediction]], iterations: int = 500, seed: int = 7) -> dict:
    values = [(record, prediction) for record, prediction in predictions if _classified(prediction)]
    if not values:
        return {"estimate": 0.0, "lower_95": 0.0, "upper_95": 0.0, "iterations": 0}
    rng = random.Random(seed)
    estimates = []
    for _ in range(iterations):
        sample = [values[rng.randrange(len(values))] for _ in values]
        estimates.append(sum(record.label == prediction.predicted_label for record, prediction in sample) / len(sample))
    estimates.sort()
    return {"estimate": sum(record.label == prediction.predicted_label for record, prediction in values) / len(values), "lower_95": estimates[int(0.025 * (len(estimates) - 1))], "upper_95": estimates[int(0.975 * (len(estimates) - 1))], "iterations": iterations, "seed": seed}

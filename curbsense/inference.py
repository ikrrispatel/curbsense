"""CPU-friendly occupancy inference for labeled parking-space images."""

from __future__ import annotations

import math
import statistics
from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path

from .dataset import DatasetRecord

try:
    from PIL import Image
except ImportError:  # pragma: no cover
    Image = None


@dataclass(frozen=True)
class ImageFeatures:
    brightness: float
    contrast: float
    edge_density: float
    color_spread: float

    def vector(self) -> tuple[float, ...]:
        return self.brightness, self.contrast, self.edge_density, self.color_spread


@dataclass(frozen=True)
class OccupancyPrediction:
    image_path: str
    predicted_label: str
    occupied_probability: float
    confidence: float
    abstained: bool
    latency_ms: float
    model: str


def extract_features(path: Path, size: tuple[int, int] = (64, 64)) -> ImageFeatures:
    if Image is None:
        raise RuntimeError("Pillow is required for inference; install requirements.txt")
    try:
        with Image.open(path) as source:
            image = source.convert("RGB")
            image.thumbnail(size)
            pixels = list(image.get_flattened_data())
            if not pixels:
                raise ValueError("image has no pixels")
            gray = [(0.299 * r + 0.587 * g + 0.114 * b) / 255.0 for r, g, b in pixels]
            brightness = statistics.fmean(gray)
            contrast = statistics.pstdev(gray)
            edge_values: list[float] = []
            width, height = image.size
            for y in range(height - 1):
                for x in range(width - 1):
                    left = gray[y * width + x]
                    right = gray[y * width + x + 1]
                    down = gray[(y + 1) * width + x]
                    edge_values.append(min(1.0, abs(right - left) + abs(down - left)))
            edge_density = statistics.fmean(edge_values) if edge_values else 0.0
            color_spread = statistics.fmean(abs(r - g) + abs(g - b) + abs(b - r) for r, g, b in pixels) / (3 * 255.0)
            return ImageFeatures(brightness, contrast, edge_density, color_spread)
    except OSError as exc:
        raise ValueError(f"invalid image {path}: {exc}") from exc


class MajorityClassifier:
    name = "majority-v1"

    def fit(self, records: Iterable[DatasetRecord], _root: Path) -> MajorityClassifier:
        values = list(records)
        if not values:
            raise ValueError("cannot fit on empty records")
        occupied = sum(record.label == "occupied" for record in values)
        self.label = "occupied" if occupied >= len(values) / 2 else "vacant"
        self.prior = max(occupied, len(values) - occupied) / len(values)
        return self

    def predict(self, path: Path, image_path: str | None = None) -> OccupancyPrediction:
        import time
        started = time.perf_counter()
        probability = self.prior if self.label == "occupied" else 1.0 - self.prior
        return OccupancyPrediction(image_path or str(path), self.label, probability, max(probability, 1 - probability), False, (time.perf_counter() - started) * 1000, self.name)


class GaussianFeatureClassifier:
    """A transparent diagonal Gaussian classifier over image features.

    It is not a deep model and makes no claim to be one. Each class stores a
    mean and variance for four deterministic image features; the posterior is
    used for confidence and abstention.
    """

    name = "gaussian-features-v1"

    def fit(self, records: Iterable[DatasetRecord], root: Path) -> GaussianFeatureClassifier:
        values = list(records)
        if not values:
            raise ValueError("cannot fit on empty records")
        grouped: dict[str, list[tuple[float, ...]]] = {"occupied": [], "vacant": []}
        for record in values:
            grouped[record.label].append(extract_features(root / record.image_path).vector())
        if not all(grouped.values()):
            raise ValueError("training data must contain occupied and vacant examples")
        self.parameters: dict[str, tuple[tuple[float, ...], tuple[float, ...], float]] = {}
        total = len(values)
        for label, vectors in grouped.items():
            means = tuple(statistics.fmean(vector[index] for vector in vectors) for index in range(4))
            variances = tuple(max(1e-6, statistics.pvariance(vector[index] for vector in vectors)) for index in range(4))
            self.parameters[label] = means, variances, len(vectors) / total
        return self

    def _log_likelihood(self, vector: tuple[float, ...], label: str) -> float:
        means, variances, prior = self.parameters[label]
        return math.log(prior) - 0.5 * sum(math.log(2 * math.pi * variance) + (value - mean) ** 2 / variance for value, mean, variance in zip(vector, means, variances))

    def predict(self, path: Path, image_path: str | None = None, min_confidence: float = 0.60) -> OccupancyPrediction:
        import time
        started = time.perf_counter()
        vector = extract_features(path).vector()
        occupied_score = self._log_likelihood(vector, "occupied")
        vacant_score = self._log_likelihood(vector, "vacant")
        scale = max(occupied_score, vacant_score)
        occupied_probability = math.exp(occupied_score - scale) / (math.exp(occupied_score - scale) + math.exp(vacant_score - scale))
        label = "occupied" if occupied_probability >= 0.5 else "vacant"
        confidence = max(occupied_probability, 1.0 - occupied_probability)
        abstained = confidence < min_confidence
        return OccupancyPrediction(image_path or str(path), "unknown" if abstained else label, occupied_probability, confidence, abstained, (time.perf_counter() - started) * 1000, self.name)


def predict_batch(model, records: Iterable[DatasetRecord], root: Path, min_confidence: float = 0.60) -> list[tuple[DatasetRecord, OccupancyPrediction]]:
    results = []
    for record in records:
        if isinstance(model, GaussianFeatureClassifier):
            prediction = model.predict(root / record.image_path, record.image_path, min_confidence)
        else:
            prediction = model.predict(root / record.image_path, record.image_path)
        results.append((record, prediction))
    return results

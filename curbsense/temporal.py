"""Past-only temporal stabilization for timestamped occupancy observations."""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from datetime import datetime
from itertools import pairwise


@dataclass(frozen=True)
class TemporalObservation:
    timestamp: str
    space_id: str
    label: str
    confidence: float


def stabilize(observations: Iterable[TemporalObservation], window: int = 3) -> list[TemporalObservation]:
    if window < 1:
        raise ValueError("window must be positive")
    result: list[TemporalObservation] = []
    grouped: dict[str, list[TemporalObservation]] = {}
    for observation in observations:
        grouped.setdefault(observation.space_id, []).append(observation)
    for space_id, values in grouped.items():
        ordered = sorted(values, key=lambda item: datetime.fromisoformat(item.timestamp))
        for index, current in enumerate(ordered):
            history = ordered[max(0, index - window + 1): index + 1]
            labels = {label: sum(1 for item in history if item.label == label) for label in {item.label for item in history}}
            stabilized = max(labels, key=lambda label: (labels[label], label == current.label, label))
            result.append(TemporalObservation(current.timestamp, space_id, stabilized, current.confidence))
    return sorted(result, key=lambda item: (item.space_id, datetime.fromisoformat(item.timestamp)))


def transitions(observations: Iterable[TemporalObservation]) -> list[dict]:
    grouped: dict[str, list[TemporalObservation]] = {}
    for observation in observations:
        grouped.setdefault(observation.space_id, []).append(observation)
    changes = []
    for space_id, values in grouped.items():
        values.sort(key=lambda item: datetime.fromisoformat(item.timestamp))
        for previous, current in pairwise(values):
            if previous.label != current.label:
                changes.append({"space_id": space_id, "from": previous.label, "to": current.label, "at": current.timestamp})
    return changes


def occupancy_durations(observations: Iterable[TemporalObservation]) -> dict[str, float]:
    grouped: dict[str, list[TemporalObservation]] = {}
    for observation in observations:
        grouped.setdefault(observation.space_id, []).append(observation)
    durations: dict[str, float] = {}
    for space_id, values in grouped.items():
        values.sort(key=lambda item: datetime.fromisoformat(item.timestamp))
        occupied_times = [datetime.fromisoformat(item.timestamp) for item in values if item.label == "occupied"]
        durations[space_id] = (occupied_times[-1] - occupied_times[0]).total_seconds() if len(occupied_times) >= 2 else 0.0
    return durations

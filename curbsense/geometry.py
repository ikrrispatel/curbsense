"""Deterministic image-space geometry for parking occupancy reasoning.

Coordinates are pixel coordinates in the source image. Polygons are expected
to be simple, non-self-intersecting rings in clockwise or counter-clockwise
order. Boundary points count as inside so a vehicle touching a stall edge is
not silently discarded.
"""

from __future__ import annotations

from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from math import isfinite

Point = tuple[float, float]
BBox = tuple[float, float, float, float]


@dataclass(frozen=True)
class SpaceAssignment:
    space_id: str
    status: str
    confidence: float
    detection_id: str | None
    overlap_ratio: float


def polygon_area(polygon: Sequence[Point]) -> float:
    return abs(sum(polygon[i][0] * polygon[(i + 1) % len(polygon)][1] - polygon[(i + 1) % len(polygon)][0] * polygon[i][1] for i in range(len(polygon))) / 2.0)


def _orientation(a: Point, b: Point, c: Point) -> float:
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def _on_segment(a: Point, b: Point, p: Point, epsilon: float = 1e-9) -> bool:
    return abs(_orientation(a, b, p)) <= epsilon and min(a[0], b[0]) - epsilon <= p[0] <= max(a[0], b[0]) + epsilon and min(a[1], b[1]) - epsilon <= p[1] <= max(a[1], b[1]) + epsilon


def _segments_intersect(a: Point, b: Point, c: Point, d: Point) -> bool:
    ab_c, ab_d, cd_a, cd_b = _orientation(a, b, c), _orientation(a, b, d), _orientation(c, d, a), _orientation(c, d, b)
    if abs(ab_c) <= 1e-9 and _on_segment(a, b, c):
        return True
    if abs(ab_d) <= 1e-9 and _on_segment(a, b, d):
        return True
    if abs(cd_a) <= 1e-9 and _on_segment(c, d, a):
        return True
    if abs(cd_b) <= 1e-9 and _on_segment(c, d, b):
        return True
    return ((ab_c > 0) != (ab_d > 0)) and ((cd_a > 0) != (cd_b > 0))


def validate_polygon(polygon: Sequence[Point]) -> list[str]:
    errors: list[str] = []
    if len(polygon) < 3:
        return ["too_few_points"]
    if any(len(point) != 2 or not all(isfinite(float(value)) for value in point) for point in polygon):
        errors.append("non_finite_point")
    if polygon_area(polygon) <= 1e-9:
        errors.append("zero_area")
    for index, first in enumerate(polygon):
        second = polygon[(index + 1) % len(polygon)]
        for other_index in range(index + 1, len(polygon)):
            if other_index in {index - 1, index + 1, index, len(polygon) - 1 if index == 0 else -1}:
                continue
            other_first = polygon[other_index]
            other_second = polygon[(other_index + 1) % len(polygon)]
            if _segments_intersect(first, second, other_first, other_second):
                errors.append("self_intersection")
                return sorted(set(errors))
    return sorted(set(errors))


def point_in_polygon(point: Point, polygon: Sequence[Point]) -> bool:
    if validate_polygon(polygon):
        raise ValueError("invalid polygon")
    inside = False
    for index, first in enumerate(polygon):
        second = polygon[(index + 1) % len(polygon)]
        if _on_segment(first, second, point):
            return True
        if (first[1] > point[1]) != (second[1] > point[1]):
            x_at_y = (second[0] - first[0]) * (point[1] - first[1]) / (second[1] - first[1]) + first[0]
            if point[0] < x_at_y:
                inside = not inside
    return inside


def normalize_bbox(box: Sequence[float]) -> BBox:
    if len(box) != 4 or not all(isfinite(float(value)) for value in box):
        raise ValueError("bounding box must contain four finite values")
    x1, y1, x2, y2 = map(float, box)
    if x2 < x1:
        x1, x2 = x2, x1
    if y2 < y1:
        y1, y2 = y2, y1
    if x2 == x1 or y2 == y1:
        raise ValueError("bounding box has zero area")
    return x1, y1, x2, y2


def intersection_area(first: BBox, second: BBox) -> float:
    ax1, ay1, ax2, ay2 = normalize_bbox(first)
    bx1, by1, bx2, by2 = normalize_bbox(second)
    return max(0.0, min(ax2, bx2) - max(ax1, bx1)) * max(0.0, min(ay2, by2) - max(ay1, by1))


def bbox_iou(first: BBox, second: BBox) -> float:
    first_area = (normalize_bbox(first)[2] - normalize_bbox(first)[0]) * (normalize_bbox(first)[3] - normalize_bbox(first)[1])
    second_area = (normalize_bbox(second)[2] - normalize_bbox(second)[0]) * (normalize_bbox(second)[3] - normalize_bbox(second)[1])
    overlap = intersection_area(first, second)
    return overlap / (first_area + second_area - overlap) if first_area + second_area - overlap else 0.0


def polygon_bbox(polygon: Sequence[Point]) -> BBox:
    if validate_polygon(polygon):
        raise ValueError("invalid polygon")
    xs, ys = zip(*polygon)
    return min(xs), min(ys), max(xs), max(ys)


def assign_detections_to_spaces(spaces: Iterable[dict], detections: Iterable[dict], min_overlap: float = 0.15) -> list[SpaceAssignment]:
    """Greedily assign each detection to at most one space.

    The overlap score is intersection area divided by the parking-space
    bounding-box area. This conservative approximation is deterministic and
    explicitly image-space; full polygon clipping is intentionally not claimed.
    Candidates are ordered by overlap then confidence so conflicting vehicle
    detections cannot occupy the same space twice.
    """
    normalized_spaces = []
    for space in spaces:
        polygon = tuple(tuple(map(float, point)) for point in space["polygon"])
        errors = validate_polygon(polygon)
        if errors:
            raise ValueError(f"invalid polygon for {space.get('space_id')}: {','.join(errors)}")
        normalized_spaces.append((str(space["space_id"]), polygon_bbox(polygon)))
    candidates: list[tuple[float, float, str, str]] = []
    for detection in detections:
        box = normalize_bbox(detection["bbox"])
        confidence = float(detection.get("confidence", 1.0))
        for space_id, space_box in normalized_spaces:
            space_area = (space_box[2] - space_box[0]) * (space_box[3] - space_box[1])
            score = intersection_area(box, space_box) / space_area
            if score >= min_overlap:
                candidates.append((score, confidence, space_id, str(detection.get("detection_id", "detection"))))
    candidates.sort(key=lambda item: (-item[0], -item[1], item[2], item[3]))
    assigned_spaces: set[str] = set()
    assigned_detections: set[str] = set()
    selected: dict[str, SpaceAssignment] = {}
    for overlap, confidence, space_id, detection_id in candidates:
        if space_id in assigned_spaces or detection_id in assigned_detections:
            continue
        assigned_spaces.add(space_id)
        assigned_detections.add(detection_id)
        selected[space_id] = SpaceAssignment(space_id, "occupied", min(1.0, max(0.0, confidence * overlap)), detection_id, overlap)
    return [selected.get(space_id, SpaceAssignment(space_id, "vacant", 1.0 - min_overlap, None, 0.0)) for space_id, _ in normalized_spaces]

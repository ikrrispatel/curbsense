"""Image-space geospatial exports; no GPS is inferred from parking imagery."""

from __future__ import annotations

import json
import math
from collections.abc import Iterable
from pathlib import Path


def to_geojson(spaces: Iterable[dict], output_path: Path | None = None) -> dict:
    features = []
    for space in spaces:
        polygon = [[float(x), float(y)] for x, y in space["polygon"]]
        if polygon[0] != polygon[-1]:
            polygon.append(polygon[0])
        properties = {key: value for key, value in space.items() if key != "polygon"}
        properties["coordinate_space"] = "image_pixels"
        features.append({"type": "Feature", "geometry": {"type": "Polygon", "coordinates": [polygon]}, "properties": properties})
    document = {"type": "FeatureCollection", "name": "curbsense-image-space", "crs": None, "features": features}
    if output_path:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(json.dumps(document, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return document


def within_radius(spaces: Iterable[dict], point: tuple[float, float], radius: float) -> list[dict]:
    if radius < 0:
        raise ValueError("radius must be non-negative")
    result = []
    for space in spaces:
        polygon = space["polygon"]
        center = (sum(point[0] for point in polygon) / len(polygon), sum(point[1] for point in polygon) / len(polygon))
        if math.dist(center, point) <= radius:
            result.append(space)
    return result

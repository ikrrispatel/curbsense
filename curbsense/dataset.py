"""Dataset manifests, validation, provenance, and leakage-safe grouped splits."""

from __future__ import annotations

import csv
import hashlib
import json
import re
from collections import Counter
from collections.abc import Iterable
from dataclasses import asdict, dataclass
from datetime import datetime
from pathlib import Path

try:
    from PIL import Image
except ImportError:  # pragma: no cover - exercised by install guidance
    Image = None

CNRPARK_RE = re.compile(r"^(?P<camera>[A-Za-z0-9]+)/(?P<label>free|busy)/(?P<stamp>\d{8}_\d{4})_(?P<slot>[^/]+)\.(?:jpg|jpeg|png)$", re.IGNORECASE)
CNR_EXT_RE = re.compile(r"^(?:PATCHES/)?(?P<weather>[A-Z]+)/(?P<date>\d{4}-\d{2}-\d{2})/camera(?P<camera>\d+)/(?P<weather_id>[A-Z])_(?P=date)_(?P<time>\d{2}\.\d{2})_C\d+_(?P<slot>[^/]+)\.(?:jpg|jpeg|png)$", re.IGNORECASE)


@dataclass(frozen=True)
class DatasetRecord:
    image_path: str
    label: str
    dataset: str
    camera_id: str
    location_id: str
    slot_id: str
    timestamp: str | None = None
    weather: str | None = None
    sha256: str | None = None
    width: int | None = None
    height: int | None = None
    split: str | None = None


def _image_hash(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def validate_image(path: Path, max_bytes: int = 20 * 1024 * 1024, max_pixels: int = 20_000_000) -> tuple[int, int, list[str]]:
    if Image is None:
        raise RuntimeError("Pillow is required for image validation; install requirements.txt")
    errors: list[str] = []
    if not path.is_file():
        return 0, 0, ["missing_file"]
    if path.stat().st_size > max_bytes:
        errors.append("file_too_large")
    try:
        with Image.open(path) as image:
            image.verify()
        with Image.open(path) as image:
            width, height = image.size
    except Exception as exc:  # noqa: BLE001 - image decoders expose varied malformed-input exceptions
        return 0, 0, errors + [f"invalid_image:{type(exc).__name__}"]
    if width * height > max_pixels:
        errors.append("image_too_large")
    return width, height, errors


def _parse_record(root: Path, path: Path, dataset: str) -> DatasetRecord | None:
    relative = path.relative_to(root).as_posix()
    match = CNRPARK_RE.match(relative) or CNR_EXT_RE.match(relative)
    if not match:
        return None
    values = match.groupdict()
    if "stamp" in values and values.get("stamp"):
        timestamp = datetime.strptime(values["stamp"], "%Y%m%d_%H%M").isoformat()
        weather = None
        location = "cnrpark"
    else:
        timestamp = datetime.strptime(f"{values['date']} {values['time'].replace('.', ':')}", "%Y-%m-%d %H:%M").isoformat()
        weather = values.get("weather", "").lower()
        location = "cnr-ext"
    return DatasetRecord(relative, "occupied" if values["label"].lower() == "busy" else "vacant", dataset, values["camera"], location, values["slot"], timestamp, weather)


def build_manifest(data_root: Path, output_path: Path, dataset: str = "cnrpark", limit: int | None = None) -> dict:
    records: list[DatasetRecord] = []
    errors: list[dict] = []
    image_paths = sorted(path for path in data_root.rglob("*") if path.is_file() and path.suffix.lower() in {".jpg", ".jpeg", ".png"})
    for path in image_paths:
        record = _parse_record(data_root, path, dataset)
        if record is None:
            continue
        width, height, image_errors = validate_image(path)
        if image_errors:
            errors.append({"image_path": record.image_path, "errors": image_errors})
            continue
        records.append(DatasetRecord(**{**asdict(record), "sha256": _image_hash(path), "width": width, "height": height}))
        if limit and len(records) >= limit:
            break
    manifest = {"schema_version": "1.0", "dataset": dataset, "root": str(data_root), "records": [asdict(record) for record in records], "validation_errors": errors}
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return manifest


def load_manifest(path: Path) -> list[DatasetRecord]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if value.get("schema_version") != "1.0" or not isinstance(value.get("records"), list):
        raise ValueError("unsupported manifest")
    return [DatasetRecord(**record) for record in value["records"]]


def validate_manifest(records: Iterable[DatasetRecord], data_root: Path | None = None) -> list[str]:
    records = list(records)
    errors: list[str] = []
    if not records:
        return ["empty_manifest"]
    paths = [record.image_path for record in records]
    if len(paths) != len(set(paths)):
        errors.append("duplicate_image_path")
    hashes = [record.sha256 for record in records if record.sha256]
    if len(hashes) != len(set(hashes)):
        errors.append("duplicate_image_hash")
    if any(record.label not in {"occupied", "vacant"} for record in records):
        errors.append("invalid_label")
    if data_root:
        for record in records:
            path = (data_root / record.image_path).resolve()
            try:
                path.relative_to(data_root.resolve())
            except ValueError:
                errors.append(f"path_traversal:{record.image_path}")
    return sorted(set(errors))


def grouped_split(records: Iterable[DatasetRecord], fold: int = 0, folds: int = 2, group_by: tuple[str, ...] = ("camera_id", "location_id")) -> tuple[list[DatasetRecord], list[DatasetRecord]]:
    records = list(records)
    if folds < 2 or not 0 <= fold < folds:
        raise ValueError("fold must be within at least two folds")
    groups: dict[str, list[DatasetRecord]] = {}
    for record in records:
        group_value = "|".join(str(getattr(record, field)) for field in group_by)
        groups.setdefault(group_value, []).append(record)
    if len(groups) < folds:
        raise ValueError(f"need at least {folds} groups, got {len(groups)}")
    ordered = sorted(groups, key=lambda value: hashlib.sha256(value.encode()).hexdigest())
    test_groups = set(ordered[fold::folds])
    train = [record for record in records if "|".join(str(getattr(record, field)) for field in group_by) not in test_groups]
    test = [record for record in records if "|".join(str(getattr(record, field)) for field in group_by) in test_groups]
    if not train or not test:
        raise ValueError("grouped split produced an empty partition")
    return train, test


def assign_split(records: Iterable[DatasetRecord], fold: int = 0, folds: int = 2) -> list[DatasetRecord]:
    records = list(records)
    train, test = grouped_split(records, fold, folds)
    test_paths = {record.image_path for record in test}
    return [DatasetRecord(**{**asdict(record), "split": "test" if record.image_path in test_paths else "train"}) for record in train + test]


def manifest_stats(records: Iterable[DatasetRecord]) -> dict:
    values = list(records)
    return {"records": len(values), "classes": dict(sorted(Counter(record.label for record in values).items())), "cameras": sorted({record.camera_id for record in values}), "locations": sorted({record.location_id for record in values}), "weather": dict(sorted(Counter(record.weather or "unknown" for record in values).items())), "timestamps": {"min": min((record.timestamp for record in values if record.timestamp), default=None), "max": max((record.timestamp for record in values if record.timestamp), default=None)}}


def write_csv(records: Iterable[DatasetRecord], path: Path) -> None:
    values = list(records)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(asdict(values[0])) if values else list(DatasetRecord.__dataclass_fields__))
        writer.writeheader()
        writer.writerows(asdict(record) for record in values)

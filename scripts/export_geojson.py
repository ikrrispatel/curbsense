#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from curbsense.geospatial import to_geojson


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("spaces", type=Path, help="JSON array of image-space parking spaces")
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    spaces = json.loads(args.spaces.read_text(encoding="utf-8"))
    to_geojson(spaces, args.output)
    print(f"wrote image-space GeoJSON to {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

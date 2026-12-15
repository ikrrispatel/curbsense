#!/usr/bin/env python3
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from curbsense.web import serve


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-root", type=Path, default=Path("data/raw/cnrpark"))
    parser.add_argument("--manifest", type=Path, default=Path("data/manifests/cnrpark.json"))
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    serve(args.data_root, args.manifest, args.host, args.port)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

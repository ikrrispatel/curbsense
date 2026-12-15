#!/usr/bin/env python3
"""Download the small official CNRPark patch archive into ignored data/."""

from __future__ import annotations

import argparse
import hashlib
import urllib.request
import zipfile
from pathlib import Path

# The publisher page currently links this immutable GitHub release asset after
# its legacy HTTP archive endpoint began returning 404. Dataset provenance and
# terms remain those of CNRPark; this is not a third-party mirror.
URL = "https://github.com/fabiocarrara/deep-parking/releases/download/archive/CNRPark-Patches-150x150.zip"
MAX_ARCHIVE_BYTES = 80 * 1024 * 1024


def safe_extract(archive: Path, destination: Path) -> None:
    destination = destination.resolve()
    with zipfile.ZipFile(archive) as handle:
        for member in handle.infolist():
            target = (destination / member.filename).resolve()
            try:
                target.relative_to(destination)
            except ValueError as exc:
                raise ValueError(f"archive traversal entry: {member.filename}") from exc
        handle.extractall(destination)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=Path("data/raw/cnrpark"))
    parser.add_argument("--url", default=URL)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    archive = args.output.parent / "CNRPark-Patches-150x150.zip"
    request = urllib.request.Request(args.url, headers={"User-Agent": "CurbSense-reproducible-dataset-script/1.0"})
    with urllib.request.urlopen(request, timeout=120) as response, archive.open("wb") as destination:
        content_length = int(response.headers.get("Content-Length", "0") or 0)
        if content_length > MAX_ARCHIVE_BYTES:
            raise ValueError("archive exceeds configured size limit")
        total = 0
        while chunk := response.read(1024 * 1024):
            total += len(chunk)
            if total > MAX_ARCHIVE_BYTES:
                raise ValueError("archive exceeds configured size limit")
            destination.write(chunk)
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    safe_extract(archive, args.output)
    print(f"downloaded {archive} ({archive.stat().st_size} bytes, sha256={digest})")
    print(f"extracted into {args.output}; source={args.url}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

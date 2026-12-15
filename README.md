# CurbSense

### Parking perception with explicit uncertainty.

[![CI](https://github.com/ikrrispatel/curbsense/actions/workflows/ci.yml/badge.svg)](https://github.com/ikrrispatel/curbsense/actions/workflows/ci.yml)

CurbSense is now a reproducible computer-vision workbench for parking-space occupancy: it ingests real labeled parking imagery, validates provenance and image integrity, learns a transparent CPU model, reports camera-held-out performance and calibration, assigns detections to image-space parking polygons, and exposes evidence through a local API/UI.

The original CurbSense hackathon evaluator is preserved. Its visible/hidden task separation, deterministic decision engine, structured runner boundary, safety grading, security tests, attribution, and Git history remain regression-tested as a separate harness surface. That legacy evaluator uses only the Python standard library; the V2 core contribution is the independently authored image/data/evaluation pipeline around it.

## What is implemented

- Real CNRPark occupancy patches with a reproducible download script, SHA-256 manifest, image validation, class/camera/timestamp metadata, and no-data-in-Git policy.
- Deterministic grouped splits by camera and location to prevent near-duplicate leakage.
- A majority baseline and a transparent diagonal-Gaussian classifier over brightness, contrast, edge density, and color spread.
- `occupied`, `vacant`, and explicit `unknown` predictions with confidence and batch inference.
- Polygon validation, boundary-aware point-in-polygon, bounding-box intersection/IoU, and one-to-one vehicle-to-space assignment.
- Accuracy, precision, recall, F1, balanced accuracy, false-vacant/false-occupied rates, abstention, Brier score, ECE, bootstrap intervals, latency percentiles, and cost-weight sensitivity analysis.
- Past-only temporal smoothing, transitions, occupancy durations, and image-space GeoJSON. No GPS or legal availability is inferred.
- A path-restricted JSON API and evidence viewer that run entirely on local files.
- The legacy model runner remains available for isolated harness tests; it is not the default CV inference path.

## Verified CNRPark experiment

Run the experiment locally:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python scripts/download_cnrpark.py
python scripts/build_cv_manifest.py
python scripts/run_cv_eval.py
python scripts/benchmark_cv.py
```

The run recorded in `reports/cnrpark-evaluation.json` used the publisher-linked 36.6 MB CNRPark patch archive: 12,584 labeled patches, 8,402 occupied and 4,182 vacant, from cameras A and B at one CNR parking location. The two folds hold out an entire camera; the result is not city-wide geographic generalization.

| Model / held-out camera | Accuracy | Balanced accuracy | F1 | False-vacant rate | False-occupied rate | Unknown rate | Brier | ECE |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Gaussian features / B | 0.825 | 0.798 | 0.880 | 0.143 | 0.238 | 0.043 | 0.155 | 0.134 |
| Gaussian features / A | 0.912 | 0.907 | 0.927 | 0.062 | 0.106 | 0.084 | 0.091 | 0.059 |
| Majority / B | 0.746 | 0.500 | 0.854 | 0.000 | 1.000 | 0.000 | 0.215 | 0.159 |
| Majority / A | 0.587 | 0.500 | 0.740 | 0.000 | 1.000 | 0.000 | 0.268 | 0.159 |

The feature model is better than the majority baseline on these held-out folds, but the fold gap is itself evidence of camera dependence. Accuracy and confusion metrics use classified outputs; the `unknown` rate is reported separately. These metrics are measured on this dataset and protocol only; they are not a guarantee of deployment behavior. Bootstrap intervals, confusion matrices, calibration bins, latency, and threshold tables are in the JSON report.

## Architecture

```text
CNRPark archive -> manifest + image validation -> grouped camera split
                                                   |
                 majority baseline --------------+--> predictions
                 Gaussian features ---------------+       |
                                                         +--> metrics/calibration/risk
image-space polygons + vehicle boxes -> deterministic assignment
timestamped predictions -> past-only temporal analysis
manifest/prediction evidence -> local JSON API + viewer + GeoJSON
```

The current dataset uses 150×150 parking-space patches, so it supports occupancy classification rather than full-frame vehicle localization. The geometry engine is ready for full-frame detections and is tested independently; CNR-EXT full-frame data is a documented next dataset rather than an unmeasured claim.

## Local evidence viewer

After building a manifest:

```bash
python scripts/serve.py --data-root data/raw/cnrpark --manifest data/manifests/cnrpark.json
```

Open `http://127.0.0.1:8765`. The API provides `/api/health`, `/api/manifest`, and a POST `/api/infer` accepting a dataset-relative `image_path`. Requests are size-limited and path traversal is rejected. The UI labels the model, confidence, abstention state, and image-space boundary explicitly.

## Dataset and licensing

CNRPark is published by the CNR Research Area in Pisa. The official project page describes its camera, timestamp, weather, slot, and occupancy metadata. The legacy HTTP archive endpoint returned 404 during this rebuild; the publisher-linked [deep-parking release asset](https://github.com/fabiocarrara/deep-parking/releases/download/archive/CNRPark-Patches-150x150.zip) was downloaded locally, hashed, and excluded from Git. Dataset terms remain those of the source; the repository does not redistribute the archive.

PKLot, CNR-EXT, MetaPKLot, and municipal sensor datasets are compared in [references/REFERENCE_ANALYSIS.md](references/REFERENCE_ANALYSIS.md). The repository avoids bundling AGPL Ultralytics code or weights; its current inference model is independently authored and CPU-friendly.

## Quality gates

```bash
sh scripts/test_all
.venv/bin/ruff check curbsense scripts tests
.venv/bin/pytest -q
gitleaks git --redact --report-format json --report-path /tmp/curbsense-gitleaks.json
semgrep scan --config semgrep.yml --error curbsense scripts tests
trivy fs --scanners vuln,secret,misconfig --exit-code 1 .
```

The full benchmark is intentionally opt-in because data is downloaded locally and is not needed in every CI run. The checked-in tests use small generated image fixtures and preserve the original 26 harness tests alongside the V2 tests.

## Privacy and safety boundary

The repository does not perform facial recognition, license-plate recognition, personal tracking, ticketing, enforcement, or legal parking-availability claims. Image-space coordinates are not geographic coordinates. Cost weights in reports are hypothetical decision-analysis assumptions, not measured savings.

## Project documents

- [Reference, dataset, and license analysis](references/REFERENCE_ANALYSIS.md)
- [Architecture](ARCHITECTURE.md)
- [Interview preparation](docs/INTERVIEW_PREP.md)
- [Resume evidence](reports/resume-evidence.md)
- [CurbSense V2 status](.projectforge/STATUS.md)
- [Original audited handoff](HANDOFF.md)
- [Original task manifest](tasks/manifest.json)
- [Attribution](ATTRIBUTION.md)
- [License](LICENSE)

## Attribution

CurbSense retains selected reproducibility and harness patterns from the MIT-licensed [`BRYANN2K/llm-engineering-benchmark`](https://github.com/BRYANN2K/llm-engineering-benchmark) by Bryan N.; see [ADAPTATION.md](ADAPTATION.md) and [ATTRIBUTION.md](ATTRIBUTION.md). V2 dataset, geometry, inference, evaluation, API, and UI code is independently authored.

AI tools assisted with implementation and drafting. Human review of tasks, policies, references, data terms, grading rules, reports, and release evidence remains required.

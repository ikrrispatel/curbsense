# CurbSense resume evidence

## Professional title

Computer Vision Parking Occupancy and Spatial Evaluation Platform

## Verified stack

Python 3.13; Pillow; deterministic feature engineering; diagonal Gaussian classification; grouped camera-held-out evaluation; calibration and cost-sensitive threshold analysis; image-space geometry; JSON/GeoJSON; standard-library HTTP API; pytest; Ruff; Gitleaks; Semgrep; Trivy; GitHub Actions.

## XYZ-formula bullets

- Built a reproducible parking-perception pipeline that ingests and validates 12,584 CNRPark occupancy patches across two cameras, producing SHA-256 manifests and camera-grouped splits to prevent near-duplicate leakage.
- Implemented an independently authored CPU feature classifier and deterministic geometry/evaluation stack; on held-out cameras it measured 0.825–0.912 accuracy, 0.798–0.907 balanced accuracy, and explicit 0.043–0.084 abstention rates across the two folds.
- Delivered calibration, false-vacant/false-occupied risk tables, past-only temporal analysis, image-space GeoJSON, and a path-restricted local API; benchmarked single-image inference at measured p50 2.51 ms and p99 2.60 ms on the recorded Apple Silicon host for a 250-image sample.

## ATS keywords

Computer vision; image classification; parking occupancy; spatial reasoning; polygon geometry; IoU; dataset engineering; data leakage prevention; grouped cross-validation; camera-held-out evaluation; confidence calibration; Brier score; expected calibration error; selective classification; abstention; error analysis; temporal smoothing; GeoJSON; geospatial analytics; reproducible ML; CPU inference; Python; Pillow; pytest; CI/CD; security scanning.

## Metric interpretation limits

The evaluation is one labeled CNRPark location with two cameras and a patch-classification subset. It is not full-frame vehicle detection, city-wide applicability, real-time deployment, legal parking availability, measured financial savings, or evidence of superiority beyond the stated protocol. The benchmark is host-specific and uses a transparent non-neural model.

# CurbSense V2 milestone ledger

| ID | Milestone | Applicable | Status | Validation command/evidence | Commit | Commit rationale |
|---|---|---|---|---|---|---|
| M0 | Audit, preflight, reference/licensing research | yes | committed | `gitleaks git`; baseline `sh scripts/test_all`; `references/REFERENCE_ANALYSIS.md` | 50a3a57 | Research and durable scope checkpoint. |
| M1 | Dataset manifest, image validation, leakage-safe splits | yes | committed | CNRPark manifest: 12,584 records, 0 validation errors; dataset tests | 547148c | Dataset adapter and manifest tools are one contract. |
| M2 | Spatial geometry and assignment | yes | committed | Geometry boundary and conflict tests in `tests/test_cv.py` | eff1792 | Shared with M3/M4 because core CV primitives are inseparable from their tests. |
| M3 | Occupancy inference and abstention | yes | committed | Real-PNG feature-model tests; invalid-image handling | eff1792 | Shared with M2/M4 because core CV primitives are inseparable from their tests. |
| M4 | Evaluation, calibration, cost thresholds, temporal analytics | yes | committed | `reports/cnrpark-evaluation.json`; metric and temporal tests | eff1792 | Shared with M2/M3 because core CV primitives are inseparable from their tests. |
| M5 | Image-space geospatial export, API, and evidence UI | yes | committed | GeoJSON tests; loopback API integration test | 125dd70 | API/UI and evidence artifacts are one runnable surface. |
| M6 | Performance, security, CI, documentation | yes | committed | `reports/cnrpark-benchmark.json`; Gitleaks; Trivy; Ruff; pytest; Semgrep; portfolio gate; public Actions run `49668595601` | babe942 | Final security, packaging, quality-gate, CI, and dependency-remediation checkpoint. |
| M7 | Independent review and remediation | yes | committed | `reports/independent-review.md`; final regression and scan rerun | 3bd986c | Review evidence is a distinct release gate with its own hardening commit. |
| M8 | Publication preparation and profile sync | yes | committed | `reports/release-readiness.md`; root `reports/profile-sync/2026-12-15-curbsense-v2.md`; public release, Actions, metadata, and profile verification | 2b833f6 | Public release and profile evidence are complete; the exact release tag and final successful Actions run are recorded. |

## Non-applicable rows

- Neural-network fine-tuning: not required for the selected patch-classification problem; a transparent CPU model is the measured baseline, with pretrained model licensing intentionally avoided.
- Real-world GPS/CRS analytics: source patch data has no trustworthy geographic coordinates; image-space GeoJSON is implemented and labeled accordingly.
- Legal parking availability/enforcement: explicitly out of scope.
- Docker deployment: available for future packaging but not required for the local reproducible CPU application; Docker availability is recorded in preflight.

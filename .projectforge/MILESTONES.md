# CurbSense V2 milestone ledger

| ID | Milestone | Status | Focused validation | Commit |
|---|---|---|---|---|
| M0 | Audit, preflight, reference/licensing research | complete | Gitleaks history; baseline suite; `references/REFERENCE_ANALYSIS.md` | pending |
| M1 | Dataset manifest, image validation, leakage-safe splits | complete | 12,584-record CNRPark manifest; focused tests | pending |
| M2 | Spatial geometry and assignment | complete | Geometry boundary/conflict tests | pending |
| M3 | Occupancy inference and abstention | complete | Real-image fixture model tests; invalid-image handling | pending |
| M4 | Evaluation, calibration, cost thresholds, temporal analytics | complete | `reports/cnrpark-evaluation.json`; metric/temporal tests | pending |
| M5 | Image-space geospatial export, API, and evidence UI | complete | GeoJSON tests; loopback API integration test | pending |
| M6 | Performance, security, CI, documentation | in_progress | `reports/cnrpark-benchmark.json`; Gitleaks/Trivy; Semgrep/CI pending | pending |
| M7 | Independent review and remediation | planned | Review record; regression suite | pending |
| M8 | Publication preparation and profile sync | planned | Portfolio/publication quality gates; GitHub verification | pending |

## Non-applicable rows

- Neural-network fine-tuning: not required for the selected patch-classification problem; a transparent CPU model is the measured baseline, with pretrained model licensing intentionally avoided.
- Real-world GPS/CRS analytics: source patch data has no trustworthy geographic coordinates; image-space GeoJSON is implemented and labeled accordingly.
- Legal parking availability/enforcement: explicitly out of scope.
- Docker deployment: available for future packaging but not required for the local reproducible CPU application; Docker availability is recorded in preflight.

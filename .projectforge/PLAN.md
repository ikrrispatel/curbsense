# CurbSense V2 plan

## Classification

- Domain: computer vision / applied machine learning / geospatial analytics.
- Complexity: advanced portfolio project.
- Differentiation: parking-space perception, deterministic spatial assignment, held-out camera evaluation, calibration, temporal analytics, and reproducible CPU benchmarks. The planned Urban Parking Intelligence Engine is broader demand forecasting and infrastructure optimization; it is not duplicated here.

## Acceptance criteria

1. A documented, licensed dataset adapter ingests real parking imagery and labels without committing the data.
2. Image validation, grouped leakage-safe splits, reproducible manifests, and distribution reports are implemented and tested.
3. A real image inference path supports a transparent baseline and a trained lightweight feature model, confidence, abstention, batch inference, and invalid-image handling.
4. Deterministic geometry covers polygon validation, point-in-polygon, IoU/intersection, and one-to-one vehicle-to-space assignment.
5. Evaluation reports actual confusion metrics, abstention, calibration, cost-sensitive thresholds, latency, and held-out camera results.
6. Temporal, image-space geospatial, GeoJSON, API, and browser evidence surfaces operate on actual artifacts.
7. Security, attribution, CI, benchmark, independent review, and release evidence are complete; unsupported claims remain documented as limitations.

## Implementation order

1. Reference and dataset research; provenance and licensing matrix.
2. Dataset records, validation, ingestion, split, and statistics.
3. Geometry and occupancy inference.
4. Metrics, calibration, temporal and image-space analytics.
5. CLI, API, visual evidence surface, and exports.
6. Tests, security, benchmark, documentation, review, remediation, release.

## Portfolio evidence

- Closest overlap: the legacy CurbSense harness and the portfolio's emerging ML evidence.
- New competency: real-data computer vision evaluation with camera-held-out generalization and spatial reasoning.
- Required evidence: CNRPark provenance, actual manifest counts, generated evaluation JSON, failure taxonomy, benchmark JSON, reproducible commands, and explicit no-GPS/no-enforcement boundaries.
- Target roles: machine-learning engineering, computer vision, applied AI, data science, research engineering, geospatial analytics, and backend engineering.

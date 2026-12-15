# CurbSense V2 decisions

## 2026-12-15

- Preserve the original schema, runner, decision, grader, security tests, task manifests, attribution, and Git history. The legacy harness remains an isolated regression surface, not the CV production path.
- Use CNRPark's small official patch archive as the first reproducible dataset because it is materially smaller than PKLot and contains real labeled occupancy patches with camera, timestamp, and class information. Do not redistribute downloaded images.
- Prefer a transparent Pillow-based feature model and majority baseline over Ultralytics YOLO or MMDetection. Ultralytics is AGPL-3.0 and its weight licensing requires separate review; a CPU-friendly, independently implemented classifier is sufficient for the occupancy-patch task and keeps the release license boundary clear.
- Use image-space coordinates only unless source metadata supplies real CRS/GPS. Never invent locations or claim legal availability, enforcement, or city-wide applicability.
- Use standard-library HTTP serving and JSON rather than introducing a frontend build system; the interface is an evidence viewer over actual predictions.
- Unknown is a first-class prediction. Thresholds and cost assumptions are reported separately from measured financial outcomes.
- Graphify was run in AST-only mode because no approved semantic extraction key is configured. Repomix was run in sandboxed project scope. Codebase Memory was unavailable because no repository-indexing mutation tool is exposed in this session.

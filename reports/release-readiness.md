# CurbSense V2 release readiness

Prepared 2026-12-15 after the local portfolio gate and public release.

## Local release decision

The CurbSense V2 implementation is locally ready for the ProjectForge
portfolio stage. The release evidence includes:

- real CNRPark provenance and a validated 12,584-record manifest;
- camera-held-out evaluation, calibration, cost-sensitive threshold evidence,
  temporal analytics, and a reproducible Apple Silicon benchmark;
- a bounded local API/UI and image-space GeoJSON export;
- passing focused tests, Ruff, Semgrep, Gitleaks, and Trivy checks;
- an independent review with no unresolved critical or high-priority code
  findings.

The measured model is a transparent CPU feature baseline, not a claim of
city-scale or full-frame parking detection. The source timestamp timezone is
unknown, the released dataset is patch-level, and the evaluation contains one
location and two cameras; these limitations remain part of the release claim.

## Public release verification

The validated range was pushed to the public `main` branch of
`ikrrispatel/curbsense`. Release `v2.0.0` points to the implementation commit
`0049c188925a9d08d57952320f1890d0a26ea187`; security patch release `v2.0.1`
points to `babe942481fd4f19eaa064bac58315bf7d8ddc85`. Final public GitHub
Actions run `49668595601` passed both the test and security jobs after the
pytest upgrade. The repository metadata
description and seven prepared topics were applied. The profile README was
updated in `ikrrispatel/ikrrispatel` at commit `f1a6645` with the evidence-backed
CurbSense row; no unsupported stack or pin claims were added.

The earlier docs-only run `49667553747` failed only because a shallow
checkout could not resolve the pushed parent range; no secret was reported.

The only external warning observed was GitHub's non-blocking Node.js 20
deprecation annotation for existing third-party actions. The Trivy action
reference was corrected from the invalid unprefixed `0.28.0` to the published
`v0.36.0` tag before the successful run. Trivy now reports zero vulnerabilities
in both `requirements.txt` and `uv.lock`.

## Exact local commits

The implementation release tag points to `0049c18`, the security patch tag
points to `babe942`, and final local release-status evidence is recorded in
documentation checkpoint `ac4e79d`:

```text
babe942 fix(security): upgrade pytest to fixed release
48077ce fix(ci): fetch history for gitleaks
128e5aa docs(release): record public v2.0.0 publication
0049c18 fix(ci): pin existing trivy action release
3c473b3 chore(hygiene): ignore build metadata
864ee64 docs(status): record passing portfolio gate
ad14bde fix(build): make package and quality gate reproducible
3bd986c fix(release): harden security gates and record review
125dd70 feat(app): add local evidence API benchmarks and documentation
eff1792 feat(cv): add occupancy inference geometry and evaluation
547148c feat(dataset): add CNRPark manifest and grouped splits
50a3a57 docs(research): record CurbSense V2 scope and provenance
```

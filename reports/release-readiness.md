# CurbSense V2 release readiness

Prepared 2026-12-15 for the local portfolio gate.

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

## External publication blocker

The target repository is `ikrrispatel/curbsense`. `gh auth status` reports an
invalid GitHub token and authenticated API access fails. No push, release, or
profile mutation is claimed or attempted after that check. The exact owner
action is to re-authenticate GitHub CLI, then push `main`, verify Actions and
release status, and apply only the prepared profile-sync recommendations.

## Exact local commits

The implementation range ends at `3bd986c`:

```text
3bd986c fix(release): harden security gates and record review
125dd70 feat(app): add local evidence API benchmarks and documentation
eff1792 feat(cv): add occupancy inference geometry and evaluation
547148c feat(dataset): add CNRPark manifest and grouped splits
50a3a57 docs(research): record CurbSense V2 scope and provenance
```

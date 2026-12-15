# CurbSense V2 status

## Current phase

Reference research, data pipeline, CV core, evaluation, API/UI, documentation, review, local release preparation, and the portfolio gate are complete; external publication is blocked by authentication.

## Completed validations

- Historical Gitleaks scan: 10 commits, no leaks.
- Baseline `sh scripts/test_all`: pass; legacy harness remains green.
- Graphify AST-only map: 156 nodes, 372 edges, 10 communities.
- Repomix sandbox pack: 61 files, 20,030 compressed tokens.
- Host preflight: Python 3.15.3 arm64, Apple Silicon, 145 GiB free, Docker 29.9.2.
- Local CNRPark manifest: 12,584 records; occupied 8,402; vacant 4,182; cameras A/B; validation errors 0.
- Held-out evaluation: Gaussian feature model accuracy 0.825 (camera B) and 0.912 (camera A); majority baseline 0.746 and 0.587.
- Benchmark: 250-image sample, p50 2.426 ms, p95 2.552 ms, p99 2.670 ms, 408.2 images/s on Apple Silicon arm64.
- Focused tests: `sh scripts/test_all` reports 31 passed and 1 optional loopback API test skipped by default; the loopback test passed when explicitly enabled outside the sandbox, for 32 collected tests.
- Trivy filesystem scan after Pillow 13.0.0 upgrade: 0 HIGH/CRITICAL vulnerabilities in requirements.txt.
- Gitleaks current history scan: clean.
- Final local hardening commit: `3bd986c` (`fix(release): harden security gates and record review`).
- Local release-readiness evidence commit: `891a202` (`docs(status): close portfolio release evidence`).
- Quality-gate remediation commit: `ad14bde` (`fix(build): make package and quality gate reproducible`).
- Final portfolio gate: pass; milestone ledger, git diff, Ruff, pytest, Gitleaks, Trivy, Semgrep, and quality manifest all passed.
- Milestone commit trace: M0 `50a3a57`; M1 `547148c`; M2/M3/M4 `eff1792`; M5 `125dd70`; M6 `ad14bde`; M7 `3bd986c`; M8 `891a202`.
- Independent review: no unresolved critical/high code findings; accepted limitations are source-timezone ambiguity, patch-level rather than full-frame scope, and one-location/two-camera generalization.

## Open blockers

- GitHub CLI token is invalid and API access failed; publication requires documented re-authentication before push/release.
- No Codebase Memory project index exists and the exposed toolset has no index operation.
- Graphify semantic extraction is unavailable without a configured approved key; AST-only evidence is retained.
- Host Semgrep required elevated certificate/log permissions; repository-local `semgrep.yml` passed with 0 findings and CI pins Semgrep 1.189.0.

## Next action

Re-authenticate `gh`, push/verify the exact commits, and apply only the prepared profile-sync recommendations. Until then, the project remains locally portfolio-ready but unpublished.

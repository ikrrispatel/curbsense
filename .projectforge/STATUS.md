# CurbSense V2 status

## Current phase

Reference research, data pipeline, CV core, evaluation, API/UI, and documentation implemented; release validation in progress.

## Completed validations

- Historical Gitleaks scan: 10 commits, no leaks.
- Baseline `sh scripts/test_all`: pass; 26 tests pass.
- Graphify AST-only map: 156 nodes, 372 edges, 10 communities.
- Repomix sandbox pack: 61 files, 20,030 compressed tokens.
- Host preflight: Python 3.15.3 arm64, Apple Silicon, 145 GiB free, Docker 29.9.2.
- Local CNRPark manifest: 12,584 records; occupied 8,402; vacant 4,182; cameras A/B; validation errors 0.
- Held-out evaluation: Gaussian feature model accuracy 0.825 (camera B) and 0.912 (camera A); majority baseline 0.746 and 0.587.
- Benchmark: 250-image sample, p50 2.426 ms, p95 2.552 ms, p99 2.670 ms, 408.2 images/s on Apple Silicon arm64.
- Focused tests: 31 passed, 1 loopback API test skipped by default; loopback test passed when explicitly enabled outside sandbox.
- Trivy filesystem scan after Pillow 13.0.0 upgrade: 0 HIGH/CRITICAL vulnerabilities in requirements.txt.
- Gitleaks current history scan: clean.

## Open blockers

- GitHub CLI token is invalid and API access failed; publication requires documented re-authentication before push/release.
- No Codebase Memory project index exists and the exposed toolset has no index operation.
- Graphify semantic extraction is unavailable without a configured approved key; AST-only evidence is retained.
- Host Semgrep required elevated certificate/log permissions; repository-local `semgrep.yml` passed with 0 findings and CI pins Semgrep 1.189.0.

## Next action

Run the complete ProjectForge portfolio gate, record the final commit, then attempt authenticated GitHub release checks; profile synchronization remains downstream of authentication.

# Independent review and remediation

Review date: 2026-12-15. The delegated review agent timed out without a result, so this is a fresh manual review of the committed implementation using Graphify, targeted source inspection, Ruff, pytest, Gitleaks, Semgrep, and Trivy. No unresolved critical or high-priority code findings remain.

## Findings

| Severity | Finding | Resolution/evidence |
|---|---|---|
| High, remediated | Pillow 11.3.0 was flagged by the current Trivy database with fixed versions beginning at 13.0.0. | Upgraded and pinned Pillow 13.0.0 in `requirements.txt` and `pyproject.toml`; Trivy now reports 0 HIGH/CRITICAL vulnerabilities. |
| Medium, remediated | The final filesystem scan identified a pytest advisory with a fixed version at 9.0.3. | Upgraded and pinned pytest 9.0.3 in `requirements.txt`, `pyproject.toml`, and `uv.lock`; rerun the full test and security gates. |
| Medium, accepted limitation | CNRPark patch data provides local wall-clock timestamps without a source timezone. | Syntax is normalized to ISO-like strings, no timezone is fabricated, and the limitation is recorded in `reports/cnrpark-provenance.json`. |
| Medium, accepted limitation | The downloaded subset is per-slot patches, not full-frame vehicle detections; geometry is therefore not claimed as a measured CNRPark result. | Geometry is independently unit-tested and exposed for future full-frame annotations; README and reference analysis state the boundary. |
| Medium, accepted limitation | Two cameras share one parking location, so the held-out fold is camera generalization, not geographic/city generalization. | Grouped split, fold metrics, and limitation are included in `reports/cnrpark-evaluation.json` and README. |
| Low, remediated | `scripts/test_all` would use system Python even when the isolated Pillow environment was present. | Script selects `.venv/bin/python` when available; CI installs requirements into its runner Python. |
| Low, accepted environment limitation | The host Semgrep binary required elevated certificate/log permissions. | Repository-local `semgrep.yml` ran successfully with the required host environment and found 0 findings; CI pins Semgrep 1.189.0. |
| Low, accepted environment limitation | Browser screenshot automation was unavailable in this session. | Local API loopback integration passed with explicit opt-in; the static UI was manually inspected and browser verification remains a release limitation, not a fabricated pass. |

## Review checks

- Dataset paths are resolved under the configured root; symlink escapes are rejected.
- Archive extraction checks every member for path traversal and enforces a download size cap.
- Image validation verifies bytes and dimensions before manifest inclusion.
- Camera/location groups are disjoint between train and held-out partitions.
- Unknown predictions remain separate from binary confusion metrics.
- Model output is never executed; the legacy HTTP runner retains bounded response parsing and secret redaction.
- The local API is loopback-oriented, bounds request bodies, and rejects traversal.
- No facial recognition, license-plate identification, or legal parking-availability claim is implemented.
- No credentials or downloaded dataset bytes are tracked.

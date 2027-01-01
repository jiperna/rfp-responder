# Remaining focused Dagu PoC checks

These are the two focused Dagu-specific checks identified for the current PoC. Use synthetic data, retain actual outcomes and limitations, and do not interpret a passing probe as complete product acceptance. Earlier observations and links to their evidence remain in [DAGU-ASSESSMENT.md](DAGU-ASSESSMENT.md).

## 1. Repeated child-workflow status and retry — COMPLETE for tested scope

**Already observed:** Dagu's read-only API found a running and then successful child through two nested levels under a known root. The CLI's label-based history did not return the child. See [CLI evidence](evidence/2026-12-31-dagu-single-instance/child-cli.json) and [API evidence](evidence/2026-12-31-dagu-single-instance/child-api.json).

- [x] Check whether the API identifies the correct child across repeated iterations, including the currently active iteration and earlier completed iterations.
- [x] Check the status and identity available after a failed child and explicit root retry; record any ambiguity or unsupported behavior.

**Result:** In a synthetic two-level repeated workflow, Dagu's API showed completed Q1 and running Q2 concurrently. After an injected Q2 failure, retry created a new Q2 child ID and the API showed its running and completed states. The current child listing no longer included the earlier failed child after retry, but its details remained queryable by its recorded ID. See [evidence](evidence/2027-01-01-dagu-repeat-child-status/report.json). This tested an explicit retry after a child failure, not an abrupt controller process crash, network partition, distributed worker or production application recovery.

## 2. Codex inside Dagu's sandbox — PENDING

**Already observed:** Codex and Dagu's sandbox were tested separately; Codex has not been run inside that sandbox. The separate sandbox sign-in was not present when last checked. The host Codex sign-in is separate.

- [ ] Complete the separate sandbox Codex sign-in without sharing credentials, then run the synthetic subscription-backed agent probe in the isolated Dagu VM.
- [ ] Record Dagu/Codex versions, actual sandbox configuration, outcome, available usage and any runtime or credential-exposure limitations.

Application identity/admission, human authority and failed-instance recovery questions are tracked in [R14–R16](../reviews/RFP-specification-review-v030.md).

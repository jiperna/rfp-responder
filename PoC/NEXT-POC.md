# Remaining focused Dagu PoC checks

These are the two remaining Dagu-specific checks identified for the current PoC. Use synthetic data, retain actual outcomes and limitations, and do not interpret a passing probe as complete product acceptance. Earlier observations and links to their evidence remain in [DAGU-ASSESSMENT.md](DAGU-ASSESSMENT.md).

## 1. Repeated and interrupted child-workflow status — PENDING

**Already observed:** Dagu's read-only API found a running and then successful child through two nested levels under a known root. The CLI's label-based history did not return the child. See [CLI evidence](evidence/2026-12-31-dagu-single-instance/child-cli.json) and [API evidence](evidence/2026-12-31-dagu-single-instance/child-api.json).

- [ ] Check whether the API identifies the correct child across repeated iterations, including the currently active iteration and earlier completed iterations.
- [ ] Check the status and identity available after a controller interruption or retry; record any ambiguity or unsupported behavior.

## 2. Codex inside Dagu's sandbox — PENDING

**Already observed:** Codex and Dagu's sandbox were tested separately; Codex has not been run inside that sandbox. The separate sandbox sign-in was not present when last checked. The host Codex sign-in is separate.

- [ ] Complete the separate sandbox Codex sign-in without sharing credentials, then run the synthetic subscription-backed agent probe in the isolated Dagu VM.
- [ ] Record Dagu/Codex versions, actual sandbox configuration, outcome, available usage and any runtime or credential-exposure limitations.

Application identity/admission, human authority and failed-instance recovery questions are tracked in [R14–R16](../reviews/RFP-specification-review-v030.md).

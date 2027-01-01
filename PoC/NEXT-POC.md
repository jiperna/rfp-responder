# Remaining focused Dagu PoC checks

These are the focused Dagu-specific checks identified for the current PoC. Use synthetic data, retain actual outcomes and limitations, and do not interpret a passing probe as complete product acceptance. Earlier observations and links to their evidence remain in [DAGU-ASSESSMENT.md](DAGU-ASSESSMENT.md).

## 1. Repeated child-workflow status and retry — COMPLETE for tested scope

**Already observed:** Dagu's read-only API found a running and then successful child through two nested levels under a known root. The CLI's label-based history did not return the child. See [CLI evidence](evidence/2026-12-31-dagu-single-instance/child-cli.json) and [API evidence](evidence/2026-12-31-dagu-single-instance/child-api.json).

- [x] Check whether the API identifies the correct child across repeated iterations, including the currently active iteration and earlier completed iterations.
- [x] Check the status and identity available after a failed child and explicit root retry; record any ambiguity or unsupported behavior.

**Result:** In a synthetic two-level repeated workflow, Dagu's API showed completed Q1 and running Q2 concurrently. After an injected Q2 failure, retry created a new Q2 child ID and the API showed its running and completed states. The current child listing no longer included the earlier failed child after retry, but its details remained queryable by its recorded ID. See [evidence](evidence/2027-01-01-dagu-repeat-child-status/report.json). This tested an explicit retry after a child failure, not an abrupt controller process crash, network partition, distributed worker or production application recovery.

## 2. Codex inside Dagu's sandbox — COMPLETE for tested scope

**Result:** After the separate sandbox sign-in, Dagu 2.32.1 ran one synthetic structured Codex task successfully inside the VM. The trace reported Codex CLI 0.180.0, model `gpt-6.1-terra`, `read-only` sandbox mode and 2,564 tokens used. The pinned image was `node:26@sha256:8a34798af6f10c870a6275d389d816a2db2a940dd3287fe97b2b7e26554561b6`; the configured network allowlist was `chatgpt.com` and `auth.openai.com`. See [sanitized evidence](evidence/2027-01-01-codex-sandbox/report.json).

- [x] Complete the separate sandbox Codex sign-in without sharing credentials, then run the synthetic subscription-backed agent probe in the isolated Dagu VM.
- [x] Record Dagu/Codex versions, sandbox configuration, outcome, available usage and runtime or credential-exposure limitations.

**Limits:** This is one synthetic task, not a full security or quota test. Dagu's sign-in help states the sandbox sign-in is accessible to agents and other programs of that sandbox while the command runs. The sandbox CLI version differs from the earlier host CLI. Claude-specific behavior, actual human authority, role separation and complete access enforcement remain unproven.

## 3. Automatic wake-up when work becomes ready — PENDING

**Goal:** Continue without a separate human start action when ready work appears after the controller has no eligible work. Work enters the ready pool independently of Dagu's running state; the proposed sleep and wake checks coordinate Dagu state and the pool through a shared mutex. The application records human decisions, while Dagu remains responsible for choosing and executing work.

- [ ] Test the available Dagu binding for automatic re-entry, including a webhook-started new controller and whether a waiting run can be resumed where applicable; record actual behavior and requirements.
- [ ] With a minimal synthetic fixture, exercise work arriving while Dagu is asleep, while it is running, and around the empty-pool/sleep transition. Verify that ready work is not missed and that the observed behavior does not start conflicting controllers.
- [ ] Record failure or ambiguity of wake-up delivery and any remaining recovery or integration decisions. Do not treat this probe as a full application implementation.

Application identity/admission, human authority and failed-instance recovery questions are tracked in [R14–R16](../reviews/RFP-specification-review-v030.md).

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

## 3. Automatic wake-up when work becomes ready — COMPLETE for tested scope

**Goal:** Continue without a separate human start action when ready work appears after the controller has no eligible work. Work enters the ready pool independently of Dagu's running state; the proposed sleep and wake checks coordinate Dagu state and the pool through a shared mutex. The application records human decisions, while Dagu remains responsible for choosing and executing work.

- [x] Test the available Dagu binding for automatic re-entry, including a webhook-started new controller and whether a waiting run can be resumed where applicable; record actual behavior and requirements.
- [x] With a minimal synthetic fixture, exercise work arriving while Dagu is asleep, starting, running, and around the empty-pool/sleep transition. Verify that ready work is not missed and that the observed behavior does not start conflicting controllers.
- [x] Record failure or ambiguity of wake-up delivery and remaining recovery or integration decisions. Do not treat this probe as a full application implementation.

**Result:** An authenticated Dagu webhook queued a controller for work arriving while asleep. Work added while the controller was starting or running was consumed by that controller without another wake. Work added during the sleep transition caused a successor to be queued; the one-slot Dagu queue started it only after the prior run finished. All five synthetic items ran once, and retrying an already accepted explicit run ID returned 409. A simulated connection refusal left an item ready; the test harness retried the webhook and Dagu processed it. See [webhook evidence](evidence/2027-01-01-dagu-wake/webhook.json).

A separate Dagu run held its own next step, entered `waiting` and resumed the same run after release. Releasing after the hold was set but before the run entered `waiting` also worked. See [hold/release evidence](evidence/2027-01-01-dagu-wake/hold.json).

**Limits:** The webhook fixture uses a synthetic SQLite serialization mechanism and one-slot Dagu queue; it queues a successor during `stopping` and is a tested candidate, not an agreed production binding. The fixture's retry after connection refusal was performed by the test harness. Application or controller crash, repeated hold/sleep cycles, real review integration and bypass through direct starts were not proven safe by this test. Earlier tests show that direct Dagu starts can bypass the one-slot queue. A follow-up below tests a lost response and graceful service restarts. Choosing the binding and implementing/recovering the coordination remain design and integration work.

## 4. Accepted wake recovery and lost response — COMPLETE for tested scope

- [x] Test whether an accepted, queued wake remains available after Dagu server and scheduler restarts.
- [x] Drop the accepted webhook response and reconcile/retry using the known Dagu run ID; check that it executes once.

**Result:** A local proxy forwarded a webhook, observed Dagu accept it, and deliberately dropped the response to the caller. The queued run was visible by its supplied ID before and after a graceful Dagu server restart. Resubmitting the same ID returned 409, and the same queued run executed once after the scheduler restarted. A further same-ID submission after completion also returned 409. See [sanitized evidence](evidence/2027-01-01-dagu-wake-recovery/report.json).

**Limits:** The test uses an isolated single-host Dagu, a controlled response-dropping proxy and graceful service stops. It does not cover sudden process or power loss, a wake never accepted by Dagu, application-side persistence and recovery, real review integration or distributed workers. A 409 must be reconciled with the intended run; it is not itself proof of business completion.

Application identity/admission, human authority and failed-instance recovery questions are tracked in [R14–R16](../reviews/RFP-specification-review-v030.md).

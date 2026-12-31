# Remaining focused Dagu PoCs

Status applies to the PoC, not the product. Use synthetic data and retain commands, versions, run IDs and actual versus expected outcomes. Do not treat synthetic decisions as human authorization.

## 1. Duplicate review launch and reconciliation — SUPERSEDED

This exploratory approach is closed as superseded, not passed. The agreed direction is to prevent a second active instance of an ID; see items 3–5. The original candidate and its outstanding checks remain below for context, not as the current implementation plan.

**Already observed:** two parent runs can create two native `dag.enqueue` review runs for the same request. Same-parent retry preserved one run; the standalone `dagu enqueue --run-id` CLI rejected duplicate IDs and retained the original waiting run. See [assessment](DAGU-ASSESSMENT.md#detached-review-and-duplicate-launches).

**Original candidate:** use a stable Dagu run ID tied to an exact persisted approval request and candidate/base. On an existing-ID response, inspect the existing run and its exact binding before correlating it. This was a PoC candidate, not an agreed product integration or a business approval. Its uncompleted checks were:

- [ ] Verify two concurrent launches with the same exact request leave one Dagu run and one correlated request.
- [ ] Inject process exit before enqueue and after Dagu accepts enqueue but before correlation; recover from a different parent run without a duplicate.
- [ ] Refuse an existing ID bound to a different candidate, revision or base; do not treat an ID collision alone as success.
- [ ] Refuse stale/superseded candidates and duplicate effective decisions, including after a review becomes terminal.
- [ ] Record any unsupported Dagu interface, ambiguous outcome or remaining atomicity gap and identify whether an explicit design decision is needed.

**Progress:** Eight pairs of concurrent CLI enqueues (four identical, four conflicting) each left one queued run; the losing invocation reported an existing ID. These were CLI processes, not Dagu parent runs, and did not test concurrent request correlation. A separate local fixture recovered after process exit before enqueue and after enqueue before correlation, using a replacement process. It refused bindings with a different candidate, revision or base. See [race](evidence/2026-12-31-dagu-reconciliation/race.json) and [recovery](evidence/2026-12-31-dagu-reconciliation/recovery.json).

**Open failure:** In that fixture a request already marked superseded was still enqueued before correlation was refused. A check after enqueue alone is insufficient. We still need an agreed authority and serialization strategy for candidate changes, enqueue and decisions, and a targeted test of races against supersession. Duplicate decisions and terminal-review behavior have not been tested here. These results do not prove Dagu parent integration or a secure/durable implementation.

## 2. Human authority and agent isolation — PENDING

**Already observed:** a Dagu VM excluded a synthetic host-only file and denied an unlisted network destination. A Community server denied anonymous access but refused a viewer role without a license. The separate Dagu sandbox Codex sign-in has not yet been observed.

**Agreed boundary:** human review and decisions belong to the application; Dagu executes eligible work and re-queries readiness on authorised re-entry. Human-review items are not dispatched as Dagu gates. The implementation and enforcement of human identity and agent isolation remain to be designed and tested.

- [ ] Define and test the human identity and authority implementation for the pilot; licensed Dagu roles are not the selected review decision path.
- [ ] Complete the separate sandbox Codex sign-in without sharing credentials, then test the subscription-backed agent in the isolated Dagu VM.
- [ ] Verify the agent cannot use the application's human decision path or mutate authoritative documents/ledger, while an attributable human can inspect and decide the exact candidate; protect Dagu execution controls as applicable.
- [ ] Exercise stale and duplicate human decisions and verify that denial is enforced outside prompts.
- [ ] Record the actual Dagu version, license/role behavior, sandbox settings, credential exposure, limitations and any unresolved architecture choice.

## 3. Multi-level identifiers — PENDING

- [ ] Explore how identifiers relate an item (section, question or work package), its stages and successive attempts; define the level at which the single-active-instance rule applies.
- [ ] Discuss and agree the identifier model before changing specifications or implementing it.

## 4. Single-instance enforcement — IN PROGRESS

**Agreed rule:** do not start more than one instance of an ID until the prior instance has finished successfully or unsuccessfully, or has been killed. Waiting for review keeps the ID occupied and must not allow further work to launch for that ID. A timeout or kill request alone does not establish that the prior instance has stopped or has been prevented from making authoritative changes.

**Observed (Dagu 2.32.1):** Direct starts with distinct Dagu run IDs and the same synthetic work-item parameter overlapped, even with deprecated `max_active_runs: 1` in the DAG. A direct start also ran while an external synthetic review marker said the item was waiting; Dagu was not integrated with that marker. A one-slot global queue serialized two queued runs, but a direct start overlapped a queued run. A separate direct run succeeded after a deliberately failed run had ended. See [direct-start evidence](evidence/2026-12-31-dagu-single-instance/direct.json) and [queue evidence](evidence/2026-12-31-dagu-single-instance/queue.json).

These observations show that the tested direct-start paths alone do not enforce the business rule. The global queue serializes all its work, not per-item business state, and only governs work submitted through it. The tests do not establish that an integrated admission design is impossible; the authority, entry points and review-state enforcement remain design choices. These are isolated single-host probes, not tests of distributed workers or crash safety.

A separate local probe observed `aborted` after an explicit stop and `failed` after timeout; in each case the synthetic process did not emit its normal end marker, and a later same-item run succeeded. This does not cover detached processes, uncertain stop, external operations, partial effects or admission enforcement. See [termination evidence](evidence/2026-12-31-dagu-single-instance/termination.json).

**Status lookup:** `dagu status` reports a specific run when given its Dagu name and run ID. `dagu history --labels item=... --status running,queued -f json` found matching labelled jobs without knowing their run IDs, including a queued job; a different ID `Q10` did not match `Q1`. Dagu folded label values to lowercase, so IDs `Q1` and `q1` both matched the same label. The CLI history query defaults to the last 30 days and 100 results (maximum 1,000); unlabelled jobs, retention, filtering, limits, snapshots and races need consideration. Status returned `succeeded`, `failed`, `aborted` and `failed` for success, failure, cancellation and timeout respectively; timeout detail appeared in the step error. Human-review state is not Dagu run state. See [status evidence](evidence/2026-12-31-dagu-single-instance/item-status.json).

**Nested lookup:** In the synchronous child test, history did not list the child even when its definition carried `item=Q1`; the recursive CLI display showed its ID, parameter and status. With the root and child IDs, `dagu status --run-id ROOT --sub-run-id CHILD -f json ROOT_DAG` returned running and succeeded states. Dagu's read-only API listed child IDs, item parameters and statuses under a known root, including by traversing one intermediate child; it returned running and succeeded. Child parameters were a formatted string in this test, so exact matching and the complete parameter contract require care. See [CLI evidence](evidence/2026-12-31-dagu-single-instance/child-cli.json) and [API evidence](evidence/2026-12-31-dagu-single-instance/child-api.json). These are local synthetic runs with a known root, not proof of global item search, repeated-run completeness, authenticated deployment, failure recovery or application-held review.

- [ ] Determine whether Dagu can enforce the rule across all launch and retry paths or whether an authoritative admission mechanism is needed; agree the design before implementation.
- [x] Probe status by a known Dagu run ID and labelled lookup for synthetic running/queued item IDs and terminal outcomes; record label normalization and query limits.
- [x] Probe direct-child CLI status and machine-readable API discovery through two child levels, during and after execution.
- [ ] Test simultaneous start attempts, normal completion, failure, waiting for review, cancellation and timeout.
- [ ] Test interruption and uncertain prior state, including in-flight external operations, before allowing a replacement. Coordinate this with item 5.
- [ ] Revisit stale or superseded reviews and duplicate decisions under the agreed rule; the superseded fixture still launched a stale review.

## 5. Failed-instance handling — PENDING

- [ ] Define how to detect and recover partial effects and when a retry or replacement is permitted.
- [ ] Define how an uncertain or unresponsive instance is confirmed stopped or prevented from making further authoritative changes before releasing its ID.
- [ ] Agree the design and test representative interruption, retry and external-operation cases alongside item 4.

# Dagu PoC findings

## Purpose and scope

These probes address the orchestration questions in Phase 0 of the RFP Responder specification. They use synthetic inputs and Dagu 2.32.1. They are experiments, not the responder implementation or pilot acceptance. The domain-oriented fixtures created before the scope was narrowed are exploratory and do not establish business correctness.

## Assessment

Dagu demonstrated the core workflow mechanisms on this host: repeated child workflows, scalar and artifact handoffs, conditional routing, detached review, explicit re-entry, retries and cancellation. The tests also found cases where Dagu's default behavior must be complemented by explicit workflow and application controls. The current evidence is insufficient to say that every RFP Responder requirement is satisfied; the remaining focused PoCs are tracked in [NEXT-POC.md](NEXT-POC.md).

## Findings

### Repeated children and failure handling

A Dagu repeat driven only by the child's `done` output repeated a failed child and later reported success. Dagu also allowed a following step to run after a child was `partially_succeeded`. An invalid but emitted control value repeated until the limit.

A candidate stopped on the tested failed and missing-output cases, validated the control value before the child succeeded, and used a post-repeat status check to stop partial success. It also passed the synthetic normal nested-loop control. A deep child failure stopped the root; explicit same-run retry completed without duplicating fixture acknowledgements. Approval after an earlier iteration resumed with the same parameters; rejection and root cancellation did not advance the dependent step. Independent work completed after a separate child failed.

The candidate is a tested PoC, not an approved production implementation. These observations do not cover every failure, concurrency or distributed-worker scenario. See [repeat status evidence](evidence/2026-12-31-dagu-final/repeat-statuses/report.json), [nested retry](evidence/2026-12-31-dagu-final/guarded-nested/report.json) and [late resume](evidence/2026-12-31-dagu-final/late-resume/report.json).

### Detached review and duplicate launches

These are historical probes of an earlier candidate. The selected design holds human review and decisions in the application and does not launch a Dagu review run. The new boundary and the single-instance rule remain to be tested.

A native enqueued review waited while independent parent work continued. Synthetic approve, reject and push-back operations produced the observed Dagu states. A crash after saving a request but before enqueue was recoverable in the fixture; after enqueue but before correlation, retrying the *same* parent run reused its stored output and left one review run.

Two different parent runs enqueuing the same request produced two waiting review runs. Separately, `dagu enqueue --run-id` rejected a second use of an explicit run ID and preserved the original waiting run, including when the second request had different parameters. This is a promising primitive, not a complete reconciliation protocol: an existing run must be matched to the exact candidate and base, and crash/concurrency behavior must be tested. See [duplicate enqueue evidence](evidence/2026-12-31-dagu-final/enqueue-duplicate/report.json) and [explicit-ID evidence](evidence/2026-12-31-dagu-final/enqueue-id/report.json).

In eight subsequent two-process CLI races, one enqueue succeeded and one was rejected, leaving one queued run with the winner's parameters. A synthetic local fixture recovered from exits before enqueue and after enqueue before correlation using a replacement process, and rejected existing runs with a different candidate, revision or base. These tests are not concurrent Dagu parent runs and do not establish protected persistence. The fixture also demonstrated a failure: a superseded request was still enqueued before its correlation was refused. The reconciliation approach is now superseded by the agreed single-active-instance rule; that rule remains to be designed and tested. See [race evidence](evidence/2026-12-31-dagu-reconciliation/race.json), [recovery evidence](evidence/2026-12-31-dagu-reconciliation/recovery.json), and [remaining work](NEXT-POC.md).

### Retry, publication and fencing

For the agreed single-instance rule, two direct Dagu starts with different run IDs and the same synthetic work-item ID overlapped. A direct start also executed while a separate synthetic application marker recorded a pending human review; no integration with that marker was configured. A global one-slot Dagu queue serialized two queued runs, but a direct start overlapped one of them. A fresh run started after a deliberately failed run had ended. See [direct evidence](evidence/2026-12-31-dagu-single-instance/direct.json) and [queue evidence](evidence/2026-12-31-dagu-single-instance/queue.json). These probes do not settle the admission design, termination, crashes or distributed behavior.

Dagu 2.32.1 reported an individual run's state by DAG name and run ID; labelled history found running and queued root jobs by item label. Labels were lowercased: `Q1` and `q1` matched the same label, while `Q10` was distinct. History has default time/result limits; a missing result is not an unconditional proof of no work. Timeout and ordinary failure both reported `failed` at run level, with timeout detail in the step error. Application-held review is separate state. See [status lookup evidence](evidence/2026-12-31-dagu-single-instance/item-status.json).

The child-workflow test found that labelled history did not return the running child even with a static matching label. The recursive CLI display showed it, and status by root plus child ID returned its state. A read-only local API listed child IDs, parameters and status under a known root, also through one intermediate child, before and after completion. See [child CLI evidence](evidence/2026-12-31-dagu-single-instance/child-cli.json) and [child API evidence](evidence/2026-12-31-dagu-single-instance/child-api.json).

A subsequent two-item repeated-child probe found the earlier successful item and the current running item through the API. After a child failed and the root was explicitly retried, a new child ID appeared as running then succeeded. The current child list no longer included the earlier failed child after retry, but querying its retained ID returned its failed details. This is not a global item search or a test of abrupt controller crash, distributed workers or application recovery. See [repeat/retry evidence](evidence/2027-01-01-dagu-repeat-child-status/report.json).

For automatic wake-up, a local authenticated webhook and a one-slot Dagu queue processed synthetic work added while the controller was asleep, starting, running and transitioning to sleep without overlapping controller runs. A duplicate explicit run ID was rejected. A simulated pre-delivery connection failure left work ready and the test harness retried successfully. Separately, a Dagu run entered `waiting` on a held step and resumed the same run on release; release while the hold was set but the run was still running also worked. See [webhook evidence](evidence/2027-01-01-dagu-wake/webhook.json) and [hold/release evidence](evidence/2027-01-01-dagu-wake/hold.json). These are alternative probes, not a selected binding or proof of complete application recovery or a real human decision. The webhook fixture queued a successor during the old run's stopping transition; the global queue prevented overlap, but direct starts can bypass that queue.

A follow-up proxy deliberately dropped the response after Dagu accepted a webhook with a known run ID. The queued run remained visible after a graceful Dagu server restart; retrying the same ID returned 409, and the scheduler restart ran it once. The result is limited to accepted Dagu work and graceful local service restarts, not sudden crashes, power loss or a decision persisted only in the application. See [wake recovery evidence](evidence/2027-01-01-dagu-wake-recovery/report.json).

A synthetic single-writer fixture recovered one receipt after process exits at intent, pointer, index and receipt phases, with one simulated model invocation. Stale input was routed to a new attempt. Dagu cancellation and a separate epoch-fencing fixture were also exercised.

These are boundary probes, not proof of a protected production ledger, concurrent-writer correctness, real power-loss durability or integrated cancellation/fencing. The application remains responsible for business authority, idempotency and durable state.

### Codex runtime and access boundaries

At the user's direction, the PoC tested Codex as a subscription-backed alternative to the specification's Claude-specific runtime. Both a thin `codex exec` adapter and Dagu `harness.run` returned structured synthetic results. Separate adapter sessions and available usage were recorded. This does not establish Claude behavior, native skill isolation, real quota handling or the product's final runtime choice.

A Dagu VM hid a synthetic host-only file and refused an unlisted network connection. After a separate sandbox sign-in, Dagu 2.32.1 ran one structured Codex task inside the VM. Its trace reported Codex CLI 0.180.0, `gpt-6.1-terra`, `read-only` mode and 2,564 tokens used; this differs from the earlier host CLI version. See [sanitized evidence](evidence/2027-01-01-codex-sandbox/report.json). Dagu's sign-in help says the sandbox credential is accessible to agents and other programs of that sandbox while the command runs; this is not credential isolation from the agent.

Dagu Community denied anonymous access but refused creation of a viewer role without a license; `agent.run` rejected Codex without a model connection. The host Codex login and VM sign-in are separate. One synthetic task does not prove complete access isolation, actual quota handling, Claude behavior or production authorization. Human identity and authority remain application design and validation work.

## Evidence and reproduction

[DAGU-FINDINGS.md](DAGU-FINDINGS.md) maps each tested question to its observation and limits. [README.md](README.md) lists the individual commands. Evidence records exact commands, run IDs and outcomes where available. POC-09 learning replay remains deferred by the specification.

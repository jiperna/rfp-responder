# Remaining focused Dagu PoCs

Status applies to the PoC, not the product. Use synthetic data and retain commands, versions, run IDs and actual versus expected outcomes. Do not treat synthetic decisions as human authorization.

## 1. Duplicate review launch and reconciliation — IN PROGRESS

**Already observed:** two parent runs can create two native `dag.enqueue` review runs for the same request. Same-parent retry preserved one run; the standalone `dagu enqueue --run-id` CLI rejected duplicate IDs and retained the original waiting run. See [assessment](DAGU-ASSESSMENT.md#detached-review-and-duplicate-launches).

**Candidate to test:** use a stable Dagu run ID tied to an exact persisted approval request and candidate/base. On an existing-ID response, inspect the existing run and its exact binding before correlating it. This is a PoC candidate, not an agreed product integration or a business approval.

- [ ] Verify two concurrent launches with the same exact request leave one Dagu run and one correlated request.
- [ ] Inject process exit before enqueue and after Dagu accepts enqueue but before correlation; recover from a different parent run without a duplicate.
- [ ] Refuse an existing ID bound to a different candidate, revision or base; do not treat an ID collision alone as success.
- [ ] Refuse stale/superseded candidates and duplicate effective decisions, including after a review becomes terminal.
- [ ] Record any unsupported Dagu interface, ambiguous outcome or remaining atomicity gap and identify whether an explicit design decision is needed.

## 2. Human authority and agent isolation — PENDING

**Already observed:** a Dagu VM excluded a synthetic host-only file and denied an unlisted network destination. A Community server denied anonymous access but refused a viewer role without a license. The separate Dagu sandbox Codex sign-in has not yet been observed.

- [ ] Agree the pilot authority path: trusted single operator with externally enforced agent isolation, or licensed Dagu roles and the required identity model.
- [ ] Complete the separate sandbox Codex sign-in without sharing credentials, then test the subscription-backed agent in the isolated Dagu VM.
- [ ] Verify the agent cannot reach Dagu approval controls or mutate authoritative documents/ledger, while an attributable human can inspect and decide the exact candidate.
- [ ] Exercise stale and duplicate human decisions and verify that denial is enforced outside prompts.
- [ ] Record the actual Dagu version, license/role behavior, sandbox settings, credential exposure, limitations and any unresolved architecture choice.

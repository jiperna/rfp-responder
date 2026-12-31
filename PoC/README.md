# Dagu Phase 0 PoC — work in progress

This folder starts the orchestration PoC specified in §17 of the RFP specification. It is not the MVP, a production workflow, or evidence that the full PoC has passed. All fixture data is synthetic.

## Run the nested-loop probe

Requires Python 3 and the official Dagu **2.32.1** executable. Dagu needs permission to open a local Unix control socket. Run from any directory:

```sh
python3 PoC/run.py --dagu /path/to/dagu
```

The runner creates a separate `.runs/<id>` directory, including an isolated Dagu home, fixture, captured logs and machine-readable assertions. It executes the actual Dagu binary; it does not call Claude or an external service. Each run takes around 10–20 seconds. `.runs` is ignored by Git. To store evidence elsewhere use `--runs-dir /path/to/evidence`.

The controller repeats a Dagu child that re-queries current readiness. A scope child repeats another child that processes one member. Scope B introduces a change that reopens the already processed A and changes the not-yet-worked C already in the FIFO. Assertions require FIFO selection, C processed at its new generation, fresh child run IDs and one acknowledgement per generation. Empty terminates this probe only; it is not an assertion that the bid is complete.

## Coverage and limitations

| Specification | Status |
| --- | --- |
| POC-02 | Partial: the single reopening/nested-loop probe above. `python3 PoC/run_resume.py --dagu /path/to/dagu` observes one child parameter surviving a synthetic approval and resume. Other resume and nested transport cases remain untested. |
| POC-01 | Partial: `python3 PoC/run_wire.py --dagu /path/to/dagu` tests one typed handoff and malformed request through Dagu; `python3 -m unittest discover -s PoC/tests` tests additional malformed results. A child run also binds and checks actual root, child and attempt IDs. Full per-operation schemas and all failure paths remain untested. |
| POC-03 | Partial: `dags/exhaustion.yaml` was run with Dagu 2.32.1 and failed at the limit, preventing its dependent step. `python3 PoC/run_routes.py --dagu /path/to/dagu` also tests one branch per readiness enum and unknown-route refusal. Branches are markers; local tests distinguish hard milestone cycles from acyclic cross-section prerequisites and feedback back-edges. Integrated convergence remains untested. |
| POC-05 | Partial: `python3 PoC/run_queue.py --dagu /path/to/dagu` observes a real queued native approval waiting while its parent completes independent work. The separate review probe tests synthetic candidate/decision correlation; actual identity enforcement, integrated queue recovery and persistence remain untested. |
| POC-06 | Partial: `python3 PoC/run_review.py --dagu /path/to/dagu` observes approve, reject and push-back in actual Dagu. It starts an isolated **unauthenticated loopback-only** test server and uses synthetic decisions; Synthetic candidate, run and decision records are correlated; authenticated human attribution, protected storage and crash reconciliation remain untested. |
| POC-07 | Partial: `python3 PoC/run_retry.py --dagu /path/to/dagu` observes Dagu retry after a synthetic process exit following index update, with one simulated model call and one receipt. Other failure, stale-input, timeout and correction paths remain. |
| POC-08 | Partial: local unit tests exercise duplicate admission, replacement fence and terminal no-bid. `python3 PoC/run_fence.py --dagu /path/to/dagu` observes real cancellation and a new run alongside a separate synthetic epoch fence. Integrated admission, concurrent access and upstream staleness remain untested. |
| POC-14 | Partial: single-writer candidate ledger tests recovery from four injected interruption points, index rebuild, corrupted/mixed data rejection and a quiescent copy. It does not test concurrent writers, actual power loss, approval preservation or uncertain restore. |
| POC-04 | Partial: `python3 PoC/run_context.py --dagu /path/to/dagu` runs synthetic ordered ingestion, synthesis, adversarial check, simulated review and baseline reuse. Unit tests cover missing links, budget, unclassified retention and changed evidence. Actual human gate, per-fragment iteration, durable cache, impact re-entry and foundation-consumer flow remain. |
| POC-12 | Partial: local synthetic tests cover unique work-package arithmetic, conditional-only versus accepted-bound candidate eligibility, direct impact selection and synthetic no-bid authority checks. `python3 PoC/run_reentry.py --dagu /path/to/dagu` observes explicit re-entry of the same synthetic worklist after an amendment. `python3 PoC/run_amendment.py --dagu /path/to/dagu` also exercises synthetic scenario recalculation, work-package revision lineage, conditional eligibility and narrative activation after publication. Real human/client authority and a protected integrated writer remain untested. |
| POC-13 | Partial: `python3 PoC/package_review.py show --package PoC/fixtures/review/package.json` renders the synthetic package; `submit` with the supplied partial bundle produces a non-authoritative review result. Unit tests cover exact refs, partial dispositions and stale dependent acceptance. Authenticated human review, gate link, permissions and integration with shared operations remain untested. |
| POC-10 | **Codex alternative, partial:** per the user’s direction, `python3 PoC/run_codex.py --dagu /path/to/dagu --codex /path/to/codex` tests two fresh synthetic sessions through the thin adapter, and `python3 PoC/run_codex_harness.py --dagu /path/to/dagu --codex /path/to/codex` tests the native harness. Both consume the signed-in ChatGPT/Codex allowance. Pinned observed CLI: 0.164.0-alpha.11.1; model requested: gpt-6.1-terra. Claude-specific checks remain NOT RUN. Two distinct synthetic guidance files are explicitly inlined and hashed; native skill loading is not tested. Host read isolation, actual model identification in the adapter and real quota behavior remain unverified. Simulated CLI failure and timeout are covered by unit tests. This PoC choice does not change the product specification. |
| POC-11 | NOT RUN / not implemented. |
| POC-09 | Deferred by the specification. |

The wire probe has its own validated synthetic envelopes; the loop fixture does not yet use them. The candidate ledger is single-writer test code, not a protected or production durability guarantee. Human business decisions and recovery under concurrent writers are not implemented. It is intentionally single-operator and must not be used for real RFP data. A passing probe is not a pass for POC-02 as a whole. In particular, failures within repeated children and fail-closed routing still need dedicated fault tests.

Dagu's captured child JSON (`output: MEMBER`, then `${MEMBER.outputValues.done}`) stopped the repeat in the observed run. A first experiment using `${steps.member.outputs.done}` did not stop it and caused duplicate fixture acknowledgements; this is a local observation, not a general claim about the API. The final probe asserts against duplicate acknowledgements.

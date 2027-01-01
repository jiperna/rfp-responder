# Specification review tracker — v0.30

**Baseline:** [specification v0.30](../specifications/RFP-Responder-Specification.md), [LLD v0.17](../specifications/RFP-Responder-LLD.md), [architecture v0.13](../specifications/RFP-Responder-Architecture.md).  
**Current documents:** specification v0.32, LLD v0.19 and architecture v0.15 after R01–R02. The review baseline above remains historical.  
**Purpose:** Track the findings from the cross-document review and resolve them one at a time.  
**Working rule:** Discuss and agree each unresolved design decision before changing the specifications or implementation. An item closes only when its agreed outcome has been propagated to the relevant documents and any agreed verification is recorded. Runtime validation is not requested now.

**Status key:** Open = not yet agreed or completed; Agreed = design agreed, document updates outstanding; Resolved = agreed change and applicable verification complete; Later validation = requires work outside the current specification discussion.

| ID | Finding | Type | Status |
|---|---|---|---|
| R01 | Route WP discoveries from AI-08 back to AI-05 | Design/flow | Resolved |
| R02 | Prepare and approve bounding assumptions before AI-08 | Design/flow | Resolved |
| R03 | Align the AI-07 and human baseline-review guard | Document inconsistency | Resolved |
| R04 | Reopen completed scopes for scope-level feedback | State/flow consistency | Resolved |
| R05 | Define when AI-15 intake corrections are rechecked | Design/flow | Resolved |
| R06 | Define readiness for delivery and commercial scenarios | Design/flow | Resolved |
| R07 | Complete executable task, data and operation contracts | Implementation readiness | Open |
| R08 | Assess MVP workload and technical complexity | MVP scope/validation | Open |
| R09 | Adapt scenarios and tests to the current specification | Test coverage | Open |
| R10 | Verify runtime, reviews and semantic performance | Runtime/semantic validation | Later validation |
| R11 | Preserve per-artifact AI context and review accumulated feedback for consistency | Context/feedback flow | Open |
| R12 | Define and track when the initial question-answering loop can start | Initial flow/readiness | Resolved |
| R13 | Review specification consistency after introducing question tiers and manual handoff | Cross-document consistency | Open |
| R14 | Define item identity and single-instance admission | Design/flow | Open |
| R15 | Define human decision authority and agent access | Design/security | Open |
| R16 | Define failed-instance and uncertain-stop recovery | Design/recovery | Open |

## Findings

### R01 — WP discoveries and AI-05

**Issue:** AI-08 may propose WP changes, while the agreed flow sends relevant solution/WP discoveries back to AI-05. The documents do not clearly state when AI-05 must reconsider a proposed WP change and whether any change may instead be reviewed and published directly. Inconsistent handling could weaken the solution-led, canonical WP model.

**Agreed and propagated:** AI-08 reports a significant WP/solution issue as a finding and does not produce a WP candidate or new/incremental WP estimate. A human must authorise the rethink before AI-05 (and AI-04 first if design must change) is invoked. AI-05 is the sole agentic WP author; the resulting WP candidate requires separate human approval. AI-11 is advisory and follows the same human-authorised rethink path. Normal answer formatting and reuse of unchanged WPs do not trigger the rethink gate. Human owners retain existing review, editing and approval authority.

**Verification:** Specification, LLD and architecture updated; WA-01–05 added as written acceptance cases. The 40 existing reference tests pass, the illustrative AI-08 JSON parses without WP candidates, and the flow diagram has no undefined nodes. These checks do not execute the new acceptance cases or prove the human/AI workflow; adapting scenario tests and runtime validation remain under R09/R10.

**References:** [Feedback-driven AI-05 reconsideration](../specifications/RFP-Responder-Specification.md#513-context-affinity-partitioning-and-tag-formation-normative-mvp), [AI-08 candidate shape](../specifications/RFP-Responder-LLD.md#521-answerresult-and-wrapper).

### R02 — Bounding assumptions before answering

**Issue:** For ordinary details absent from the RFP, the intended route is to propose an assumption that bounds the WP and have the relevant context and assumption reviewed before AI-08 relies on it. The documents do not explicitly identify who proposes a missing assumption at that point, how its approval is passed to the answer task, or what happens while it remains pending. AI-08 must still be able to flag or propose assumptions when a later question reveals a new need.

**Agreed and propagated:** AI-05 proposes material WP-bound assumptions with the WP basis; the owner approves the exact revision for the relevant scope/purpose. AI-06 prepares context, AI-07 challenges it and a human reviews it; context review is not itself assumption approval. AI-08 receives applicable current internally approved solution, WP and assumption revisions with exact authority refs. A required pending, rejected, stale or incompatible basis blocks the affected answer; client acceptance is a separate matter. A later-discovered need becomes feedback through the R01 human-authorised rethink path. An explicitly approved delivery-time unknown may remain unknown without an invented bound.

**Verification:** Specification, LLD and architecture updated; AB-01–05 added as written acceptance cases. All 40 existing reference tests pass and the illustrative AI-08 payload parses. These checks do not execute the new approval handoff; adapting scenario tests and runtime validation remain under R09/R10.

**References:** [Context review](../specifications/RFP-Responder-Specification.md#66-lightweight-semantic-check), [Assumption and WP basis](../specifications/RFP-Responder-LLD.md#522-assumption-and-wp-candidate-basis).

### R03 — AI-07 baseline review guard

**Issue:** The agreed rule requires AI-07 adversarial review followed by human review for a new or changed section baseline. The LLD state-transition table still describes a “human/triggered check,” which could be implemented as either review being sufficient.

**Agreed and propagated:** The LLD state guard now explicitly requires AI-07 adversarial review followed by human review for a new or changed baseline, with exact-verdict reuse as specified in §4.3. An ordinary question using a current reviewed baseline does not trigger another check by default.

**Verification:** Compared the revised guard with the detailed LLD routing in §4.3 and the normative specification; this is a wording correction to the existing flow, not runtime verification.

**References:** [Normative AI-07 review](../specifications/RFP-Responder-Specification.md#66-lightweight-semantic-check), [LLD state dimensions](../specifications/RFP-Responder-LLD.md#61-independent-state-dimensions).

### R04 — Scope-level feedback and worklist membership

**Issue:** Material feedback may reopen a scope before any approved input revision changes. The LLD counts an unresolved finding in its worklist predicate; the specification's corresponding “if and only if” list does not explicitly include a scope-level finding. A finding against an otherwise completed section could therefore be missed by an implementation following the narrower rule.

**Agreed and propagated:** A pending material scope-level finding reopens an active scope on the existing worklist without itself changing approved inputs or incrementing its generation. An evidence-backed no-effect or rejected disposition closes it without unnecessary rewriting; an authorised, effective material correction increments the affected generation and triggers targeted reconsideration. Findings arriving during a pass must be assessed or remain pending.

**Verification:** The specification's membership and drain rules now explicitly cover pending scope findings, consistent with the LLD's existing convergence contract. Runtime behavior remains to be validated under R09/R10.

**References:** [Specification convergence contract](../specifications/RFP-Responder-Specification.md#94-single-scope-worklist-and-convergence-contract-normative-mvp), [LLD convergence](../specifications/RFP-Responder-LLD.md#62-processing-scope-convergence).

### R05 — Rechecking AI-15 intake corrections

**Issue:** AI-15 reviews original batches, and findings route back to AI-01 or AI-02. The documents do not clearly specify when a corrected extraction/classification requires another AI-15 check, when human disposition suffices, and how the review binds to the corrected revision.

**Agreed and propagated:** Serious or critical AI-15 findings route as feedback to AI-01/02 and trigger another independent AI-15 review of the full affected bounded batch and revised candidate. AI-01 receives its prior output, exact source, findings/evidence and relevant current context. Repeat until only minor findings remain; the human dispositions remaining findings and approves the exact candidate. Uncertain severity or persistent/oscillating findings escalate, with no silent downgrade or endless loop. Reviews bind exact source/candidate revisions.

**Verification:** Specification, LLD and architecture aligned; IR-05–07 added as written acceptance cases. Semantic severity judgments and runtime looping remain unvalidated under R09/R10.

**References:** [Adversarial intake review](../specifications/RFP-Responder-Specification.md#511-source-conversion-and-semantic-interpretation-contract), [AI-15 LLD](../specifications/RFP-Responder-LLD.md#32-classification).

### R06 — Scenario readiness

**Issue:** Delivery and costing must proceed once relevant upstream work is ready, without waiting for a narrative that depends on the scenario itself. The documents do not give a sufficiently concrete rule for which questions, WPs and decisions must be settled for a particular scenario, or which unresolved work can remain outside it.

**Agreed and propagated:** Classify in-scope question parts by actual dependency: Tier 1 shapes solution/WPs/effort and must be current and reviewed before delivery planning; Tier 2 needs a subsequent schedule, milestones or price and can remain pending in the same section until its specific prerequisites are ready. Current authorised solution/WP/assumption basis and scenario-specific inputs are also required; unresolved inputs yield explicit conditional/partial results where authorised. Later findings use existing human-controlled feedback and selective replan. Credential/capability-only questions are a traceable manual handoff outside the responder, without an AI answer or responder completion gate.

**Verification:** Specification, LLD and architecture aligned; QT-01–06 added as written acceptance cases, including mixed-tier sections and manual handoff. Runtime and scenario-test coverage remain under R09/R10.

**References:** [Business lifecycle](../specifications/RFP-Responder-Specification.md#52-iterative-business-lifecycle-and-readiness-gates), [Canonical operation inventory](../specifications/RFP-Responder-Specification.md#131-canonical-orchestration-sequence-normative-mvp).

### R07 — Executable contracts and configuration

**Issue:** The task catalogue and LLD describe responsibilities, but most concrete prompts, model profiles, input/output schemas, per-operation schemas, routing rules and runtime bindings are still to be produced. AI-08 has an illustrative starter rather than a complete executable contract; AI-15 and the other tasks also need specific bindings and checks.

**Discuss/close:** After resolving the relevant design questions, agree the minimum contract artifacts required to begin implementation and establish their ownership and acceptance evidence. Avoid treating illustrative YAML/JSON as a working schema.

**Reference:** [Open engineering decisions](../specifications/RFP-Responder-LLD.md#11-open-engineering-decisions--deliverables).

### R08 — MVP workload and complexity

**Issue:** The logical task count does not itself establish overengineering. However, the current MVP calls for source-batch review, section-context synthesis and adversarial/human review, and human review of each answer package. Its Dagu, Git, ledger and approval boundaries also add engineering work. Actual token consumption, reviewer effort and runtime complexity have not been measured.

**Human-workload decision:** Human review is essential given accountability for commercially and reputationally consequential output. AI-09 independently reviews each AI-08 answer before human review; serious answer-only findings trigger automatic AI-08 correction and AI-09 re-review, while the same serious finding on the second review escalates to the human. Lesser findings go to the human; material solution/WP rethink still requires prior human authority. This aims to reduce avoidable human correction without claiming an AI review guarantees the best answer or completeness. Model-call cost and the remaining technical-complexity assessment are still open; actual measurements belong to later validation.

**Discuss/close:** Agree how to evaluate whether these controls are proportionate to representative bids and the token budget, while preserving required authority and review. Measurements are future validation; no claim of savings or excessive cost is established yet.

**References:** [Intake review](../specifications/RFP-Responder-Specification.md#511-source-conversion-and-semantic-interpretation-contract), [Human package review](../specifications/RFP-Responder-Specification.md#721-complete-human-review-and-component-dispositions-normative-mvp), [Publication architecture](../specifications/RFP-Responder-Architecture.md#41-storage-responsibility-and-consistency).

### R09 — Scenario and test coverage

**Issue:** Some scenario estimates contain numbers without the roles, dimensions and assumption bounds the current specification requires. Existing reference checks do not establish end-to-end AI discovery/routing, semantic coverage, real approvals or the new AI-15/AI-07/order contracts. The historical replay targets an earlier specification.

**Discuss/close:** Agree and make the necessary test/fixture changes using realistic RFP shapes and independently supplied expected outcomes. Preserve the TDD-like purpose: expose specification gaps rather than merely assert the implementation. Report reference tests separately from live semantic/runtime evidence.

**Progress:** Adapted all seven existing RFP shapes with independently supplied readiness snapshots, manual-only credential handling, synthetic role/dimension/bound bases and focused review/rethink/feedback checks. Added a multi-stage third-interface variation through the planning gate and timeline. These are deterministic reference probes using supplied annotations and decisions: they do not execute the agents, prove source interpretation, validate estimate realism or test Dagu. R09 remains open for remaining executable scenario coverage and semantic/runtime work tracked separately under R10.

**Evidence at review:** 40 current reference tests passed; the historical v0.14 replay reported 25 reference-probe passes, 2 existing-script passes and 14 groups not run. No AI or Dagu execution was performed.

**References:** [Scenario fixtures](../fixtures/wp_rfp_scenarios.json), [current reference tests](../tests/test_wp_specification_replay.py), [historical replay](../specifications/RFP-Acceptance-Replay.py).

### R10 — Runtime and semantic validation

**Issue:** The proposed Dagu orchestration, runtime integration, human approvals, publication/recovery protocol and actual agent review quality remain unverified. Reference simulations and document consistency cannot prove them.

**Later validation:** When the user authorises implementation or a PoC, agree the smallest representative checks for the chosen runtime, approval boundaries, failure/recovery paths and AI review quality. Preserve existing approval and no-coding preferences until then.

**References:** [Architecture validation](../specifications/RFP-Responder-Architecture.md#10-implementation-and-validation), [LLD runtime gates](../specifications/RFP-Responder-LLD.md#101-phase-0-hard-gates).

### R11 — Per-artifact context history and consistency across feedback rounds

**Issue:** For each AI-produced or revised artifact, such as a WP, retain a reviewable history of the context actually supplied to the responsible AI step for each relevant invocation and revision. Multiple feedback rounds must build on the correct current artifact and the effects of earlier decisions; a later round must not silently recreate the artifact from an older base or lose accepted changes. Context extended with feedback must also be checked for inconsistencies, including contradictions between new information, prior decisions and the current artifact.

**Already specified:** Execution manifests and feedback records capture selected context, task/configuration bindings, additional observed reads and exact target/base references; feedback is supplied to existing task contracts. AI-07 reviews new or changed section baselines. These provisions do not yet establish a complete, explicitly worked per-artifact history and consistency-review rule for every agentic task and successive feedback round.

**Related stage decision agreed and propagated:** A potentially material finding that may require earlier-stage reconsideration pauses execution and ordinary review submissions across the current stage pending human disposition. Rejection/no rethink permits resumption; an authorised rethink invalidates old-basis in-progress reviews, preserves drafts/history and fences late work until the earlier basis is resolved and each item is reassessed. AI execution and publication remain sequential; multiple human reviews may be pending outside a pause. This does not resolve the per-artifact context-history and consistency-review questions below, so R11 remains open.

**Discuss/close:** Agree the minimum way to associate each artifact revision and candidate with its producing invocation(s), actual context/evidence and relevant feedback/decisions, including shared invocations, rejected/superseded candidates and later reads. Define how a subsequent round selects the current authorised basis while preserving earlier decisions and their provenance; distinguish accepted changes from pending, rejected or superseded feedback. Decide what consistency review is required when feedback extends context, which existing step or reviewer performs it, when human disposition is required, and how conflicting or stale information blocks or routes work. Keep selection bounded for the MVP: preserve inspectable history without automatically re-sending the entire conversation or every historical feedback item. Include a multi-round case with a contradictory later finding in the relevant specification and tests once agreed.

**References:** [Feedback as task context](../specifications/RFP-Responder-Specification.md#63-canonical-agentic-task-catalogue-and-context-contracts-normative-mvp), [Context lineage and measurement](../specifications/RFP-Responder-Specification.md#67-cache-lineage-and-token-measurement), [LLD context artifacts](../specifications/RFP-Responder-LLD.md#41-three-artifacts-not-three-ai-calls).

### R12 — When the initial question-answering loop starts

**Issue:** For the MVP, the proposed intent is to begin the repeated AI-08 question-answering loop only after the solution design and the entire initial set of WPs have received at least a first pass. The tracker needs to establish how that milestone is recorded and how the normal feedback loops operate afterwards.

**Already specified:** AI-04 proposes the initial solution; AI-05 plans against the complete identified requirement inventory, using reconciled batches when necessary. The initial solution/plan review and AI-03/human disposition precede ordinary question processing. The remaining question is whether these existing records and gates unambiguously demonstrate that the first WP pass is complete, especially when a requirement has an explicit gap or a WP has unknown effort.

**Agreed and propagated:** Ordinary Tier 1 AI-08 begins after the initial solution and reconciled first-pass WP set/complete identified inventory coverage have been reviewed at OP-2.5 and OP-2.7 permits continuation. Existing plan, coverage, approval and disposition refs record readiness; first pass can include expressly authorised unknowns and does not require final estimates. Later human-authorised feedback selectively revises affected inputs and units rather than restarting the first pass. Manual-only credential/capability questions are handed off; no work is invented for staff augmentation.

**Verification:** Specification, LLD and architecture aligned; QT-01 and QT-04–05 specify the first-pass, feedback and handoff cases. Runtime validation remains under R09/R10.

**References:** [Initial WP planning](../specifications/RFP-Responder-Specification.md#513-context-affinity-partitioning-and-tag-formation-normative-mvp), [Business lifecycle](../specifications/RFP-Responder-Specification.md#52-iterative-business-lifecycle-and-readiness-gates), [Canonical operations](../specifications/RFP-Responder-Specification.md#131-canonical-orchestration-sequence-normative-mvp).

### R13 — Consistency review of question tiers and manual handoff

**Issue:** The addition of Tier 1 and Tier 2 questions and the manual-only credentials/capability handoff changes readiness, coverage, feedback, export and completion semantics throughout the specification set. Targeted updates do not establish that every existing flow, diagram, contract, example and acceptance criterion remains consistent.

**Discuss/close:** Review the specification, LLD and architecture together for contradictions and omissions, including mixed-tier sections and questions, first-pass and delivery/costing gates, feedback and scenario re-entry, manual-only tracking and export, human approvals, no-bid/partial outcomes, MVP scope and existing examples/tests. Record and discuss findings before proposing changes; do not assume the written QT cases constitute executable verification. Coordinate any test updates with R09.

**Findings to discuss:**

1. **Manual handoff versus export gate — resolved:** The final checklist now applies requirement coverage and compliance checks to in-scope work. Manual-only items are listed for someone to complete afterwards; they do not block the responder's export.
2. **Manual-only RFP — closed as outside responder scope:** Manual items are for someone to complete afterwards. Do not design an additional responder workflow for them.
3. **AI-09 review wording — resolved:** The catalogue and general human-equivalent wording now state that AI-09 must review every AI-08 answer. Authorised human equivalents remain available for other reviews where specified; human answer review remains separately required.
4. **Boundary-pause membership — resolved:** One application-owned active-boundary pointer and per-item boundary/purpose and workflow disposition select eligible work from the existing worklist. Shared context operations belong to the requesting work's boundary; a shared artifact may be reused later when current. An authorised backward transition cancels queued work, safely stops/discards active work, invalidates in-progress reviews and marks all finished work in the boundary being left for re-review. Human drafts and history are preserved; Dagu remains the single execution engine. Written ST-13–18 cover the agreed contract; runtime verification remains open.

These are specification findings, not claims of runtime failures. The complete R13 cross-document review remains outstanding.

**References:** [Question tiers and handoff](../specifications/RFP-Responder-Specification.md#52-iterative-business-lifecycle-and-readiness-gates), [LLD convergence](../specifications/RFP-Responder-LLD.md#62-processing-scope-convergence), [Execution architecture](../specifications/RFP-Responder-Architecture.md#5-execution-architecture).

### R14 — Item identity and single-instance admission

**Issue:** Distinguish the work item (such as a section, question or WP), its stages, attempts and human-review requests sufficiently to trace work and prevent overlapping execution for the same item. The MVP uses a single-threaded sequential application and Dagu orchestrator; the existing rule says a pending human review keeps that item unavailable. The exact identifier hierarchy, admission and release rules, and how application readiness is combined with Dagu status are not yet agreed. Preserve the dependency that section context is reviewed before dependent questions; do not assume future question parallelism or prescribe a distributed lock.

**Discuss/close:** Agree the minimum identities and the level to which the rule applies, the application and Dagu responsibilities, all permitted launch and retry paths, behavior during stage-wide pauses, and how to handle unknown Dagu status without confusing an empty ready set with completion. Consider the observed Dagu label case folding and query limits and ensure any exact item/candidate/base binding is unambiguous. Then propagate the agreed decisions and validate them, including simultaneous admission attempts as applicable to the chosen execution model, normal completion, failure, review, cancellation and timeout. Historical status and queue observations remain in the [Dagu assessment](../PoC/DAGU-ASSESSMENT.md).

### R15 — Human decision authority and agent access

**Issue:** Human review and decisions are application-owned, while Dagu executes eligible work and re-queries readiness. The pilot's human identity and authorisation implementation, enforcement of the boundary against agents, and exact candidate/base decision and publication behavior remain to be designed and verified. Licensed Dagu roles are not the chosen human decision path.

**Discuss/close:** Define the pilot's attributable human authority, protect decision and execution credentials, authoritative documents and operational ledger from agents, and ensure the authorised reviewer can inspect and decide the exact current candidate. Specify and validate stale, superseded and duplicate decisions, including after review reaches a terminal disposition, with enforcement outside prompts. Record deployment permissions, actual Dagu licence/role implications where relevant, credential exposure and limitations; do not treat a synthetic decision as human authority. Dagu sandbox runtime capability is tracked separately in [the PoC](../PoC/NEXT-POC.md).

### R16 — Failed instances and uncertain termination

**Issue:** A failed, interrupted, cancelled or timed-out instance may have partial effects or operations still in flight. A request to stop is not itself proof that the instance has stopped or is unable to make authoritative changes. The recovery and release strategy is not yet agreed.

**Discuss/close:** Define how partial effects and receipts are identified and recovered, when retry or replacement is permitted, and how to confirm termination or prevent an obsolete instance from making further authoritative changes. Consider interrupted state, detached processes and in-flight external operations; coordinate with R14 admission and R15 authority. Agree the design before implementation and verify representative failure, retry and recovery cases. Preserve the prior evidence that a superseded request could be queued before correlation was refused; a stale or duplicate result must not become an effective decision.

## Progress log

- 2026-12-30 — Tracker created from the v0.30 cross-document review. R10 reserved for later authorised validation.
- 2026-12-31 — R01 agreed and resolved in the specification, LLD and architecture; existing reference checks passed. Executable verification of the new ownership boundary remains in R09.
- 2026-12-31 — R11 added at the user’s request: per-artifact AI context history, cumulative feedback and consistency review. Design remains open.
- 2026-12-31 — R02 agreed and resolved in the specification, LLD and architecture; existing reference checks passed. AB-01–05 are written acceptance cases; executable coverage remains in R09. R12 added for discussion of the initial AI-08 loop-start condition.
- 2026-12-31 — R03 resolved: clarified the LLD baseline review state guard; existing detailed routing remains unchanged.
- 2026-12-31 — R04 resolved: aligned the specification's worklist membership and drain rules with scope-level feedback handling.
- 2026-12-31 — R05 resolved: specified full affected-batch intake correction/re-review, prior-output feedback context, human approval and escalation.
- 2026-12-31 — R06 and R12 resolved: added Tier 1 start and planning gates, Tier 2 dependencies and manual-only credential/capability handoff; QT-01–06 are written acceptance cases.
- 2026-12-31 — R13 added at the user's request: cross-document consistency review after introducing question tiers and the manual-only handoff.
- 2026-12-31 — R08 human-workload decision agreed: mandatory AI-09 answer review, automatic serious answer-only correction and escalation if the same issue persists. R08 remains open for model-call and technical-complexity assessment.
- 2026-12-31 — R09 reference probes updated for seven RFP shapes and the current tiers/review flow; initial specification questions recorded under R13. R09 and R13 remain open.
- 2026-12-31 — Related R11 decision recorded: stage-wide pause and review invalidation for a potential earlier-stage rethink, with drafts preserved and sequential AI execution. Per-artifact context history and consistency review remain open.
- 2026-12-31 — R13 focused pass identified manual handoff/export conflict, manual-only lifecycle, AI-09 wording and stage-pause membership ambiguity. Discussion and broader cross-document review remain open.
- 2026-12-31 — R13 manual-item findings closed: scope the export checklist to responder work; list manual items for later completion outside the responder, without an additional workflow.
- 2026-12-31 — R13 AI-09 wording aligned with mandatory independent review of AI-08 answers; authorised human equivalents remain for other permitted reviews.
- 2027-01-01 — R14–R16 added: moved application identifier/admission, human authority and failed-instance recovery questions from the Dagu PoC tracker. Design remains open and discussion-first.
- 2026-12-31 — R13 boundary membership decision recorded: single active-boundary pointer, item states and boundary-specific logical work pool; authorised rollback flushes that pool and marks all finished work in the boundary being left for re-review. Broader R13 review remains open.

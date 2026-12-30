from pathlib import Path
p=Path('RFP-Responder-Specification.md'); s=p.read_text()
def rep(a,b):
 global s
 assert s.count(a)==1,(a[:100],s.count(a))
 s=s.replace(a,b,1)
def before(a,b): rep(a,b+'\n\n'+a)
i=s.index('### 13.1 Workflows and control flow'); j=s.index('### 13.3 Claude Code runtime adapter',i)
s=s[:i]+'''### 13.1 Canonical orchestration sequence (normative MVP)

Three workflow families share one application and task runner: Generate = intake, plan, readiness loop, feasibility and final decision; Revise = ingest/approve changed inputs, index impacts, re-enter same loop from published state; Learn = feedback, AI-13, isolated evaluation/AI-14, human approval and controlled promotion. These are families, not a separate DAG or agent per operation. The business stages in §5.2 are descriptive; this inventory is the normative map from orchestration operation IDs to executor, task IDs (§6.3), prerequisite/inputs, artifact/control outputs and next transition. The shared agentic runner takes each AI task through context preparation, AI-07 or exact reusable validation, structured output checks and appropriate review. The rows below identify substantive calls, not all micro-steps; every AI invocation including validator, repair, reviewer and isolated replay is recorded with its triggering operation and task ID. A deterministic operation may contain several small commands; an authorised human equivalent may complete a semantic task with the same contract. No unregistered model invocation.

**Stage 1 — Intake and understanding**

| Op | Executor / purpose | Inputs / trigger | Outputs / next |
|---|---|---|---|
| OP-1.1 | Code: register and convert, not semantic parse | Source bytes/metadata, authority; initial or new source | Originals, readable representations, anchor/coverage map and conversion warnings; OP-1.2 or review missing material |
| OP-1.2 | AI-01: interpret/extract | Converted source batches, original views/anchors, mandate | Candidate requirements/facts, source structure, cross-refs, gaps; OP-1.3, targeted retry/clarify |
| OP-1.3 | Code: validate, publish permitted reviewed records, index | Extraction output, source coverage and owner corrections | Versioned records/coverage and index snapshot; OP-1.4 or block/repair |
| OP-1.4 | AI-02: profile | Source/requirements, existing profile, mandate, relevant seeds | Profile candidate and maturity/topic/evaluation/uncertainty refs; reviewed publication; OP-1.5 |
| OP-1.5 | AI-03: early commitment assessment | Profile, exact interacting terms, missing boundaries and mandate | Group/decision/clarification candidates and investigation options; OP-1.6 |
| OP-1.6 | Human + controlled publication: disposition | Intake/profile/assessment, conversion/extraction gaps | Approve continue/limited investigation, pause or no-bid (§5.8); OP-2.1 only if permitted; otherwise OP-X/terminal |

**Stage 2 — Initial solution and response planning (also re-entered on material change)**

| Op | Executor / purpose | Inputs / trigger | Outputs / next |
|---|---|---|---|
| OP-2.1 | AI-04: solution hypothesis/evolution | Profile, requirement/commitment groups, mandates, existing envelope and authorised changes | Candidate solution envelope, decisions, bounds, objectives; OP-2.2 or owner review |
| OP-2.2 | AI-05: response planning | Envelope, requirements, existing scope/unit/WP IDs, client output ordering | Candidate response sections/questions, prerequisites, coverage, provisional WPs; OP-2.3 |
| OP-2.3 | Code: stage register changes | Candidate response plan, existing register/index | Stable IDs, candidate scope/member map, typed proposed relationships and validation preview (no active change before applicable approval); OP-2.4 |
| OP-2.4 | Code: validate coverage and generation prerequisites | Candidate records/coverage, current snapshot | Coverage gaps, cycles, schema and identity validation; fix/review or OP-2.5 |
| OP-2.5 | Human + code: approve/publish plan | Exact validated envelope/plan diff and allowed uncertainty | Authorised snapshot, current index and active/dormant scope register; initial derived worklist available; OP-3.1 |

**Stage 3 — Single scope worklist and nested member loop**

| Op | Executor / purpose | Inputs / trigger | Outputs / next |
|---|---|---|---|
| OP-3.1 | Code: derive readiness, get next action | Published snapshot, opportunity disposition, generation prerequisites, scenario/activation fingerprints | Tagged readiness result (scope/derive/activate/blocked/empty/terminal); OP-3.2 if scope, OP-4.* if eligible scenario, activation then re-query, OP-5.* if all prerequisites, otherwise pause/terminal |
| OP-3.2 | Code: scope preparation | Selected scope ID/generation/base, relevant change refs | Frozen batch fingerprint, member map, previous reviews, candidate knowledge pool and deterministic dispositions; OP-3.3/3.4 |
| OP-3.3 | AI-06: initialise/reconsider where judgement needed | Scope prep, open changes, evidence/known coverage | Candidate scope metadata or affected-member dispositions; review/approve material change, otherwise OP-3.4; skip if code/human has fulfilled equivalent contract |
| OP-3.4 | Code: get next ready member/review | Current register and selected scope/pass, per-member prerequisites/dispositions | Unit ID/mode (initial/revise/review/summary), required generation/base or blocked/complete; OP-3.5a or yield/OP-3.6 |
| OP-3.5a | Code: resolve task and prepare context | Unit/mode, task ID AI-08 or AI-12, relevant snapshot, task catalogue | Resolved task binding, selected skills/model/recipe, context manifest; OP-3.5b |
| OP-3.5b | AI-07: validate context (or exact valid reuse) | Compact frozen context and applicable policy | Verdict/limited retrieval requests; code retrieval and bounded revalidation or pause/diagnostic route; OP-3.5c when valid |
| OP-3.5c | AI-08: answer/revise, or AI-12 for narrative unit | Validated binding/context, prior output if revise | Structured candidate content, refs, assumptions/effort/WP changes and findings; OP-3.5d |
| OP-3.5d | Code: structural validation | Candidate result, manifest, current base | Schema/ref/known conflict verdict; bounded repair same task or OP-3.5e |
| OP-3.5e | AI-09 or equivalent human: independent semantic review | Candidate, original sources, exact manifest, independent omission search as applicable | Review verdict/issues; material issues immediately reviewed, routine candidates may be batched at checkpoint before acceptance; OP-3.5f |
| OP-3.5f | Code + human where required: route, persist | Result, review/feedback, exact approvals for material changes | Permitted draft/accepted artifact bundle and member disposition, feedback, retry/clarification/replan decision; atomically publish and index; re-query OP-3.4, OP-2.1/2.2 if authorised material change, OP-X for other effective changes, optionally OP-L.* |
| OP-3.6 | AI-10 or equivalent code/human when sufficient: consolidate scope | Current scope outputs, coverage and unresolved findings | Compact scope summary, conflicts/overlap, candidate closure/changes; batch outstanding semantic reviews if required; OP-3.7 |
| OP-3.7 | Human where material: review checkpoint | Candidate scope/solution/WP/assumption/decision changes, feedback | Exact approvals or repair/pause; OP-3.8/OP-X or replan |
| OP-3.8 | Code: publish state/acknowledge generation | Member dispositions and approved changes, frozen/current inputs | Atomic scope state, reviewed *actual* generation only if complete, merge impacts and rebuild/verify index; yield blocked/incomplete scope without false closure; OP-3.1 |

If a member has review-only/no-effect disposition, execute only the required structural/semantic review (AI-06 or AI-09 where needed) and record actual inputs/evidence; no automatic main-model regeneration. A changed input mid-pass stays pending unless every applicable member has explicitly been reviewed against it. Early material findings can re-enter OP-1.4/1.5/2.1/2.2 without waiting for all scope members. Review/repair operations and AI-07 run through the same shared runner for every agentic purpose, not just OP-3.5. Candidate publication is not reviewed acceptance. Queue state is derived from the scope register, never a frozen list of section IDs.

**Stage 4 — Consolidation, calculation and feasibility (eligible upstream inputs; may occur before downstream scope drain)**

| Op | Executor / purpose | Inputs / trigger | Outputs / next |
|---|---|---|---|
| OP-4.1 | Code: identify consolidation/derivation candidates | Relevant upstream reviewed/dispositioned or authorised conditional input revisions; dependencies and fingerprint | Canonical WP/assumption duplicate candidates, derivation readiness/required approvals; OP-4.2 if semantic ambiguity or directly OP-4.3/4.4 |
| OP-4.2 | AI-11: reconcile WPs/assumptions where needed | Candidate overlaps, responsibilities and estimate bases | Proposed merge/split/adjustment and residual unknowns; OP-4.3 |
| OP-4.3 | Human + code: approve/publish material estimates/bounds | Exact candidate changes, current base | Reviewed canonical records and any invalidations; re-query readiness; no artificial cycle on unchanged inputs |
| OP-4.4 | Code: calculate role effort/FTE, dependency schedule | Eligible pinned WP/assumption/capacity/gate revisions | Schedule, capacity/constraint flags, role effort and fingerprint; OP-4.5 if eligible or blocked/partial diagnostic |
| OP-4.5 | Code: commercial calculation | Same scenario bundle, rate/price policy, scope and exposure inputs | Current calculation/eligibility refs, cost/margin/sensitivity, unknowns; atomic publication; OP-4.6 |
| OP-4.6 | AI-03: recurrent commitment/feasibility assessment | Computed scenarios, exact commercial clauses/qualifiers, mandate/constraints and current decisions | Assessment, material flags/alternatives/clarification, residual exposure; OP-4.7; also invoked on changed authority without numeric recalculation |
| OP-4.7 | Human + code: determine disposition | Assessment, exact scenario/changes | Approve supported/eligible alternative, limited work, clarify/pause/no-bid or material revision; OP-X/OP-4.8 |
| OP-4.8 | Code: propagate and re-derive | Authorised material changes/calculation refs or activation prerequisites | Same worklist invalidation, activate eligible narrative scopes, refresh OP-3.1; no unchanged-fingerprint calculation loop |

**Stage 5 — Consolidated narrative and final offer or no-bid**

| Op | Executor / purpose | Inputs / trigger | Outputs / next |
|---|---|---|---|
| OP-5.1 | Code: activate required narrative scopes | Current eligible scenario/accepted underlying records per purpose | Same scope register activated; OP-3.1; never bypass dependency or conceal dormant required output |
| OP-5.2 | AI-12: consolidated narrative | Invoked as OP-3.5c in eligible narrative scope (not a second generation call), accepted underlying sections and scenario | Executive narrative unit, refs and qualifiers; normal review/publication |
| OP-5.3 | Code: final reconcile/checklist | Current synchronized register, required outputs, numbers/scenario eligibility, approvals, qualifiers | Coverage/fingerprint/authority findings, §14.2 checklist; review/impact/OP-5.4 |
| OP-5.4 | AI-09 or equivalent human: targeted final reconciliation | Current candidate offer and exact high-risk source/commitment refs, review evidence | Findings/semantic verdict; material changes via OP-X and same loop; no blanket reread of all knowledge |
| OP-5.5 | Human: approve exact eligible baseline | All §14.2 checks, business/technical/delivery/commercial authority | Approved compliant/eligible qualified offer or pause/no-bid; no automatic submission |
| OP-5.6 | Code: publish/export | Exact approved immutable baseline | Export digest/source baseline; terminal approved offer, external human submission only |

**Cross-cutting change and learning operations**

| Op | Executor / purpose | Inputs / trigger | Outputs / next |
|---|---|---|---|
| OP-X | Code + human when required: source/decision/impact transition | Client clarification/amendment, human correction, material approved design/estimate or promotion | Source register/authority (OP-1.1–1.5 if needed), approved effective revision, union of old/new applicability and exact dependency impacts, pending scope changes/generations; existing loop or paused/no-bid terminal. Feedback alone not effective change. |
| OP-L.1 | Code: collect/deduplicate feedback | Any task manifest/output, reviewer correction, validation issue | Common feedback record, current-bid repair route and learning eligibility |
| OP-L.2 | AI-13: diagnosis and proposal | Feedback, exact failed task/config/context, approved guidance and correction | Root cause, exact candidate diff/target, evaluation plan or no reusable change; stage only |
| OP-L.3 | Code + original named tasks in isolated replay + AI-14 or human: evaluate | Candidate exact binding, original failure, held-out tests and baseline | Reproducible before/after outcomes, code metrics plus semantic judgement where needed; no side effects on live bid |
| OP-L.4 | Human: approve/reject exact change | Candidate digest, evidence, replay findings/authorised exception | Signed decision bound to base revision and scope; rejection leaves active policy unchanged |
| OP-L.5 | Code: promote and invalidate | Exact approval/base, candidate, scope/index | Atomic promotion, cache/worklist impacts via OP-X, monitor recurrence or rollback proposal; standalone learning never reopens a terminal bid |

These are canonical logical operation IDs and reusable task IDs; exact Dagu features, deployed version and binding syntax must be verified in Phase 0. No new services, per-task agents or independent queue. OP-3.1 is the single readiness dispatcher; programmatic operations own business state. Every operation checks current opportunity disposition/authorised diagnostic limits before dispatch/publication; authorised no-bid records residual scopes/approvals and stops without final offer checklist. No-bid/paused state cannot be bypassed by retry or late worker. Routine human reviews can be batched but material gates remain explicit.

### 13.2 Typed orchestration interface and dynamic loop (normative MVP)

Separate **business artifacts** (originals, documents, registers, evidence, candidate outputs, manifests, calculations, approvals and snapshots; authoritative or staged according to policy) from **orchestration control data** (small typed status, references, identifiers, generation, fingerprint and next permissible action). Dagu passes IDs/validated reference paths, not whole prompts, sources or answers as workflow variables. Application state, not Dagu variables/logs, is authoritative. Do not copy the worklist into Dagu's persistent state. Use application commands for read/prepare/stage/publish/query; write operations check exact base/snapshot, required authority, idempotency key and current disposition, return committed snapshot only when publication and index visibility are confirmed. If publication crashes before return, recover by execution/idempotency key and verify index; do not generate or publish twice.

**Operation input/output contract.** Each inventory operation has a stable operation ID, schema/version, RFP/run/attempt/idempotency key, triggering operation and task/mode if applicable, typed entity refs and required base snapshot/generation, authorisation/limits when needed. The output envelope distinguishes execution success from business acceptance, candidate vs committed artifacts, and execution status vs readiness choice. All refs must exist with authorised visibility and matching revision/snapshot before downstream use. Use JSON or equivalent machine-readable result file under allowed run-artifact paths, plus a small machine-readable pointer/status for orchestration. Example logical result (not Dagu syntax):

```json
{
  "operation_id": "OP-2.5",
  "execution_id": "EXEC-001",
  "status": "success",
  "input_snapshot": "SNAP-013",
  "committed_snapshot": "SNAP-014",
  "outputs": {
    "artifact_refs": ["SOL-001@2", "SCOPE-REGISTER@3"],
    "registered_scopes": ["SEC-BUSINESS", "SEC-ARCH", "SEC-DELIVERY"]
  },
  "control": {"next_action": "refresh_worklist"},
  "findings": [],
  "approval_refs": ["AP-005"]
}
```

The example registered scope list is an informational publication result, not a static iteration array. The list can be large; in that case use count and register reference only. Distinguish original source sections, response sections and canonical processing scopes (MVP one scope per response section; scope ID may match section ID in examples). OP-2.2 proposes them, OP-2.3/2.4 stages and validates, OP-2.5 commits after human approval.

| Execution status | Orchestrator behaviour |
|---|---|
| success | Typed result produced; a candidate may require downstream review; only committed refs may be consumed as authoritative. Re-read state as needed. |
| retryable_failure | Bounded safe retry on exact compatible inputs/idempotency key; quota wait and resume rather than API fallback. |
| review_required | Reference staged candidate/findings and review operation (AI-09 or human as appropriate). |
| approval_required | Persist exact approval request and block only dependent commitments/work; continue independent ready work if permitted. |
| blocked | Persist blocker, owner and required input/decision; query other ready work or pause. |
| failed | Record error/diagnostics and route to owner; not silently converted to success. |
| terminal | Authorised opportunity closure (approved offer or no-bid); no further bid dispatch; learning may be separately authorised. |

Transport/process exit status alone is not business acceptance. Unreadable/invalid control envelope, nonmatching refs, stale snapshot/generation, unauthorised transition or missing index verification must fail safely, not dispatch next work. Business pause/block/review may be valid typed outcomes, not infrastructure errors needing blind retry. Exact mapping to process exit codes and Dagu branches/artifacts is a deployment contract to test. No raw untrusted shell interpolation; validate IDs, enums, paths and small bounds. No LLM-generated arbitrary next command or operation ID: the application computes allowed control transitions from typed statuses and reviewed decisions.

**Readiness query.** OP-3.1 is a read of current persisted state (derive one list, choose FIFO among ready scopes; eligible scenario/activation transitions also checked per §9.4). Example:
```json
{
  "operation_id": "OP-3.1",
  "execution_id": "EXEC-042",
  "status": "success",
  "outputs": {
    "snapshot_id": "SNAP-021",
    "scope_id": "SEC-BUSINESS",
    "input_revision": 2,
    "mode": "reconsider"
  },
  "control": {"next_action": "process_scope"},
  "findings": [],
  "approval_refs": []
}
```

Control next_action enum: process_scope (scope ID/generation/mode/snapshot); calculate_scenario (scenario ID, pinned input fingerprint and prerequisite refs); activate_scope (scope/prerequisite refs); blocked (blocker/owner/deadline refs); empty (no active work; check required dormant outputs and final acceptance eligibility, not completion); terminal (exact authorised disposition ref). Pending review/approval/assessment is either eligible operation with its refs or a blocker; no silent disappearance. If input changes after selection, re-read/current check before dispatch; stale result cannot acknowledge later generation. OP-3.4 similarly returns process_member with unit ID/mode/task ID/base generation, review_member with targeted refs, or scope_pass_complete/blocked; re-query after each effective transition, respecting selected generation and partial readiness. No duplicate scope list for stale vs initial.

**Conceptual loop and runner invocation.** This is an application/Dagu operation contract, intentionally not asserted executable YAML; verify actual deployed input/output variable references, JSON pointer/file consumption, child workflow parameter passing, loops, branching, approval gates, retry/timeout, failure handling and artifacts in Phase 0. Dagu orchestrates named operations; one application computes readiness, validates/publishes and resolves task definitions. Do not embed prompts/model selection or large answer JSON in every DAG.

```text
execute intake OP-1.*; review disposition; stop/pause if required
execute initial plan OP-2.*; obtain approval and publish
repeat:
    next = OP-3.1(rfp_id, run_id)  # reads current authoritative register
    branch on validated next.control.next_action:
        process_scope:
            invoke scope child with IDs/generation/snapshot from next
            prepare OP-3.2; review OP-3.3 where required
            repeat while ready member/review exists:
                member = OP-3.4(current scope/pass)
                perform required OP-3.5 steps via shared runner
                publish permitted bundle; verify index
                handle approved material changes / replan through OP-X
            consolidate/review OP-3.6-3.8 if eligible; yield if blocked
        calculate_scenario: execute eligible OP-4.*; re-read state
        activate_scope: publish activation with current prerequisites
        blocked: pause with blockers if no other eligible operation
        empty: run OP-5.3-5.6 only if final checklist/prerequisites hold
               otherwise eligible activation/review/calc or pause/decision
        terminal: stop with preserved disposition and work records
    re-query after each published transition
```

Every agentic dispatch invokes logical application command `execute-agentic-task(operation_id, task_id, typed_input_ref, snapshot_id, attempt_id)` using §6.3.2; may return candidate/feedback/control refs, never self-approve. Runner handles AI-07 for all ordinary task contexts (exact reuse allowed); independent AI-09/human review per purpose and §7.2 before reviewed acceptance; batch routine reviews at checkpoint if authorised. Context building, deterministic checks and calculation remain code. The writer stages structured result/manifest, verifies approvals/base and atomically publishes question/WP/assumption/dependencies/state with impact refs; re-index before further consumption. Candidate and committed refs are distinct; a result with approval pending is not an authoritative new scope input. When all member dispositions are reviewed for a generation, acknowledge only that generation. Never run AI-12 outside same registered narrative scope simply because worklist drained.

Late amendments use OP-X/Revise with appropriate conversion/extraction/profile/feasibility and approved replan operations, not a full regeneration. Learn uses OP-L.* with isolated original-task replay and exact human approval; reject leaves active configuration unchanged. No agent-accessible approval bypass. Standalone learning can proceed while bid paused or no-bid, but cannot reopen it.

''' + s[j:]
rep('Define model profiles: lightweight validation, main reasoning/estimation, optional reflection/curator. Choose approved models/effort and maximum iterations; no exact model IDs hardcoded until deployment verification.','Resolve approved lightweight, standard and reasoning profiles via §6.3.1 and actual runtime-supported model/effort/session policy. No exact model IDs hardcoded until deployment verification; no unapproved fallback. Validate selected skill loading and isolation of ambient instructions, actual resolved model/usage and structured result transport.')
rep('- Execution identity: RFP/section/unit/purpose, attempt ID, input context digest, model, prompt/recipe/schema version; idempotency key binds exact inputs and action.','- Execution identity: RFP/section/unit, operation/task ID and mode, attempt ID, input snapshot/generation and context digest, resolved task/prompt/skills/model-profile/model/recipe/schema/policy digests; idempotency key binds exact inputs and action, output envelope and publication recovery.')
rep('| AC-01 | Ingest PDF/DOCX/XLSX with source locations | Original bytes/hash retained, requirement and evidence fragments located; parsing exceptions visible |','| AC-01 | Convert PDF/DOCX/XLSX with source locations; AI interprets requirements | Original bytes/hash and readable representations/anchor map retained, conversion gaps visible; no parser-led semantic section extraction; reviewed requirement/evidence coverage |')
before('Organize MVP sign-off around six end-to-end scenario families','''| AC-89 | Unreliable headings, scanned pages, complex tables, mixed sources | Conversion preserves anchors/order and flags gaps; AI-01 interprets, AI-05 plans response sections independently of source hierarchy; manual correction/blocked material coverage; no silent semantic parser assumption |
| AC-90 | Trace both worked cases and any actual model call | Every substantive, validator, retry, review and replay call has canonical operation/task ID, purpose, input/output contract, pinned configuration and invocation record; no unregistered reasoning |
| AC-91 | Select task configuration for business transformation vs software or critical risk | Deterministic approved variants select required/applicable skills, prompt, context recipe, model profile and schema; record resolved versions/reasons, no extra routing LLM, no unapproved model/API or ambient instruction fallback |
| AC-92 | Change prompt/skill/task/profile or supplied-but-ignored guidance | AI-13 diagnosis, isolated original-task replay and AI-14/human evaluation, exact human approval, scope/cache impacts via index, no indiscriminate regeneration or unauthorised active change |
| AC-93 | Programmatic plan returns section refs; new scope/revision appears during child run | Valid typed control envelope/artifact refs; re-query actual scope register rather than static array; pass selected ID/generation; partial readiness, scenario calculation and next member correct |
| AC-94 | Invalid output pointer, stale generation, interrupted publication, duplicate resume | Reject invalid control data; recover committed artifact via idempotency/snapshot/index; no false success, stale acknowledgement or duplicate publication |
| AC-95 | Validator/reviewer/learning replay and diagnostic invocation | Every ordinary new context checked by AI-07 or exact reuse; no recursive validator/reviewer/learning loop, actual calls counted; diagnostic limits, no-bid/paused dispatch gates enforced |
''')
s=s.replace('\n\n| AC-89 |','\n| AC-89 |').replace('\n\n\nOrganize MVP','\n\nOrganize MVP')
rep('Unit tests: parser/schema,','Unit tests: conversion/anchor coverage, schema/operation envelope, task binding/variant resolution,')
rep('Verify installed Dagu and Claude Code versions, official supported authentication and subscription/automation policy, model profiles, quota and no unauthorized API fallback. Validate nested execution, structured outputs, artifacts, pause/resume and human approval separation.','Verify installed Dagu and Claude Code versions, official supported authentication and subscription/automation policy, model profiles, quota and no unauthorized API fallback. Validate source conversion fidelity/anchor coverage, task prompt/skill isolation and actual resolved model, typed operation envelope transport/parameter passing/branch status/child iteration, nested dynamic readiness/re-query, structured outputs, artifacts, error/pause/resume and human approval separation. Record exact supported binding syntax and exercise interrupted publication and retry. Do not assume illustrative contract syntax executes.')
rep('Implement supported-format/manual ingestion, source tracking, requirements/compliance','Implement supported-format/manual conversion (no semantic parser), AI-01/02 interpretation, source tracking, requirements/compliance')
rep('deterministic context selection with plan/answer/revise/review recipes and purpose-specific contracts','canonical 14-task catalogue and shared runner in staged delivery, deterministic context selection with plan/answer/revise/review recipes and purpose-specific contracts')
rep('stage exact scoped knowledge/rule/recipe/validation proposals','stage exact scoped knowledge/rule/recipe/prompt/skill/task/model-profile/schema/validation proposals')
rep('No deferral of dynamic context selection, bounded new-context validation, observed retrieval/usage lineage, failure diagnosis, approved context-policy improvement or evaluation.','No deferral of source conversion provenance, canonical task/operation contracts and shared runner, typed Dagu control interfaces, dynamic context selection, bounded new-context validation, observed retrieval/usage lineage, failure diagnosis, approved execution/context-policy improvement or evaluation.')
rep('| New ingestion formats | Stable original source IDs, fragments and typed requirement/fact records |','| New conversion formats | Stable original source IDs, converted representation/anchor coverage and uncertain regions; AI interpretation has separate typed requirement/fact records |')
rep('| Alternative agent runtimes | Common task input/output and auth-aware adapter contracts |','| Alternative agent runtimes | Canonical task definitions/resolved prompt/skills/model profiles, common task and operation input/output and auth-aware adapter contracts |')
rep('Dedicated UI and integrations, advanced parsing/automatic amendment recognition,','Dedicated UI and integrations, advanced document conversion/automatic amendment recognition,')
rep('The execution loop is:','The canonical task catalogue (§6.3) and operation inventory (§13.1) are joined by a shared runner and small typed operation interfaces (§13.2); original documents are converted, interpreted by AI and indexed only after structured checks. The execution loop is:')
# map both case traces by event groups not retrofit executable trace
before('### 16.2 Worked case 2','''#### v0.8 operation/task crosswalk for Meridian

This is a normative mapping of the earlier scripted trace to the new catalogue for a future actual pilot, not a claim that the v0.5 replay executed these LLM calls. All listed substantive AI calls additionally use AI-07 or exact reuse, structural checks and AI-09/human review as applicable through the common runner; actual batching and invocation counts must be recorded. Each candidate/committed result uses §13.2 typed control refs. Human and code operations remain distinct.

| Earlier events | Canonical operations and agentic tasks | Control/decision outcome |
|---|---|---|
| E01–02 intake/plan | OP-1.1–1.6: AI-01/02/03; OP-2.1–2.5: AI-04/05, code stage/validate, AP plan | Commit source/envelope/register; return snapshot and informational scope refs; OP-3.1 selects B |
| E03–06 first sections | OP-3.2–3.8: AI-06 if semantic init, AI-08 B/A, AI-09 review, AI-10 consolidate where needed | Per-member artifact/disposition; next ready I, D blocked |
| E07–09 design finding | AI-08 I1 / AI-09 finding; AI-04 (AI-05 if plan changes), AP-04 via OP-2.1–2.5/OP-X | CHG-01 material publication, indexed impacts; re-query same list |
| E10–12 omission and learning | AI-08 I2, AI-07 false negative, human/AI-09 review, OP-L.1–5 AI-13/14 and replay AI-08/07/review with candidate CTX-01 | AP-05 promotes exact rule, CHG-02; code merges scope changes and yields I |
| E13–17 reconsider/repaired I | OP-3.3 AI-06 where semantic disposition needed; AI-08 targeted revisions, AI-09/human, AI-10 scope review; WP-I material approval + OP-X | Re-query members, gen3 cannot acknowledge gen4 automatically; D eligible after reviewed I |
| E18–20 delivery/scenario | AI-08 D + review; OP-4.1–4.5 AI-11 if overlap unresolved, code calculations; AI-03 assessment / human | Return SC/PLAN/COST refs, not an array of fixed tasks; scenario eligibility/activation check |
| E21–25 clarification and revised scopes | OP-X source conversion/AI-01 interpretation, AI-02/03 if profile/commitment changed; AI-04/05 as needed; AI-06/08/09/10 on impacted members | AP-12, CHG-04; scoped invalidation, retain unaffected answers |
| E26–28 overload/alternative | OP-4.4–4.7 code recalculation + AI-03, AP-17 capacity/qualified alternative; AI-08 D1 targeted and AI-06 no-effect D2 disposition if judgement needed | CHG-05; current upstream inputs permit new scenario |
| E29–31 scenario and summary | OP-4.*/5.1 code, OP-3.5c/5.2 AI-12 S1, AI-09 or human, OP-5.3–5.6 code/human | S active on same list, exact approved baseline/export; no autonomous submission |
''')
before('## 17. Implementation phases and MVP boundaries','''#### v0.8 operation/task crosswalk for fixed-price transformation

The following maps §16.2 simulation events to the normative runner (not observed execution). Every substantive AI call uses AI-07 or exact reusable validation, structured checks and AI-09/authorised human review as applicable. Exact invocation count depends on batching, conditional tasks and bounded retries, and must be instrumented.

| Events | Canonical operations / tasks | Typed control transition |
|---|---|---|
| E01 | OP-1.1–1.6 code conversion, AI-01 extraction, AI-02 profile, AI-03 commitment assessment, AP-01 | Group/decision refs and limited investigation permission; not unconditional offer |
| E02 | OP-2.1–2.5 AI-04/05, code staging/coverage, AP-02 | Committed scope register, B/A/D/C info refs; OP-3.1 returns B, not static array |
| E03–04 | OP-3.2–3.8 AI-06 if needed, AI-08 B/A, AI-09/human, AI-10 when needed; FB-03 triggers AI-04/OP-X with AP-03 | CHG-01 revised register; re-query D then C/A/B as per FIFO |
| E05–07 | AI-08 D/C1, AI-09, AI-06 A/B reconsideration and targeted AI-08; code member readiness and owner review | C2 blocked until relevant upstream synchronized; CLR-01 authorised, no external agent send; OP-3.1 returns calculate_scenario |
| E08–09 | OP-4.1–4.8 AI-11 if semantic reconciliation needed; code schedule/price/sensitivity, AI-03 feasibility; OP-5.1 and AI-12 via existing narrative loop | SC-01 diagnostic eligibility, conditional C/S review, empty list but DEC-01 open; pause/decision |
| E10–11 | OP-X conversion/extraction of SRC-02 (AI-01, AI-03 authority/commitment reassess; AI-04/05 if necessary), AP-05; AI-06/08/09 targeted review | CHG-02 reopens actual scopes, diagnostic current amount does not support offer |
| E12 | OP-3.5c/d AI-08 misleading C candidate, code structural reject, AI-09/human review FB-05 | Review/repair control result, no false approved price; OP-L.1 stages feedback |
| E13 | OP-4.6 AI-03 with diagnostic sensitivity/qualifier status, OP-4.7 AP-06 no-bid | Terminal control result with approved decision/residual work; no OP-5.5/5.6 offer |
| E14 | OP-L.2 AI-13, OP-L.3 isolated original-call replays and AI-14/human evaluation, AP-07 OP-L.4–5 | Governed promotion and applicable future/live impacts, no closed-bid dispatch |

Positive control reuses OP-X (accepted effective boundaries), AI-03 feasibility plus selective OP-3.* review, OP-4.* eligibility, AI-12 and OP-5.* only if all offer checks pass. No bespoke fixed-price agent or second scheduler. A source conversion or missing-evidence fault may cause earlier pause; no parser-generated questions are assumed. Pilot AC-89..95 trace each actual validator/repair/review/evaluation invocation, programmatic output ref and state transition to the inventory above.
''')
p.write_text(s)
print('orchestration updated',p.stat().st_size)

# Agentic RFP Responder — Solution Architecture
**Architecture design v0.15 | 31 December 2026**

**Companion to:** RFP-Responder-Specification.md v0.32 and RFP-Responder-LLD.md v0.19

**Status:** Agreed architectural direction; implementation defaults and Dagu/Claude Code bindings subject to Phase 0 runtime validation.

## 1. Purpose and design drivers

Build a document-first, human-governed bid-engineering system. It understands an RFP and its client/responder inputs, evolves a solution envelope, answers questions, manages assumptions and intentional delivery-time unknowns, estimates canonical work packages by role, calculates delivery and commercials, and selectively revises content when knowledge or commitments change. It must recognise when a supportable bid is impossible, not manufacture compliance.

The architecture is driven by four equally important concerns:

- **Coherent delivery:** generate business, technical and commercial responses from an evolving common solution, including discovery-led and fixed-price bids with unresolved definitions.
- **Context efficiency:** select bounded evidence in code, synthesise and reuse reviewed section context, conditionally validate when policy or material changes require it, and capture exact provenance in fresh answer sessions.
- **Incremental revision:** use versioned applicability scopes and recorded typed dependencies to identify potentially stale content without an LLM rereading the entire RFP.
- **Human governance:** enable convenient feedback, current-bid correction and human approval; learning and reuse are deferred.

The functional specification is normative for business rules, the 13 MVP AI task definitions and two deferred learning definitions, operation inventory, readiness selection, acceptance tests and worked RFP examples; the LLD is subordinate implementation design. This document consolidates the architecture and does not replace either document or claim that runtime tests have passed.

## 2. Architectural decision

Use a **single-host, document-centric modular monolith, orchestrated externally by Dagu**.

```mermaid
flowchart TD
    Reviewer[Bid team / reviewers] --> UI[RFP review workspace]
    Operator[Operator] --> DU[Dagu UI]
    Reviewer --> EDIT[Document editor / CLI]
    UI -->|Read and submit bounded human inputs| API[Shared application operations]
    EDIT --> API
    UI -->|Explicit authorised execution request| DAGU[Dagu controller]
    DU --> DAGU
    DAGU -->|Bounded commands / typed results| API
    API --> CORE[Python domain modules]
    CORE --> DOC[Authoritative Markdown / YAML / Git]
    CORE --> IDX[Rebuildable SQLite relational index]
    CORE --> LEDGER[Protected operational ledger]
    CORE -->|Single explicitly requested invocation| CLI[Authenticated Claude Code CLI]
```

Dagu is the exclusive execution master. The application owns the business rules and records. Claude Code makes bounded agentic contributions; it is not the workflow controller. Humans control commitments and current-bid corrections. The web interface is a presentation and input adapter, not an orchestration service.

### Ownership matrix

| Concern | Owner | Explicitly not owned by |
|---|---|---|
| Workflow launch, loops, branching, wait, retry, re-entry, cancellation | Dagu | Python domain, UI, agents |
| Business readiness, scope generations, dependencies, eligibility | Application | Dagu logs/status, AI |
| Approved content, knowledge, decisions and baseline | Versioned documents via controlled writer | Index, UI cache |
| Active boundary, current work-item/step workflow states and operational identities, fencing, durable receipts and recovery | Application-owned protected operational ledger | Dagu history, rebuildable search database or UI cache |
| Model selection, prompt/skill/context resolution | Application from approved task config | Arbitrary agent choices |
| One model invocation | Dagu-commanded CLI adapter | Context engine or hidden app pipeline |
| Semantic interpretation, synthesis, review, diagnosis | Named AI tasks, or authorised human equivalents where permitted; AI-09 is mandatory for AI-08 answers | Deterministic format parser/calculator |
| Binding approvals, client authority, bid/no-bid | Authorised humans | Agent, success status of Dagu |
| Schedule, effort/FTE conversion and pricing | Deterministic domain modules | Narrative agent guesses |

## 3. Logical decomposition and deployment

One Python codebase has cohesive modules. These are not distinct processes or microservices.

| Layer | Illustrative modules | Role |
|---|---|---|
| Interfaces | CLI, Dagu command bridge, server-rendered web views | Parse inputs, identify actor, return bounded results and view models |
| Application | Queries, stage candidate, record feedback, publish, verify receipts, admission | Permission/schema/base checks and transaction boundaries |
| Domain | Intake, solution/commitments, scope/readiness, context, task binding, feedback/correction, impact, delivery, commercial | Business logic and deterministic decisions |
| Infrastructure | Document/Git adapter, index, ledger, source conversion, Claude CLI | Files, transactional state, retrieval, process execution |

Proposed implementation defaults: Python, Pydantic/JSON Schema, Markdown/YAML, Git, SQLite relational index, Dagu YAML, Claude Code CLI, FastAPI with server-rendered HTML/HTMX (or equivalent), pytest. Use ordinary processes on one machine; run the worker with explicit filesystem and command permissions. The UI and CLI share domain interfaces, not frontend-specific business state. Automated full-text or similarity retrieval is deferred, as are a public API, message broker, graph/vector database, custom scheduler, SPA and collaborative editor.

Illustrative code layout (not a commitment to all of these files or an executable project):

```text
rfp-responder/
  rfp/
    domain/           # business logic and records
    application/      # bounded command/query handlers
    adapters/         # document/Git, DB, converter, Claude CLI
    interfaces/       # CLI, Dagu bindings, web views
  workflows/          # Dagu controllers and reusable child DAGs
  tests/              # unit, contract, fault and scenario tests
```

Do not confuse application code with bid and knowledge data. Keep versioned task, prompt and recipe definitions separate from Python implementation and record the exact approved existing skill content used. Use the existing canonical task catalogue rather than inventing a second set of agents; managed skill lifecycle is outside the MVP.

## 4. Data architecture

Authoritative business records are human-readable. Large independently reviewed artifacts have individual files; small homogeneous records can live in structured registers. Stable IDs and versions do not depend on filenames.

```text
rfp-workspace/
  knowledge/                   # authorised input/configuration; bid-local improvements remain scoped to their bid
    context-rules.yaml
    estimation/
  tasks/                       # named agentic task definitions
  context-recipes/
  prompts/
  skills/
  model-profiles.yaml
  schemas/
  rfps/RFP-001/
    inputs/                    # original source bytes and provenance
    requirements.yaml
    SOLUTION.md
    assumptions.yaml
    clarifications.yaml
    decisions.md
    sections/SEC-ARCH/
      SECTION.md
      context.md
      Q-008.md
    delivery/
      work-packages.yaml
      plan.yaml
    commercial/
      rate-card.yaml
      estimate-summary.md
    feedback/
    approvals/
    proposals/
    baselines/
    output/
  .system/
    index.sqlite               # rebuildable projection
    operations.sqlite          # durable, protected ledger
    executions/               # manifests, staged outputs, diagnostics
```

### 4.1 Storage responsibility and consistency

| Store | Contents | Recovery requirement |
|---|---|---|
| Documents and Git | Sources, accepted entity revisions, scopes, approved configuration, decisions/evidence, pinned baselines | Preserve exact hashes, IDs and version history; candidate edits require controlled publication |
| Relational index | Fragment anchors, bid-local tags and section mappings, exact links, metadata, reverse relationships, derived readiness and view data | Rebuild from committed artifacts; verify snapshot before use |
| Operational ledger | Active boundary pointer; each work item's current workflow state, current step and availability; step-revision outcomes, execution/run links and relevant history; controller epochs, idempotency receipts, publication intent and reconciliation state | Authoritative for runtime workflow progression and receipts; transactionally protected and backed up with repository and retained artifacts; never discard as cache. Approved content and human decision evidence remain in versioned documents. |
| Execution artifacts | Context manifests, candidate output, model / validation records and review evidence | Per-attempt isolation and retention; not active business content by default |

Never treat a Git branch name, a Dagu run status, a staged file or a UI cache as an approved baseline.

The existing protected `operations.sqlite` is the authoritative runtime store for the boundary pointer and current state of every work item, as well as the states and history of its step revisions. A step revision uses `(work_item_id, step_id, revision_number)`; Dagu run/attempt IDs are separate linked execution evidence. A step can be completed while its work item waits for a later AI or human review. Keep the work item's state, current step and the corresponding step transition consistent in one ledger transaction. The work-item-level guard checks that authoritative state, including pending human review; the authorised human decision remains possible. Boundary rollback records the pause/pointer change, preserves completed step history and marks finished work for re-review under specification §5.2.

Versioned files/Git remain the source of approved answers, WPs, assumptions and human decisions, with exact refs from the ledger to those records and to context/attempt artifacts. The rebuildable index is a projection; Dagu controls execution and retains run history but does not own business workflow state. A ledger transaction does not atomically update Dagu or files/Git. Use the existing controlled writer, publication journal and reconciliation path; do not treat a step or decision as durably effective when its required external artifact or receipt is missing or uncertain. Exact admission, termination and recovery enforcement remains open for design and runtime validation. LLD §6.1.2 contains the detailed record and transition contract.

Publication passes through a single controlled writer: check actor, exact candidate/base, applicable generation, approval and controller epoch; record a durable intent; install immutable versioned bundle; publish a single committed snapshot pointer; make the index current; finalise a receipt. A reader uses a verified committed snapshot or receives a recovery/stale-view condition. It must not consume a mixed snapshot for approval, calculation or dispatch.

A filesystem/Git update and SQLite transaction are not a single ACID transaction. If a crash occurs between them, the writer reconciles the journal, pointer and hashes; finishes or abandons staging safely; verifies index and returns the original receipt. No model re-invocation or duplicate write solely because the original response was lost. Uncertain state fails closed. Phase 0 must test this protocol rather than assume it works.

### 4.2 Dependency and scope index

Index stable IDs/revisions with directed typed edges (requirement satisfaction, used fact, assumption, guideline/configuration, WP, derived scenario, prerequisite). Maintain logical provenance, generation and delivery views over one index. A change expands through both declared applicability and known reverse edges. The MVP's processing scope is a section; the model allows future finer/overlapping scopes without changing artifact identity.

Keep one derived list of active scopes requiring work, whether new, incompletely processed, potentially stale or marked for re-review by a boundary rollback. A scope is ready when at least one authorised member, baseline or review operation in the active boundary can proceed; blocked members remain visible while independent eligible work in that boundary proceeds. Required planned but dormant scopes remain visible and activate on their prerequisites. A scope generation is acknowledged only after the required members of that generation have been reviewed/dispositioned against that generation. A later change reopens that same scope; no separate revision queue. Distinguish stale from definitely incorrect.

## 5. Execution architecture

Dagu controls the MVP Generate and Revise workflow families and shared single-task child; the application owns human review and decisions. Learn is deferred. Intake registers and converts the RFP first; AI interprets its sections, questions and bid-local tags before supporting sources are mapped to exact fragments. Unclassified and ambiguous material remains available for review. A compact planning inventory covers every identified requirement with exact source refs and material conditions; completeness over identified IDs does not prove intake found all source requirements or that summaries preserve meaning. The initial business/technical solution and WP plan precede the first AI-03 feasibility assessment; detailed processing may later change assumptions, design and work packages. Delivery and commercial responsibilities remain distinct from solution design.

The reviewed initial solution and first-pass WP set precede Tier 1 AI-08 processing. Once all required Tier 1 units are current and reviewed and the relevant inputs are ready, delivery and cost scenarios can be produced even while Tier 2 units in the same section await them. Tier 2 units then use the existing answer/review loop; feedback may re-enter affected Tier 1 work and planning. Questions solely about company credentials or existing capabilities are identified in the existing plan and handed off for manual completion outside the responder, not dispatched to AI-08 or counted as answered. No second worklist or service is introduced.

```mermaid
flowchart TD
    I[Intake, interpret, profile and adversarial intake review] -->|"reviewed intake available"| D[Propose initial solution and WPs]
    D -->|"initial plan reviewed"| P[Assess commitments and obtain human disposition]
    P -->|"detailed work authorised"| Q[Query eligible work in active boundary]
    Q -->|Scope| S[Scope pass: query next eligible member]
    S --> T[Prepare / conditional context check / invoke / review]
    T --> U[Publish or stage approval / yield]
    U -->|Current scope has eligible work| S
    U -->|Close or yield pass| Q
    Q -->|Calculate or activate| C[Delivery, commercial or activation operation]
    C --> Q
    Q -->|Material change / assessment| R[Replan, assess, invalidate]
    R --> Q
    Q -->|Only blocked| W[Pause, retain blockers]
    W -->|Ready work / automatic wake if needed| Q
    Q -->|Empty and eligible for final review| F[Final approval and export]
    Q -->|Authorised no-bid| N[Stop bid dispatch and fence late writes]
```

The specification §5.2 walkthrough provides the detailed end-to-end diagram, review triggers, feedback handoffs and examples. The graph is conceptual, not deployable Dagu YAML. Each repeated child queries current readiness **inside** its iteration. The controller branches on typed output, not on model-generated commands or a one-time static array. The application computes eligibility/FIFO; Dagu decides when to call the query and dispatch, handles repeat bounds and invokes the child. At blocked-only state it yields instead of polling. An empty list requires final readiness checks. No-bid is a valid separately authorised terminal disposition.

Human review is owned by the application, not dispatched as a Dagu approval run. The application persists the exact candidate-bound request and blocker, presents it to the authorised reviewer, validates and records the decision, and updates readiness through the controlled business operations. Dagu continues independent eligible work within the active boundary or yields if none exists, subject to any boundary pause; after a committed decision makes work ready, a coordinated automatic wake-up signals Dagu when necessary. Dagu re-queries readiness and chooses the work; the application does not dispatch an item. The PoC tested wake-up candidates; the production binding remains to be agreed and verified. A Dagu attempt ending while review is pending does not complete the business item or its boundary, and pending review prevents another execution for that work item. The admission and recovery mechanisms remain open for design and testing.

The lifecycle has six ordered execution boundaries: intake/classification; solution and initial WPs; pre-planning answers; delivery/commercial scenarios; scenario-dependent answers; and final reconciliation/approvals/export. The application records one virtual active-boundary pointer and boundary-specific work-item IDs and workflow dispositions using existing business state. Dagu is the single execution engine; its logical work pool contains only eligible work in the active boundary and is not a second source of truth or queue. A required human review keeps that boundary open; no later-boundary work runs until its exit prerequisites and dispositions are satisfied. Shared context is associated with the boundary and purpose of the requesting invocation, while the artifact can be reused in a later boundary if current and authorised. Empty eligible work means yield, not boundary completion.

Within a bid, a workflow step revision is identified by `(work_item_id, step_id, revision_number)`; Dagu run/attempt IDs are separate execution-history references. The application records step outcomes and applies the single-instance guard at the work-item level, including while human review is pending. A successfully executed step is complete once its result is recorded, although later review or the overall work item may remain pending. Feedback can lead to another step revision while retaining the earlier result and execution history. Exact admission and uncertain-stop recovery mechanisms remain to be designed and verified; LLD §6.1.1 defines the agreed identity and state semantics.

A potentially material finding that may require earlier-boundary reconsideration pauses new execution and ordinary review submissions across the active boundary while the human decides. The human can inspect evidence and disposition the trigger; earlier-boundary execution starts only after an authorised pointer return. A rejected/no-rethink finding releases the pause subject to other changes. On authorised return, move the pointer to the earlier boundary and flush the logical pool of the boundary being left: cancel queued work; stop or discard active work safely and fence late results; invalidate its in-progress reviews; and mark all finished work in that boundary as needing re-review. Preserve outputs, drafts, comments and historical decisions. Once the earlier basis is reviewed and the pointer returns, reassess suspended and finished work; reuse is possible only after recorded re-review, compatibility/no-effect assessment and required rebind. Enforce this through existing application authority/readiness and controlled publication, not another queue or service. AI execution and publication remain sequential; multiple application-owned human reviews may be pending in the active boundary. Same-boundary shared-input changes still use the existing impact checks.

### 5.1 Cross-boundary interfaces

Commands expose typed requests/results aligned to §13 of the specification. An illustrative compact readiness response:

```json
{
  "schema_version": 1,
  "operation_id": "OP-3.1",
  "execution_id": "EXEC-042",
  "status": "success",
  "outputs": {
    "scope_id": "SEC-ARCH",
    "snapshot_id": "SNAP-027",
    "input_revision": 4,
    "mode": "reconsider"
  },
  "control": {"next_action": "process_scope"},
  "findings": [],
  "approval_refs": []
}
```

The full request/result carries opportunity, run/child/attempt, controller epoch, operation/task, input base and digest, relevant generation, and idempotency key for writes. The example is logical, not Dagu binding syntax. Dagu exchanges small scalar controls and a complete typed JSON result reference, not bulk context or answers. Validate allowed transitions, exact refs and current authority; malformed or unknown results fail closed.

| Result | Dagu action |
|---|---|
| Success with next eligible operation | Route explicitly and re-query as required |
| Retryable transport failure | Bounded retry after checking receipt |
| Stale input / rebind required | Re-read current generation/config and construct new task |
| Review or approval required | Launch/route review, yield dependent work only |
| Blocked | Find other eligible work or pause |
| Failed | Stop/escalate with diagnostics |
| Terminal | Stop bid dispatch; explicit human authorisation is required to reopen |

No opaque application process_entire_rfp(), autonomous sub-agent fanout or hidden retry loop.

## 6. Context engineering and AI execution

The context engine is a deterministic application module shared by the 13 MVP tasks (AI-01–12 and AI-15). They cover intake, solution and WP planning, commitment assessment, context synthesis/checking, answers, review, consolidation and narrative. AI-13 and AI-14 are reserved for post-MVP learning diagnosis and evaluation. Task contracts are not separately deployed services or a mandatory call chain.

Before solution planning, AI-15 independently compares each bounded original primary RFP batch with its AI-01 interpretation and AI-02 profile/section/topic seeds; material findings are resolved under existing feedback and human authority before supporting classification uses the seeds. It similarly reviews each supporting batch against its interpretation and mappings. Dagu owns iteration, correction routing and review gates; AI-15 has its own prompt/context/output contract, not a separate service. AI-09 retains its existing answer, plan and final-output review role. Batching, explicit coverage/gaps and usage measurement protect the token budget; no reviewer can guarantee complete interpretation.

Serious or critical AI-15 findings return to AI-01/02 with the relevant previous output, evidence and feedback; AI-15 then independently re-reviews the full affected bounded batch and revised candidate. Repeat until only minor findings remain, then obtain the existing human disposition and approval; persistent findings or uncertain severity escalate to the responsible human. Each iteration binds its exact source and candidate revisions, and does not add a new task contract or service.

The shared preparation and execution pattern is:
1. Bind approved task ID, mode, prompt, skills, model profile, recipe, schema and limits with exact revisions.
2. Select mandatory inputs and candidates using RFP-local section mappings, bid-local tags, exact source and dependency links and applicable rules. Deduplicate and filter superseded or unauthorised content; never silently drop mandatory evidence to fit a budget. Automated full-text and similarity retrieval are deferred.
3. When a section baseline is first needed or requires material refresh, AI-06 synthesises it from selected original fragments, requirements and applicable state. AI-07 adversarially checks the proposed baseline before human review: full for new or broadly affected context, targeted for a local change with understood impact. Supply relevant original evidence and escalate insufficient evidence or uncertain impact; a targeted check may use a cheaper profile or smaller budget. Material decisions require human authority. A consumer may use relevant entries of a reviewed upstream baseline with exact lineage and original evidence. Reuse the current local baseline whole by default across questions, with question-specific evidence and a current state overlay. Other tasks use their own recipes and do not necessarily require a section baseline.
4. Produce a context package and manifest with exact selected revisions, reasons, dependencies, baseline and configuration refs, check disposition and size estimate. Missing or incompatible baselines route back to preparation; mandatory missing evidence or unresolved conflict blocks or escalates. Other context checks use AI-07 or an authorised human only when policy or a trigger requires them; an exact still-valid verdict may be reused. Ordinary questions do not require a new semantic pre-check.
5. For AI-08, resolve the internally approved current solution, applicable WP and material assumption revisions for the response scope/purpose, and pin their authority in the manifest alongside authorised source evidence. A known required pending/rejected/stale basis blocks the affected answer; client confirmation may remain pending and is recorded separately. AI-05 proposes WP bounds and the owner approves them; AI-07 challenges the context, but context review alone does not approve an assumption. If a gap is discovered, use the human-authorised rethink and separate candidate approval. Dagu invokes each named task separately via Claude Code and invokes AI-09 for every structurally valid AI-08 answer. A serious answer-only finding routes to AI-08 for correction and AI-09 re-review; a recurring serious issue or required human authority escalates. Every complete answer package requires substantive human review before acceptance.

Resolve prompts/skills/model per task, not per entire RFP. Use fresh sessions by default; session resume is explicit and bound to unchanged context. The CLI adapter must honour the existing subscription, official automation/authentication support, quotas, model profile and permitted tools without API-key fallback; control ambient instructions, memory and unrelated workspace access. Test native Dagu harness versus thin one-call wrapper. Record available token counts, latency and attempts, explicitly mark missing counts unknown.

Feedback enters the context of the existing task, with exact target/revision, relevant evidence and prior candidate when needed; it does not change task purpose, output contract, permissions or review policy. The task-specific examples in specification §6.3 cover interpretation, planning, synthesis, answers and reviews: only invoke a task when relevant, rather than broadcasting feedback. AI-04/05/08 perform their normal solution, planning and answer work, respectively. AI-08 reports a significant solution/WP concern as a finding, not a WP candidate; a human must authorise the rethink before AI-04/05 re-entry, and separately reviews the resulting candidate. AI-13/14 learning and evaluation are deferred. Initial AI-05 planning considers the complete identified inventory; targeted reconsideration selects the affected requirements/WPs and mandatory dependencies, preserves unaffected plan entries, and expands or escalates if impact is unclear. The manifest distinguishes historical feedback from the current input base; no full conversation, recursive review or new feedback agent is required.

## 7. Human operating model and feedback

The MVP includes a **thin RFP web workspace** rather than requiring reviewers to navigate Dagu logs. Dagu UI remains for workflow operators; human decisions use the application review path. Documents and CLI remain accessible.

| View | What humans do |
|---|---|
| RFP overview | Inspect bid viability, coverage, processing status, blockers and pending decisions |
| Section/question detail | Read source, baseline/manifest, candidate/accepted answer, revision diff, assumptions, unique WPs, role effort and dependencies; prepare one multi-aspect review draft |
| Context inspector | See selected evidence/rules, retrieval reasons, used/declared-used references, validation and task binding |
| Feedback inbox | Review human/AI/code findings, evidence, classification, owner, linked changes and disposition |
| Approval inbox | Review exact candidate, diff, scope/impact, authority and evaluation; make or navigate to one governed decision |
| Impact view | See potentially stale scope/question/scenario and reasons from index |
| Delivery/commercial | Examine conditional scenarios, estimates/ranges, capacity, timeline, pricing, offer eligibility and final exports |

A typical question view comprises source question and requirements, proposed answer, assumptions and unresolved boundaries, linked canonical work packages, context/evidence, open findings and revision history. The user can submit free-text feedback with optional suspected issue type and evidence. They are not required to diagnose an AI failure. Simple forms, Markdown rendering, tables and revision comparison are sufficient.

These are capabilities, not a requirement for seven separate screens. The MVP uses three thin primary views: opportunity overview, section/question review, and review/decision inbox; the other information can be presented within them.

### 7.1 Human input contracts

- **Submit feedback:** actor, target artifact/revision, observation, optional suspected class/severity/evidence; durable feedback ID and links to context/execution if available. A stale historical comment remains historical; it does not amend the latest answer.
- **Stage correction:** exact base, proposed diff/content, material rationale; candidate digest, review requirements and impact preview. Direct editor/Git modifications follow the same import and validation contract.
- **Review bundle:** save, resume or discard one local draft spanning wording, evidence, assumptions, design, delivery/WPs, estimates, dependencies and findings. An unsent draft does not mutate authoritative records, change readiness or dispatch Dagu. Submission validates the exact candidate, accepted base and manifest and records one immutable bundle with independent item dispositions, actor, authority and rationale as applicable. A stale draft is refused or explicitly rebased with reviewer confirmation. Partial acceptance does not satisfy complete-unit prerequisites or authorise pending/rejected dependencies; compatible unrelated dispositions may be retained under the normal review and publication rules.
- **Decide:** request ID, exact candidate digest and relevant base, current review attempt, actor/authority, approve/reject/request-changes and rationale. An application review decision is not itself a publication receipt. Record validated decision and separate publication receipt; reject stale or unauthorised attempts.
- **Clarification:** preserve client document/mandate and authority; route as source change, not automatic accepted assumption.
- **Start/cancel:** explicit authorised human execution action via Dagu; the application checks controller admission and fencing. A committed readiness change also performs the coordinated automatic wake-up check when needed. No background UI item dispatcher.

Use one application-owned decision path per pending review. Validate human identity, authority and exact candidate/base; record the decision and use the controlled writer for authorised publication. Dagu re-queries readiness after automatic wake-up when needed; the application does not choose or dispatch the next item. Protect source and commercial data per viewer. A UI read must not execute a task.

Post-MVP brainstorming remains an ephemeral, non-authoritative activity: only suggestions explicitly selected by the reviewer enter the normal review draft. It cannot itself create feedback, approve content or change business state.

### 7.2 Feedback and current-bid correction

A finding records the exact target revision, manifest, observation and supporting source. Dagu routes relevant feedback to the existing intake, solution, planning, context or answer task; the human reviews and authorises material corrections. An approved correction to the current source interpretation, fact or exact context mapping updates only affected records and triggers the existing impact/worklist handling. Unrelated work is preserved where its inputs are unaffected. A correction does not require a separate learning invocation, replay or reusable-rule promotion; AI-13/14 and that workflow are post-MVP.

## 8. Delivery and commercial architecture

The initial solution direction leads to a provisional WP register covering all proposed delivery, including discovery, definition and build. WPs link to solution components and client requirements, carry intended deliverables or explicit unknowns, framing assumptions, early role effort or unknowns, and dependencies. They are the canonical model for proposed work and its estimate; responder-proposed work not explicitly requested is identified and explained. Deliverables can support fixed-price acceptance/billing when contractually applicable and may be informational under other models. A broad WP may be estimated as a whole; detailed breakdown is optional.

AI-05 receives the complete identified-requirement inventory and compact solution to propose coherent WP cuts; the human reviews coverage, shared work and overlap. If the inventory exceeds the budget, Dagu invokes bounded AI-05 batches and consolidation with explicit requirement coverage and cross-cutting conditions; unresolved mandatory material is escalated, not dropped. This does not add a per-WP agent or make structural coverage proof of semantic completeness.

AI-11 reviews possible WP/assumption overlaps and recommends a resolution or no effect; it does not author WP candidates. The human reviews the finding and authorises any significant rethink before Dagu routes relevant feedback to AI-05. Routine answer formatting and reuse of unchanged WPs do not trigger this gate. Human owners retain their existing review, editing and approval authority.

Each WP identifies material effort dimensions and links each to at least one assumption giving a defensible estimate boundary. Those boundaries are candidate offer scope/commitments, not merely internal calculation inputs: reviewers check their combined adequacy, client-facing wording, compatibility with client terms and treatment of work outside the boundary. An unbounded material dimension leaves the affected estimate unknown or partial. An internally approved or submitted boundary is not proof of client acceptance; negotiation or change control remains subject to applicable terms. Code verifies explicit links; people judge completeness and effect. No separate dimension service or estimator agent is required.

For a pure staff-augmentation request, classification and planning use one team-capacity WP for the requested roles, allocation and period, with calendar assumptions and provision of the team as its intended deliverable. Price the contracted billable team time in full; do not apply the 80% outcome-work assumption or estimate client-directed output. Outcome WP estimates represent productive work; convert them to the required contracted staffing time with the reviewed availability assumption (80% adjustable default). Keep the quantities and rate bases distinct, including explicit unknowns. No outcome or technical solution is invented. A mixed request can include outcome and team WPs. Treat a requested additional team as separate from outcome work by reviewed assumption unless source evidence or a reviewed bid decision allocates it to the outcome. Escalate material ambiguity for clarification or an explicit assumption; record shared allocations and avoid double counting.

Each section/question is a completeness pass over the current solution and relevant WPs. AI-08 may present existing WP information in answer-specific form or report a significant gap; it does not author a WP candidate or size new/incremental work. A human first authorises a significant rethink, AI-04 revisits design if needed, and AI-05 is the sole agentic author of the resulting WP candidate. The owner separately approves that candidate before publication; affected outputs use the existing worklist. Factual answers may rely on direct evidence and have no delivery work. Several answers can reference one canonical WP; do not aggregate answer-level estimates as independent work. Record discovery objectives/decision gates and distinguish effort, duration, capacity and FTE. Do not equate business definitions left for delivery with bounded scope.

Consolidate WPs and assumptions under reviewed authority. Capture deadlines and resource constraints and flag apparent conflicts early. Delivery planning first derives an indicative dependency timeline and role/skill demand from productive WP effort; only then does the delivery owner form and review a role-based team and WP allocations. Show continuity, skill and capacity gaps and deadline trade-offs; no named people or staffing optimizer are required. A client-requested team is an input constraint; apply the reviewed separate-work assumption for additional capacity where appropriate, and record any allocation to outcome work during team formation. Infeasibility can trigger an authorised solution/delivery alternative or qualification and targeted re-entry. The commercial module applies rate/pricing policy, conditional or optional scope, costs and margin to the reconciled team/time and work basis. Publish a coherent scenario from matching input fingerprints; keep numeric estimate distinct from qualification/commitment eligibility. Changed assumptions, new design or client clarification can invalidate a scenario or require authority reassessment even when numeric inputs are unchanged.

Final narrative and export reference the approved immutable baseline only. A complete answer list or computable conditional price is not proof of a supportable fixed-price offer. If client approvals, rework and undefined requirements create unbounded or ineffective qualifications, the system must flag the incompatibility and obtain human disposition; no-bid preserves residual work without forcing fictitious completion.

## 9. Reliability, observability and security

One active controller per RFP (MVP defaults to one active bid run), exact epoch/fencing and idempotency key, one controlled writer. Distinguish a valid pending business state from infrastructure failure. Bound retries, retrieval and iterations; limit exhaustion is explicit incomplete/failure, not success. No-bid fences late writes and cancels/yields safely; reopening requires an explicit authorised decision. On late clarification, explicitly re-enter Dagu, query actual current work and revise only affected content.

Dagu 2.32.1 PoC traces show that a repeat driven only by a child output can mask failure and that partial success can permit downstream execution. The affected path must fail closed on non-success or invalid control, consistent with the functional specification. A status-aware repeat and post-repeat guard passed the tested cases; the production binding remains to be agreed and verified. Nested status can be inspected through a known root and child IDs, but the latest child listing after retry omitted the earlier failed child; its retained ID could still retrieve its details. Neither this status lookup nor a one-slot queue alone implements item admission or application-held review. See [PoC findings](../PoC/DAGU-ASSESSMENT.md).

Capture run, step, attempt, task and configuration IDs; context selected/retrieved/used, candidate/committed refs; human decisions, failure and receipt IDs; latency, token/usage where exposed and human correction effort. Benchmark cost/quality against a comparable broad-context/manual baseline; unknown metrics remain unknown, not zero. Progress UI renders verified business projections, operator UI displays execution logs.

Agent processes read authorised inputs and write staged candidate outputs only. Don't give them Dagu approval/launch credentials, ledger/approved repo write access or general unrelated source access. Enforce permissions outside prompts. Keep protected original and client-sensitive knowledge scoped; separate human business authority from operator capability. Validate actual Dagu auth, roles/licence, subscription automation and rate limits during Phase 0.

One synthetic Codex task succeeded inside a separately signed-in Dagu sandbox as an owner-authorised PoC alternative; it does not change the intended Claude runtime or prove complete isolation. Dagu states that the sandbox sign-in is accessible to the agent and other sandbox programs while the command runs. Do not treat that sign-in as a credential hidden from those programs; verify the deployment's credential and access boundary before real use.

## 10. Implementation and validation

The companion specification contains 14 numbered PoC tests, 157 AC anchors and additional acceptance contracts including RB-01–04 and ST-01–20; it remains the authoritative test inventory. Earlier PoC probes are partial and must be adapted to the selected application-review boundary. Use synthetic fixtures, actual Dagu, simulated AI outcomes for most paths, a few real subscription CLI calls, and injected faults. Capture definitions, pinned versions, run/attempt IDs, envelopes, manifests, decision/receipt refs, pass/fail and limitations. Historical evidence does not establish current acceptance.

| PoC focus | Evidence required |
|---|---|
| POC-01..03 | Dynamic nested repeated subworkflows, typed refs and branches, FIFO/reopened scopes, explicit convergence |
| POC-04 | RFP-first mapping, reviewed section baseline reuse, conditional validation, exact reuse and indexed impact |
| POC-05..06 | Application-held nonblocking review, rejection/revision, durable decision and Dagu re-entry |
| POC-07..08 | Retry/recovery, controller fence and terminal no-bid |
| POC-10 | Actual Claude Code subscription/session/config/usage behaviour; POC-09 learning replay is deferred |
| POC-11..12 | Human authority, observable execution, late clarification and commercial eligibility |
| POC-13..14 | Thin complete-package human review and decision interface, protected ledger and rebuild/recovery |

After a successful architectural gate, build a vertical slice: document ingestion and plan, shared domain operations and thin reviewer views; nested generation/revision and human-governed current-bid feedback; delivery/commercial reconciliation and final approval/export. All three are MVP capabilities, not later optional features. Preserve extension boundaries for new retrieval technology, alternate model adapter, richer collaboration, finer scopes, additional formats and parallel execution.

The earlier Meridian walkthrough and fixed-price undefined transformation case are design evidence only. Re-run them with real execution traces before deployment. An unsupported mandatory interaction, orchestration, auth or recovery contract requires an explicit design decision before implementation, not shifting orchestration into Python.

## 11. Open decisions and non-goals

| Decision | Treatment |
|---|---|
| Exact Dagu release and loop/output syntax | Pin a release and test actual behaviour |
| Native Claude harness vs thin CLI adapter | Prefer smallest supported one-call approach with controlled context and structured output; prove subscription use |
| Application-owned review and decision path | Validate identity, exact binding, protected records and authorised Dagu re-entry |
| Publication journal/pointer/index mechanics | Validate fault recovery, coherent backup and authority enforcement |
| Web framework and exact layouts | FastAPI/server-rendered HTML/HTMX as replaceable defaults; simple review forms/views first |
| Token/model budgets, permission and retention policy | Set against real pilot, provider and organisation constraints |

Do not build enterprise multi-tenancy, automated full-text or similarity retrieval, cross-bid reusable knowledge or skill lifecycle management, graph/vector infrastructure, a distributed scheduler, rich collaborative editing, autonomous approval, fine-tuning or full execution of the future client project. The design prioritises a small complete system that can generate, challenge, revise and improve a bid under human control.

**Normative cross-references:** functional specification v0.32 §§3–4 (architecture and storage), §§5–7 (intake, context, task and answer contracts), §8 (feedback and deferred learning), §9 (dependency and readiness), §§10–12 (delivery/commercial), §13 (orchestration interfaces), §14 (human interaction), §16 (acceptance and worked cases), §17 (Phase 0 and MVP); subordinate implementation design: LLD v0.19. No live integration, token efficiency or runtime security claim is made by this design.

# Agentic RFP Responder — Solution Architecture
**Architecture design v0.1 | 26 December 2026**  
**Companion to:** RFP-Responder-Specification.md, v0.10  
**Status:** Agreed architectural direction; implementation defaults and Dagu/Claude Code bindings subject to Phase 0 runtime validation.

## 1. Purpose and design drivers

Build a document-first, human-governed bid-engineering system. It understands an RFP and its client/responder inputs, evolves a solution envelope, answers questions, manages assumptions and intentional delivery-time unknowns, estimates canonical work packages by role, calculates delivery and commercials, and selectively revises content when knowledge or commitments change. It must recognise when a supportable bid is impossible, not manufacture compliance.

The architecture is driven by four equally important concerns:

- **Coherent delivery:** generate business, technical and commercial responses from an evolving common solution, including discovery-led and fixed-price bids with unresolved definitions.
- **Context efficiency:** select small, purpose-specific context packages in code; separately validate them with a lightweight model; use fresh substantive AI sessions and capture exact provenance.
- **Incremental revision:** use versioned applicability scopes and recorded typed dependencies to identify potentially stale content without an LLM rereading the entire RFP.
- **Human governance:** enable convenient feedback, correction and approval; learn from observed failures only through scoped, evaluated and human-approved improvements.

The functional specification remains normative for business rules, the 14 AI task definitions, operation inventory, readiness selection, acceptance tests and worked RFP examples. This document consolidates the technical architecture; it does not replace those details or claim any runtime tests have passed.

## 2. Architectural decision

Use a **single-host, document-centric modular monolith, orchestrated externally by Dagu**.

```mermaid
flowchart TD
    Reviewer[Bid team / reviewers] --> UI[RFP review workspace]
    Operator[Operator] --> DU[Dagu UI]
    Reviewer --> EDIT[Document editor / CLI]
    UI -->|Read and submit bounded human inputs| API[Shared application operations]
    EDIT --> API
    UI -->|Explicit human decision or execution request| DAGU[Dagu controller]
    DU --> DAGU
    DAGU -->|Bounded commands / typed results| API
    API --> CORE[Python domain modules]
    CORE --> DOC[Authoritative Markdown / YAML / Git]
    CORE --> IDX[Rebuildable SQLite / FTS5 index]
    CORE --> LEDGER[Protected operational ledger]
    CORE -->|Single explicitly requested invocation| CLI[Authenticated Claude Code CLI]
```

Dagu is the exclusive execution master. The application owns the business rules and records. Claude Code makes bounded agentic contributions; it is not the workflow controller. Humans control commitments and permanent learning. The web interface is a presentation and input adapter, not an orchestration service.

### Ownership matrix

| Concern | Owner | Explicitly not owned by |
|---|---|---|
| Workflow launch, loops, branching, wait, retry, re-entry, cancellation | Dagu | Python domain, UI, agents |
| Business readiness, scope generations, dependencies, eligibility | Application | Dagu logs/status, AI |
| Approved content, knowledge, decisions and baseline | Versioned documents via controlled writer | Index, UI cache |
| Operational identities, fencing, durable receipts and recovery | Protected ledger | Rebuildable search database |
| Model selection, prompt/skill/context resolution | Application from approved task config | Arbitrary agent choices |
| One model invocation | Dagu-commanded CLI adapter | Context engine or hidden app pipeline |
| Semantic interpretation, synthesis, review, diagnosis | Named AI tasks, or authorised human equivalents | Deterministic format parser/calculator |
| Binding approvals, client authority, bid/no-bid | Authorised humans | Agent, success status of Dagu |
| Schedule, effort/FTE conversion and pricing | Deterministic domain modules | Narrative agent guesses |

## 3. Logical decomposition and deployment

One Python codebase has cohesive modules. These are not distinct processes or microservices.

| Layer | Illustrative modules | Role |
|---|---|---|
| Interfaces | CLI, Dagu command bridge, server-rendered web views | Parse inputs, identify actor, return bounded results and view models |
| Application | Queries, stage candidate, record feedback, publish, verify receipts, admission | Permission/schema/base checks and transaction boundaries |
| Domain | Intake, solution/commitments, scope/readiness, context, task binding, feedback/learning, impact, delivery, commercial | Business logic and deterministic decisions |
| Infrastructure | Document/Git adapter, index, ledger, source conversion, Claude CLI | Files, transactional state, retrieval, process execution |

Proposed implementation defaults: Python, Pydantic/JSON Schema, Markdown/YAML, Git, SQLite/FTS5, Dagu YAML, Claude Code CLI, FastAPI with server-rendered HTML/HTMX (or equivalent), pytest. Use ordinary processes on one machine; run the worker with explicit filesystem and command permissions. The UI and CLI share domain interfaces, not frontend-specific business state. Avoid building a public API, message broker, graph/vector database, custom scheduler, SPA or collaborative editor initially.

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

Do not confuse application code with bid and knowledge data. Store versioned task, prompt, skill and recipe definitions separately from Python implementation; use the existing canonical task catalogue rather than inventing a second set of agents.

## 4. Data architecture

Authoritative business records are human-readable. Large independently reviewed artifacts have individual files; small homogeneous records can live in structured registers. Stable IDs and versions do not depend on filenames.

```text
rfp-workspace/
  knowledge/                   # approved facts, guidelines, lessons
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
| Search index | FTS fragments, metadata, reverse relationships, derived readiness and view data | Rebuild from committed artifacts; verify snapshot before use |
| Operational ledger | Controller epochs, idempotency receipts, publication intent, approval/run correlations, reconciliation state | Transactionally protected; coordinated backup with repository; never discard as cache |
| Execution artifacts | Context manifests, candidate output, model / validation records and review evidence | Per-attempt isolation and retention; not active business content by default |

Never treat a Git branch name, a Dagu run status, a staged file or a UI cache as an approved baseline.

Publication passes through a single controlled writer: check actor, exact candidate/base, applicable generation, approval and controller epoch; record a durable intent; install immutable versioned bundle; publish a single committed snapshot pointer; make the index current; finalise a receipt. A reader uses a verified committed snapshot or receives a recovery/stale-view condition. It must not consume a mixed snapshot for approval, calculation or dispatch.

A filesystem/Git update and SQLite transaction are not a single ACID transaction. If a crash occurs between them, the writer reconciles the journal, pointer and hashes; finishes or abandons staging safely; verifies index and returns the original receipt. No model re-invocation or duplicate write solely because the original response was lost. Uncertain state fails closed. Phase 0 must test this protocol rather than assume it works.

### 4.2 Dependency and scope index

Index stable IDs/revisions with directed typed edges (requirement satisfaction, used fact, assumption, guideline/configuration, WP, derived scenario, prerequisite). Maintain logical provenance, generation and delivery views over one index. A change expands through both declared applicability and known reverse edges. The MVP's processing scope is a section; the model allows future finer/overlapping scopes without changing artifact identity.

Keep one derived list of scopes requiring work, whether new, incompletely processed or potentially stale. Blocked entries remain visible but not eligible for dispatch. A scope generation is acknowledged only after the required members of that generation have been reviewed/dispositioned. A later change reopens that same scope; no separate revision queue. Distinguish stale from definitely incorrect.

## 5. Execution architecture

Dagu controls the Generate, Revise and Learn workflow families, approval workflows and reusable single-task child. Initial intake registers and converts documents with anchors; AI interprets content/sections and requirements. Initial feasibility, provisional solution and response plan are reviewed; detailed processing may later change those assumptions, design and work packages.

```mermaid
flowchart TD
    I[Intake, interpret, profile] --> P[Assess commitments and approve initial plan]
    P --> Q[Query next eligible operation]
    Q -->|Scope| S[Scope pass: query next eligible member]
    S --> T[Prepare / validate context / invoke / review]
    T --> U[Publish or stage approval / yield]
    U -->|Current scope has eligible work| S
    U -->|Close or yield pass| Q
    Q -->|Calculate or activate| C[Delivery, commercial or activation operation]
    C --> Q
    Q -->|Material change / assessment| R[Replan, assess, invalidate]
    R --> Q
    Q -->|Only blocked| W[Pause, retain blockers]
    W -->|Authorised Dagu re-entry| Q
    Q -->|Empty and eligible for final review| F[Final approval and export]
    Q -->|Authorised no-bid| N[Stop bid dispatch and fence late writes]
```

The graph is conceptual, not deployable Dagu YAML. Each repeated child queries current readiness **inside** its iteration. The controller branches on typed output, not on model-generated commands or a one-time static array. The application computes eligibility/FIFO; Dagu decides when to call the query and dispatch, handles repeat bounds and invokes the child. At blocked-only state it yields instead of polling. An empty list requires final readiness checks. No-bid is a valid separately authorised terminal disposition.

Use a separate asynchronous Dagu approval run (or tested equivalent) for nonblocking dependent review, so a synchronously waiting child cannot prevent the outer loop from advancing. This is a PoC hypothesis. The application persists approval request and blocker before Dagu enqueues; run identity is correlated and duplicate launches reconciled. A rejected gate may terminate its own workflow, so explicit decision/status reconciliation is required. Human-triggered Dagu re-entry is sufficient for MVP.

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
| Terminal | Stop bid dispatch; any Learn run separately authorised |

No opaque application process_entire_rfp(), autonomous sub-agent fanout or hidden retry loop.

## 6. Context engineering and AI execution

The context engine is a deterministic application module shared by all named tasks. AI-01..AI-14 cover intake interpretation, profiling, commitment feasibility, solution evolution, response planning, scope reconsideration, context validation, answer/revise, semantic review, scope consolidation, WP reconciliation, narrative synthesis, learning diagnosis and evaluation.

For each task:
1. Bind approved task ID, mode, prompt, skills, model profile, recipe, schema and limits with exact revisions.
2. Select mandatory inputs (source/mandate/envelope, dependencies and applicable rules); retrieve ranked optional knowledge using metadata/FTS, scope and related evidence; deduplicate, filter superseded or unauthorised content and fit budget without dropping mandatory evidence silently.
3. Produce a context package plus manifest: exact selected items, revisions, reasons, dependencies, retrieval decisions and size estimate. Include relevant current feedback, not full previous conversation.
4. Dagu invokes AI-07 or uses an exact still-valid validation. A bounded request for additional evidence triggers deterministic retrieval and a revalidation step; unresolved conflict or missing mandatory input blocks/escalates.
5. Dagu invokes the named substantive task once via Claude Code. Check structured result, evidence, candidate references and semantic review (AI-09 or permitted human equivalent). Publish only with necessary business authority.

Resolve prompts/skills/model per task, not per entire RFP. Use fresh sessions by default; session resume is explicit and bound to unchanged context. The CLI adapter must honour the existing subscription, official automation/authentication support, quotas, model profile and permitted tools without API-key fallback; control ambient instructions, memory and unrelated workspace access. Test native Dagu harness versus thin one-call wrapper. Record available token counts, latency and attempts, explicitly mark missing counts unknown.

## 7. Human operating model and feedback

The MVP includes a **thin RFP web workspace** rather than requiring reviewers to navigate Dagu logs. Dagu UI remains for workflow operators and native approval gates if selected. Documents and CLI remain accessible.

| View | What humans do |
|---|---|
| RFP overview | Inspect bid viability, coverage, processing status, blockers and pending decisions |
| Section/question detail | Read source, candidate/accepted answer, revision diff, assumptions, unique WPs, role effort and dependencies; submit feedback or staged correction |
| Context inspector | See selected evidence/rules, retrieval reasons, used/declared-used references, validation and task binding |
| Feedback inbox | Review human/AI/code findings, evidence, classification, owner, linked changes and disposition |
| Approval inbox | Review exact candidate, diff, scope/impact, authority and evaluation; make or navigate to one governed decision |
| Impact view | See potentially stale scope/question/scenario and reasons from index |
| Delivery/commercial | Examine conditional scenarios, estimates/ranges, capacity, timeline, pricing, offer eligibility and final exports |

A typical question view comprises source question and requirements, proposed answer, assumptions and unresolved boundaries, linked canonical work packages, context/evidence, open findings and revision history. The user can submit free-text feedback with optional suspected issue type and evidence. They are not required to diagnose an AI failure. Simple forms, Markdown rendering, tables and revision comparison are sufficient.

### 7.1 Human input contracts

- **Submit feedback:** actor, target artifact/revision, observation, optional suspected class/severity/evidence; durable feedback ID and links to context/execution if available. A stale historical comment remains historical; it does not amend the latest answer.
- **Stage correction:** exact base, proposed diff/content, material rationale; candidate digest, review requirements and impact preview. Direct editor/Git modifications follow the same import and validation contract.
- **Decide:** request ID, exact candidate digest and relevant base, current review attempt, actor/authority, approve/reject/request-changes and rationale. Native Dagu gate response is not business publication. Record validated decision and separate publication receipt; reject stale or unauthorised attempts.
- **Clarification:** preserve client document/mandate and authority; route as source change, not automatic accepted assumption.
- **Start/resume/cancel:** explicit authorised human execution action via Dagu; the application checks controller admission and fencing. No background UI dispatcher.

Use one decision path per pending gate: native Dagu approval with a link from workspace evidence, or tested human-initiated Dagu decision adapter. Phase 0 selects the interface; no competing approval store or buttons with different effects. Protect source and commercial data per viewer. A UI read must not execute a task.

### 7.2 Correction and learning are separate outcomes

Example: the reviewer reports that Q-08 rev3 omitted an existing migration reconciliation guideline.

1. Store one FB record with target revision, manifest, relevant guideline and observation.
2. Diagnose absent knowledge versus failed retrieval versus supplied-but-ignored evidence, reasoning or task contract.
3. Dagu runs targeted current-bid correction and review; publish using the ordinary answer/WP update contract.
4. Separately stage a proposed reusable change to context selection (or knowledge, prompt, skill, validation rule, model profile as causally appropriate). Preserve exact base and rationale.
5. Dagu replays baseline/candidate on original failure and held-out control, evaluates correctness, retrieval relevance, effort and available token data.
6. Human approves exact evaluated change or rejects it. Only approved promotion affects applicable future contexts and triggers indexed impact review. Rejection leaves old policy unchanged and does not undo a valid bid correction.

No automatic promotion from feedback, no duplicate guideline when the real issue is retrieval, no reflection call for every cosmetic edit.

## 8. Delivery and commercial architecture

The answer may propose work and role-level effort with assumptions, maturity, ranges and dependencies. Several answers can reference one canonical WP; do not aggregate answer-level estimates as independent work. Record discovery objectives/decision gates and distinguish effort, duration, capacity and FTE. Do not equate business definitions left for delivery with bounded scope.

Consolidate WPs and assumptions under reviewed authority. The delivery module calculates a deterministic bid-level schedule, role staffing and capacity warnings using dependencies and calendars. The commercial module applies rate/pricing policy, conditional or optional scope, costs and margin. Publish a coherent scenario from matching input fingerprints; keep numeric estimate distinct from qualification/commitment eligibility. Changed assumptions, new design or client clarification can invalidate a scenario or require authority reassessment even when numeric inputs are unchanged.

Final narrative and export reference the approved immutable baseline only. A complete answer list or computable conditional price is not proof of a supportable fixed-price offer. If client approvals, rework and undefined requirements create unbounded or ineffective qualifications, the system must flag the incompatibility and obtain human disposition; no-bid preserves residual work without forcing fictitious completion.

## 9. Reliability, observability and security

One active controller per RFP (MVP defaults to one active bid run), exact epoch/fencing and idempotency key, one controlled writer. Distinguish a valid pending business state from infrastructure failure. Bound retries, retrieval and iterations; limit exhaustion is explicit incomplete/failure, not success. No-bid fences late writes and cancels/yields safely; an authorised isolated Learn run cannot reopen the bid. On late clarification, explicitly re-enter Dagu, query actual current work and revise only affected content.

Capture run, step, attempt, task and configuration IDs; context selected/retrieved/used, candidate/committed refs; human decisions, failure and receipt IDs; latency, token/usage where exposed and human correction effort. Benchmark cost/quality against a comparable broad-context/manual baseline; unknown metrics remain unknown, not zero. Progress UI renders verified business projections, operator UI displays execution logs.

Agent processes read authorised inputs and write staged candidate outputs only. Don't give them Dagu approval/launch credentials, ledger/approved repo write access or general unrelated source access. Enforce permissions outside prompts. Keep protected original and client-sensitive knowledge scoped; separate human business authority from operator capability. Validate actual Dagu auth, roles/licence, subscription automation and rate limits during Phase 0.

## 10. Implementation and validation

The companion specification contains 14 numbered PoC tests and 107 acceptance criteria; these remain the authoritative test inventory. The PoC is small and deliberately adversarial, not an RFP product prototype. Use synthetic doc fixtures, actual Dagu, simulated AI outcomes for most paths, a few real subscription CLI calls, and inject faults. Capture executable definitions, pinned versions, run/attempt IDs, exact envelopes, manifests, approval/receipt refs, pass/fail and known limitations.

| PoC focus | Evidence required |
|---|---|
| POC-01..03 | Dynamic nested repeated subworkflows, typed refs and branches, FIFO/reopened scopes, explicit convergence |
| POC-04 | Programmatic context, cheap-model validator loop, exact reuse and indexed impact |
| POC-05..06 | Detached nonblocking approval, rejection/revision, durable correlation and re-entry |
| POC-07..08 | Retry/recovery, controller fence and terminal no-bid |
| POC-09..10 | Separate governed learning replay and actual Claude Code subscription/session/config/usage behaviour |
| POC-11..12 | Human authority, observable execution, late clarification and commercial eligibility |
| POC-13..14 | Thin human input/read/decision interface, protected ledger and rebuild/recovery |

After a successful architectural gate, build a vertical slice: document ingestion and plan, shared domain operations and thin reviewer views; nested generation/revision and human-governed learning; delivery/commercial reconciliation and final approval/export. All three are MVP capabilities, not later optional features. Preserve extension boundaries for new retrieval technology, alternate model adapter, richer collaboration, finer scopes, additional formats and parallel execution.

The earlier Meridian walkthrough and fixed-price undefined transformation case are design evidence only. Re-run them with real execution traces before deployment. An unsupported mandatory interaction, orchestration, auth or recovery contract requires an explicit design decision before implementation, not shifting orchestration into Python.

## 11. Open decisions and non-goals

| Decision | Treatment |
|---|---|
| Exact Dagu release and loop/output/approval syntax | Pin a release and test actual behaviour |
| Native Claude harness vs thin CLI adapter | Prefer smallest supported one-call approach with controlled context and structured output; prove subscription use |
| Native gate link vs integrated decision adapter | Select one human decision path after PoC |
| Publication journal/pointer/index mechanics | Validate fault recovery, coherent backup and authority enforcement |
| Web framework and exact layouts | FastAPI/server-rendered HTML/HTMX as replaceable defaults; simple review forms/views first |
| Token/model budgets, permission and retention policy | Set against real pilot, provider and organisation constraints |

Do not build enterprise multi-tenancy, graph/vector infrastructure, a distributed scheduler, rich collaborative editing, autonomous approval, fine-tuning or full execution of the future client project. The design prioritises a small complete system that can generate, challenge, revise and improve a bid under human control.

**Normative cross-references:** functional specification v0.10 §§3–4 (architecture and storage), §6.3 (task contracts), §8 (feedback/learning), §9 (dependency and readiness), §§10–12 (delivery/commercial), §13 (orchestration interfaces), §14 (human interaction), §16 (acceptance and worked cases), §17 (Phase 0 and MVP). No live integration, token efficiency or runtime security claim is made by this design.

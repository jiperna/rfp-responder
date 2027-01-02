# Agentic RFP Responder
## Product, functional and technical specification

**Version:** 0.32 — authorised answer inputs and assumptions
**Date:** 31 December 2026
**Status:** v0.32 revised specification; prior v0.14 reference evidence retained as historical; v0.15–v0.32 changes require validation; actual runtime, semantic, human and pilot validation outstanding.
**Audience:** Product owner, solution architect, delivery team, bid managers, commercial reviewers and implementers

---

## Reader guide — the system we are trying to build

Imagine a bid team responding to a long RFP for a consulting, business transformation, discovery or implementation engagement. The client provides requirements, instructions, annexes and clarifications; the responder provides capabilities, evidence, methods, guidelines, assumptions, bid mandate and rates. Some business definitions may intentionally be produced only during delivery. Today an experienced team repeatedly reads these inputs, proposes a coherent solution, writes responses, estimates work, reconciles schedule/price and revises earlier work when requirements or decisions change. The goal is to automate the repetitive parts of that cycle while preserving the team's judgment, control and ability to inspect every decision.

**This is a document-first, human-governed bid engineering and commitment-assessment system, not simply an RFP writing assistant.** Its purpose includes determining whether a defensible offer is possible at all. A reasoned human-authorised no-bid is a valid outcome, even if proposal generation is incomplete. It produces technical and business responses, a compliance matrix, framing assumptions/unknowns, unique work packages with role-level estimates, a conditional delivery timeline and a commercial proposal from the same evolving solution envelope. It does not carry out the actual future engagement, guarantee an undefined scope, or submit bids autonomously. A reader can inspect and edit structured Markdown/YAML, compare Git revisions and use a thin domain-specific RFP review workspace; operators use Dagu for execution control. No rich document editor or custom workflow designer is required.

### The three product capabilities

1. **Generate a defensible bid.** Understand the RFP, propose an initial solution envelope, decompose it into sections and questions, and iteratively elaborate it. Record what is known, proposed, assumed, deferred to discovery or blocking. Answers refer to canonical work packages so repeating a question does not duplicate work.
2. **Engineer the smallest sufficient context.** Use conventional code and a searchable index to select the applicable mandates, source fragments, decisions, assumptions, guidelines, related work and prior feedback for each agentic task. Interpret and tag sources once at intake, use the index to select candidates, then create a compact, reviewable section context using AI. Reuse it across fresh answer sessions; apply a lightweight semantic check only when triggered by material change, findings or the task policy. Record exactly what was selected, retrieved, declared used and why. Do not send the whole repository or replay the conversation by default.
3. **Improve and revise selectively.** When a definition, assumption, architecture decision, known fact or approved rule changes, expand its scope and explicit dependency links to identify the work that may be stale. Use one derived worklist of scopes requiring work, review all affected members and regenerate only those that need it. Capture human and AI feedback, distinguish source gaps from retrieval failures, and apply reviewed corrections to the current bid.

### How to picture the runtime

Dagu is the sole workflow execution controller for MVP Generate and Revise, with Dagu-owned outer scope loops, inner question/member loops, individual agent invocations, retries, gates, re-entry and cancellation. The application supplies bounded domain commands and typed business readiness results over a single derived scope worklist; it never launches the next scope/question/AI call or runs an independent orchestration loop. One local application/CLI performs deterministic document conversion, retrieval, relationship indexing, validation, worklist state, calculations and controlled publication. Agentic interpretation—not format parsing—identifies business requirements and response structure. The canonical orchestration steps (§13.1), named task catalogue (§6.3) and shared runner (§6.3.2) link every model invocation to its prompt, skills, context recipe, model profile, output and review policy. Dagu exchanges small typed control results and artifact references, not business documents; its loops re-query current readiness from the application (§13.2). Markdown/YAML and Git are authoritative for business content; SQLite relational is a rebuildable relational projection, separate from a protected durable operational ledger. A thin web workspace exposes review, context/evidence, feedback, approvals and impact through the same bounded application interfaces as the CLI; it never schedules business work. Authenticated Claude Code via the official CLI is the intended model runtime without an API key, subject to verified plan support and quotas. Human approvals are separate from agents. Initial, resumed and potentially stale scope work use the same path. A blocked scope stays visible while unrelated ready members/scopes can proceed. When all required Tier 1 units are current and reviewed and scenario inputs are ready, calculate delivery/commercial scenarios, activate dependent Tier 2 work, and return to the same loop if changes occur. After required in-scope outputs, qualifiers and sign-offs are satisfied, export the responder baseline with any manual-only questions clearly handed off; final bid assembly and submission remain outside the responder. An authorised no-bid stops processing without forcing that checklist or list to complete.

### Reader tips

- For the product vision, target users, value, success metrics and product scope, start with §0 (PRD); for the detailed product boundary and principles, read §§1–3 and §17. Sections 3.1–3.3 are the integrated solution architecture, §4 defines storage/publication, §13 the execution interfaces, and §14 the reviewer workspace and human-input contracts.
- For the business workflow, uncertainty and context selection, read §§5–8. The end-to-end walkthrough and labelled feedback diagram follow §5.2; §5.1.1 distinguishes source conversion from AI interpretation; §6.3 is the definitive catalogue and execution contract: 13 MVP tasks plus two deferred learning tasks.
- For the single worklist and change propagation, read §§9.3–9.4; §13 defines the canonical orchestration sequence, Dagu-owned loops and typed handoff contracts, including approval/yield, controller fencing and publication receipts. §16.3 replays both cases at that boundary; the Phase 0 PoC checklist (§17) records the runtime tests still to be performed.
- For estimation, FTE, delivery and commercials, read §§10–12.
- For concrete examples rather than abstract rules, read §16.1 (regional onboarding/change and learning) and §16.2 (fixed-price transformation with undefined scope, client approvals and no-bid), alongside §16 (tests).
- Examples are synthetic and field names, limits and implementation choices are proposals; requirements stated as MUST/shall and the acceptance scenarios define expected behavior. The theoretical replay is evidence about the design and arithmetic, not live model/runtime performance.

## 0. Product requirements document (PRD)

This product-level section explains the business objective, target users, intended value and measures of success. It is intentionally technology-independent; the functional and technical sections that follow specify the mechanisms and acceptance tests. It does not claim that the product exists or that the proposed benefits have been measured.

### 0.1 Product vision and outcome

Enable bid teams to turn complex, incomplete and evolving RFPs into defensible, coherent technical, delivery and commercial proposals with less repetitive effort, while retaining human judgment and improving how available expertise is applied over time.

The product is a **bid-engineering and commitment-assessment application**, not a document generator or general-purpose agent platform. Success includes an early, evidence-backed and authorised decision to pause, qualify or decline an opportunity when client requirements or commercial risk cannot responsibly be met. The goal is not to maximise the number of submitted bids.

Three product outcomes have equal importance:

- **Better bids:** truthful, coherent, appropriately bounded responses, work packages, estimates, schedules and commercial proposals supported by evidence and authority.
- **Lower effort:** less human research, duplicated work, context consumption and correction effort, without sacrificing quality or transferring hidden costs to review.
- **Continuous improvement:** diagnosed failures and validated, human-approved improvements benefit subsequent work, including independent opportunities where applicable.

### 0.2 Problem and business opportunity

| Problem today | Business impact |
|---|---|
| Requirements, mandates, reference material and responder expertise are distributed across many documents | Expensive searches, repeated reading and inconsistent grounding |
| Teams draft in parallel with differing interpretations and evolving solution decisions | Contradictions, duplicated scope, late rework |
| New client clarifications and earlier design changes affect previously written content | Manual impact investigation or full regeneration |
| Technical promises, work breakdown, schedule and pricing are developed separately | Unsupported or inconsistent commercial commitments |
| Business definitions are intentionally deferred, but clients may expect fixed price, retained approvals or rework | Hidden uncertainty and unbounded exposure |
| Knowledge and lessons exist but are not selected or applied at the appropriate moment | Repeated errors despite available expertise |
| Generic AI sessions lack controlled task context, reliable provenance and governed revision | Excessive context, inconsistent output and difficult review |
| Bid and delivery feedback is not systematically converted into tested improvements | Expertise remains fragmented and recurring failures persist |

The opportunity is to coordinate and govern available intelligence across the whole bid lifecycle. The product does not claim unique ownership of the underlying intelligence: existing skills, models, knowledge and methods can be used by other tools, and externally developed capabilities may be valuable inputs.

### 0.3 Target users and jobs to be done

| User | Job and desired outcome |
|---|---|
| Bid manager/opportunity owner | Understand status, gaps, priorities, viability and outstanding decisions; coordinate review and submit an approved proposal or no-bid report |
| Solution architect | Develop and maintain a coherent evolving solution, revisit changes and align dependencies |
| Business/domain SME | Assess interpretation, facts, scope, methods, unknowns and evidence; contribute corrections and expertise |
| Delivery lead | Validate unique work packages, role effort, ranges, timeline, discovery and external dependencies |
| Commercial owner | Assess price, qualifications, assumptions, terms and residual exposure; approve only authorised commitments |
| Context reviewer | Diagnose bid-local context failures and review proposed mapping/guideline corrections |
| Reviewer/approver | Inspect exactly what is being approved and why, with impact and supporting evidence |
| Operator | Run, resume and diagnose the process without owning business decisions or bypassing authority |

One individual may fulfil multiple roles in the MVP. Users should not need to understand agent sessions, prompt windows or workflow internals to review bid content.

### 0.4 Target use cases and first customer boundary

Support discovery, consulting, business transformation and implementation, not just software development RFPs.

| Use case | Target product behaviour |
|---|---|
| Mature implementation requirements | Propose credible solution, answers, role effort, dependencies, schedule and coherent price |
| Discovery-led or mixed-maturity engagement | Explain what is known, what deliberately remains for delivery, discovery deliverables and gates; bound assumptions without inventing definitions |
| Complex interdependent workstreams | Evolve shared solution, reconsider affected sections and reconcile work, dependencies and qualifications across the bid |
| Fixed-price with deferred business definitions, retained approvals and rework | Assess interaction of terms, distinguish cost forecasts from binding obligations, flag unbounded exposure, seek effective qualifications or authorised no-bid |
| Evolving/amended opportunity | Preserve and assess new inputs; selectively revise affected answers and derived estimates/commitments |
| Subsequent independent opportunity (post-MVP) | Potential reuse through separate capability/skill mechanisms; no MVP requirement |

The initial pilot is a trusted bid team, agreed sample domains, languages, source/output formats and limited concurrent operation. The product must handle meaningful material changes and uncertainty even when a representative bid is small. See §2 and §17 for the technical scope and rollout; a multi-tenant offering or broad format coverage is not required initially.

### 0.5 Core capabilities and differentiation

| Capability | User-visible outcome |
|---|---|
| Understand | Structure RFP inputs, mandates, facts, constraints, requirements, coverage and unresolved questions with traceable sources |
| Design | Develop and evolve a solution at the justified maturity, explicitly distinguish assumptions, unknowns and delivery-time decisions |
| Respond | Produce grounded answers and supporting delivery commitments with relevant, bounded task context |
| Reconcile | Align solution, responses, canonical work, role effort, timeline and commercial calculations; avoid double counting |
| Adapt | Locate affected content using applicability and recorded dependencies, prioritise active work, revisit stale scopes without blanket regeneration |
| Correct | Capture and resolve feedback, revise the current bid and activate only authorised changes |

Commitment assessment and human review cut across all six capabilities. The value comes from systematically applying, coordinating, evaluating and improving available intelligence across a complex bid lifecycle. Individual models, prompts, knowledge and skills may be freely usable by other applications subject to their own access and licensing constraints; their existence is not an exclusive product differentiator. Even an excellent skill does not itself maintain evolving business state, resolve cross-section scope changes, reconcile commercial commitments, or govern publication and traceability.

**Product boundary:** solution design comprises business design (capabilities, requirements, processes, functional behaviour and operating model where applicable) and technical design (components, architecture, data, integration and technology where applicable). Delivery design owns discovery/definition/implementation activities, execution responsibilities, canonical WPs, estimates, dependencies and timeline. Commercial owns rates, price, contractual conditions, qualifications and commitment feasibility. These areas exchange versioned references and findings bidirectionally; delivery or commercial constraints can trigger solution reconsideration without becoming part of solution design.

### 0.6 Current-bid correction and externally supplied skills

The MVP corrects the current RFP; it does not learn reusable guidance or improve its own policies. All client and responder knowledge is supplied as ordinary authorised input for the bid. Human and AI feedback can reveal absent evidence, incorrect source-to-section or tag mapping, selection omissions, weak synthesis, ignored evidence, flawed reasoning or estimation. Correct the current answer, source interpretation, fact or exact bid-local mapping/link as applicable under existing human authority, and revisit affected work. AI-13/14, generalised lessons, guided learning and replay/promotion workflows are deferred. Do not equate adding more context with better selection.

Task definitions can reference existing reusable skills from outside this system; they remain non-exclusive declarative instructions, not an RFP-specific asset format. The MVP resolves approved skill files with the task prompt and model and records the actual binding for traceability. It does not manage skill versions or promotion, cross-framework import/export, reusable knowledge, global taxonomies, cross-bid learning or independent bid transfer experiments. Skill or method defects can be recorded for external manual follow-up. Future work may build reusable capabilities using a separate mechanism; no MVP dependency on that mechanism.

### 0.7 Human experience principles

- Human review by design: every answer and its complete supporting package (coverage, evidence, assumptions, design contributions, work/estimates/dependencies and findings) receive recorded substantive human review before acceptance. AI review assists but cannot substitute for this. Batch within section checkpoints, record per-unit/component dispositions and route material decisions to the authorised owner; do not make six independent approval workflows.
- Progressive elaboration: permit compatible independent work without pretending all definitions are final; clearly distinguish blocked, stale, draft and accepted.
- Explainability: show evidence, applicable assumptions, selected context, generation/estimate basis and impact of material changes.
- Human control: feedback, proposed correction, approved decision and published revision are distinct.
- Minimal interruption: approval waits block dependent commitments, not unrelated work.
- Document accessibility: people can inspect and stage changes to the records outside the application.
- Simplicity: domain review UI for the bid team; execution controls for operators. No required prompt engineering expertise.

### 0.8 Product success measures and evaluation

Do not claim improvement from a larger knowledge base, increased number of generated answers, or token saving alone. Quality, end-to-end human effort, uncertainty integrity and correct authority remain primary. Compare representative bids or matched task cases under comparable scope maturity, domain, complexity and acceptance rubric; separate baseline shared preparation effort, correction, review, validation costs. Set numeric targets with product owner after measuring a representative baseline rather than inventing targets now.

| Dimension | Candidate metric |
|---|---|
| Productivity | Human preparation, review and correction hours per accepted proposal/qualified opportunity |
| Responsiveness | Elapsed time to first reviewable and final approved outcome; separate waiting on client/human decisions |
| Quality | First-pass acceptance, material findings, correction effort, rubric assessment |
| Consistency / coverage | Contradiction rate, unresolved requirements and explicit authorised dispositions |
| Adaptability | Time/effort to incorporate a material clarification; fraction of affected work correctly identified and unrelated work preserved |
| Traceability | Material claims and work/price commitments with supporting evidence and current authority |
| Feedback and correction | Resolution time, accurate affected-scope identification and human correction effort |
| Context efficiency | Total observed tokens and model calls per accepted answer and per bid (including validation, repair and shared work); report missing telemetry as unknown |
| Commercial integrity | Unsupported commitment/qualification failures found prior to approval, and stage of detection; no-bid appropriateness reviewed rather than penalised |
| Usability | Time to find evidence, review a candidate, submit feedback and resolve decisions |
| Knowledge governance | Unauthorised permanent changes or confidential cross-client leakage: zero permitted |
| Delivery feedback | Estimate actuals versus approved, comparable basis where available; do not infer accuracy from missing delivery data |

Use existing benchmarks and acceptance criteria (§15–16), preserve comparable baseline/candidate configurations and record human assessment. Product success is demonstrated by improved accepted outcomes and lower total effort, not by mechanically maximising approval or proposal rate. A defensible no-bid is a completed decision journey, not a failed answer or successful offer.

### 0.9 MVP product completion and non-goals

The MVP is useful when a bid team can:
1. Take a representative RFP from intake through internally approved technical, delivery and commercial proposal with verifiable evidence, assumptions, estimates and linked dependencies.
2. Handle discovery-led and mixed-maturity requirements, conditional delivery and material uncertainty without fabricating definitions.
3. Detect untenable commercial commitments and reach an authorised qualification, pause or evidence-backed no-bid.
4. Incorporate late context/clarification changes and revise affected content without unnecessary whole-RFP regeneration.
5. Provide and resolve reviewer and AI feedback, inspect context and outcomes, and approve exact material changes through a usable review interface.
6. Resolve feedback through reviewed current-bid corrections, including evidence and source/context mapping fixes, with no cross-bid leakage.
7. Reconcile estimates, timeline, price and narrative from a coherent current baseline and show appropriate recovery from interruptions.

Non-goals: autonomous client submission, acceptance of contractual terms or uncontrolled approvals; executing the future project or substituting assumed definitions for discovery; general-purpose agent framework, organisational intelligence ownership/marketplace, autonomous training or skill curation, exhaustive format/industry coverage, enterprise-scale collaboration and integration. Use existing tools and capability libraries where appropriate. MVP release requires the journeys above and the detailed functional/runtime tests, not simply a generated document or a positive theoretical example.

### 0.10 Product evolution

| Stage | Product emphasis |
|---|---|
| MVP | Governed end-to-end response, context efficiency, selective revision, human review and current-bid correction |
| Further operational adoption | Multiple teams/opportunities, shared external capability repositories and streamlined client amendments, richer reviewer collaboration |
| Broader cross-bid insights | Analyses of recurring problems, knowledge gaps, review effort, assessment and estimation patterns across authorised datasets; better evaluation suites |
| Delivery feedback | Integrate approved historical delivery actuals, acceptance and rework experience into methods and estimation calibration |

The long-term value includes accumulating transferable organisational expertise, but neither the RFP product nor its framework has exclusive ownership or use of that intelligence. Other applications can consume, improve and contribute to the same approved assets. Extend only when evidence of value warrants it; preserve the document, scope, configuration, evaluation and approval contracts now.

---

## 1. Executive summary

Build a solution-driven, document-first, human-governed agentic system that turns a request for proposal (RFP), its supporting material, client mandate and responder knowledge into an internally consistent technical, delivery and commercial proposal.

The system shall establish an initial shared, explicitly provisional solution envelope before detailed response generation, then progressively evolve it through question/section findings, client clarification and feasibility review. The goal is a coherent, commercially defensible proposal at the level of definition justified by available information, not a fully specified solution before answering. Known commitments, proposed direction, bounded assumptions and business definitions intentionally left to delivery shall remain distinguishable. The responses, delivery estimate, schedule and commercial proposal are views of that solution, not independent inventions. The system shall decompose the RFP into sections and individually manageable response units, prepare a small relevant context for each unit, generate the content and its structured delivery implications, and maintain traceability across requirements, source evidence, assumptions, facts, work packages, estimates, schedule and price.

The MVP has three equally essential product pillars: **bid generation**, **dynamic context engineering**, and **human-governed continuous improvement**. Its distinguishing capability also includes **incremental regeneration**: by indexing explicit dependencies, the system identifies the impact of a changed requirement, assumption, fact, approved guideline or work package without asking an LLM to reread the entire RFP. One derived list of scopes requiring work drives initial processing and reconsideration alike. Applicable changes conservatively mark the affected scopes potentially stale; explicit dependencies also catch impacts outside them. Only content requiring revision is regenerated; every affected scope receives a recorded disposition. Deterministic calculations handle delivery scheduling and commercial aggregation.

The system shall improve through observed failures, reviewer feedback and delivery experience, but **no permanent knowledge, guideline or context-policy change may become active without explicit human approval**. Agents can propose changes, not authorize them.

Assess the requested commitments before investing in detailed generation, and revisit them as facts, scope and commercial terms change. Distinguish an internally coherent conditional delivery estimate from a supportable client-facing commitment. Neither assumption approval, completion of answers, nor numerical feasibility can substitute for evidence that required scope, acceptance and risk allocation are supportable. A human may authorise targeted diagnostic work, a permitted qualification, a pause or a no-bid; agents must not manufacture compliance.

### 1.1 Agreed architectural direction

- **Iterative solution envelope:** approve the initial direction and permitted uncertainty, not a completed design. Replan affected sections, questions and WPs whenever material findings arise, throughout generation and feasibility review. Independent work may continue using compatible provisional inputs. Support discovery, consulting, business transformation and implementation, including mixed workstreams.
- Document-first storage: Markdown with structured YAML metadata; original files retained as evidence; Git for version history.
- SQLite relational metadata and dependency indexes are derived from documents, not the business source of truth.
- Dagu orchestrates nested, resumable workflows and execution around application-owned human review. Orca ADE is optional for interactive development, not a required production orchestration component.
- Claude Code executes agentic tasks with the responder's authenticated subscription, without requiring an Anthropic API key. Model selection is configurable. The runtime adapter checks authentication and respects plan limits; it does not bypass billing or rate limits.
- Deterministic preparation runs before agentic tasks. AI interprets and tags source fragments upstream and synthesises a compact context baseline per section. Fresh question sessions reuse that baseline with exact question/evidence and latest state; cheap semantic checks are conditional (§6.6), not automatic per question. Independent output review and human feedback remain central.
- Fresh sessions per answer are the default, with controlled context carryover through section state and artifacts. Session reuse is an explicit optimization, not an implicit memory mechanism.
- Effort, schedule and price are related but distinct: estimate unique work packages in person-days/hours, derive FTE from capacity and timeline, then calculate costs and commercial values in code.
- Human-readable documents remain the operating foundation; the MVP includes a thin domain review web interface and CLI, with Dagu UI for operator control. One shared modular application, one active bid run, a single derived worklist of scopes requiring work, sequential readiness-filtered FIFO processing and a controlled writer are MVP defaults. No separate initial/revision schedulers, bespoke task prioritizer or second queue. Future finer scopes/concurrency must preserve domain contracts.

### 1.2 Design proposals vs. settled requirements

The principles above reflect the discussion. Exact field names, directory layout, IDs, numeric budgets, validation thresholds, taxonomies, approval permissions, scheduling algorithm and rollout phases below are proposed defaults to be validated in implementation. The example YAML, commands and schemas are illustrative specifications, not tested production workflows. No client data or factual commercial rates have been supplied; examples are synthetic.

### 1.3 Revision summary

Current clarification: six ordered execution boundaries share existing readiness and impact rules; an application-owned pointer admits work only in the active boundary. Human review and decisions are application-owned; Dagu orchestrates executable work and authorised re-entry. A pending required review keeps the boundary open without occupying a Dagu review run; an automatic wake-up check follows newly ready work; a potential earlier-boundary rethink pauses its current boundary under §5.2. The ST-01–20 acceptance contracts in §16.21 are not yet executed.

v0.26 specifies useful feedback context for each existing agentic task, without separate feedback contracts or mandatory additional calls. Learning diagnosis can begin before an accepted correction exists; activation still requires the existing evaluation and human approval.

v0.32 requires AI-08 to use the current internally authorised solution, applicable WPs and assumptions, with exact approvals for the relevant scope/purpose. Known material boundaries pending approval block the affected answer rather than becoming its provisional basis; client acceptance remains a separate matter.

v0.31 makes AI-05 the sole agentic WP author: AI-08 and AI-11 report significant WP findings, a human authorises any resulting rethink, and AI-05 proposes the WP revision under its existing planning contract. Authorisation to rethink is separate from approval of the resulting candidate.

v0.30 moves the first AI-03 assessment after initial solution and WP planning, with reassessment after delivery/costing, and defers AI-13/14 and learning/reusable-improvement workflows beyond MVP. Current-bid feedback, correction and authorised source/mapping changes remain in scope.

v0.29 adds an independent adversarial intake-review task (AI-15), comparing original source batches with their interpretation and classifications before they drive solution planning. AI-09 retains its existing output-review responsibilities.

v0.28 defines AI-07 as an adversarial reviewer of proposed section context before human review, with full and targeted checks under the same task contract and escalation for insufficient evidence or uncertain impact.

v0.27 clarifies that a separately requested additional team is assumed to be for work outside the committed outcome unless the RFP or a reviewed bid decision establishes an allocation. Material ambiguity requires a clarification or explicit assumption; overlapping capacity is allocated and priced consistently.

v0.25 makes feedback an explicitly versioned context input to existing agentic task contracts, and distinguishes initial full-inventory planning from targeted reconsideration without losing plan coverage or relevant constraints.

v0.24 distinguishes client-requested staff-augmentation billable time from the 80% productive-effort conversion used for responder-estimated outcome work. Pure staff augmentation does not require estimating the client's output or discounting requested billable time.

v0.23 requires each material WP effort dimension to be bounded by an explicit linked assumption and treats relevant bounds as candidate offer commitments, subject to authority, client terms and review. It does not imply client acceptance or guaranteed change control.

v0.22 makes the identified-requirement inventory complete and compact without losing material details, and specifies bounded AI-05 planning and consolidation of a reviewable initial WP set. It does not claim that intake found every source requirement or that model summaries preserve meaning without review.

v0.21 distinguishes productive WP effort from contracted billable team time and adds human-guided team formation after initial delivery planning, including continuity, skill, deadline and capacity trade-offs. Historical arithmetic remains illustrative; runtime and semantic evidence are outstanding.

v0.20 clarifies solution-led WPs as the canonical proposed delivery and estimation model, with broad WP-level sizing, intended deliverables, requirement/solution provenance, a question-level completeness pass and delivery feasibility feedback. It also supports a single capacity-based WP for staff augmentation and mixed outcome/team requests. Existing review, authority and selective-revision boundaries continue to apply.

v0.18 defines the answer candidate contract, rationale and exact human approval of assumptions, traceable estimate basis tied to work and deliverables, complete human review with component-level dispositions, selective repair and acceptance tests (§16.9). v0.17 simplifies engagement classification to one RFP-level set of applicable types with rationale, drives AI-04 instructions deterministically, separates business/technical solution design from delivery and commercial ownership, and adds acceptance conditions (§16.8). No workstream-level classifier or new agent/service. v0.16 formalises context-affinity partitioning, tag consolidation, independent response/processing/delivery structures and revision-aware sharing of section baselines; adds the capability-oriented worked scenario and test conditions (§16.7). No new agentic task, queue or retrieval engine. v0.15 narrows retrieval to RFP-local tags, response-section mappings and exact links; removes automated text/similarity retrieval, reusable knowledge and skill lifecycle from MVP; preserves reviewed section context, deterministic execution, human review, bid-local improvement and all proposal business objectives. Earlier v0.14 test evidence is historical (§16.5–16.6).

### 1.4 Terminology

- **RFP:** procurement request and related instructions, annexes, spreadsheets, clarifications and mandates.
- **Response unit:** smallest independently generated and reviewed deliverable: an answer, paragraph, narrative section, table, compliance row, summary, diagram specification or other content block.
- **Section:** client/content container for related units that share a context pool and operational state.
- **Applicability scope:** actual business impact boundary of a definition, unknown, assumption, component, decision or guideline, separate from candidate source relevance. MVP selectors cover one RFP or a list of its sections.
- **Processing scope:** canonical unit of scope reconsideration and worklist membership; MVP one stable processing scope per section, including consolidated narrative sections where relevant. A selector spanning several sections expands to their processing scope IDs; no duplicate execution from overlapping selectors. Finer sets of questions are a later extension.
- **Scopes requiring work:** a single derived set/list of active processing scopes with incomplete work or unreviewed applicable changes, including blocked scopes. Work may be initial generation or selective review/revision.
- **Knowledge item:** typed, versioned information (fact, requirement, assumption, decision, guideline, lesson, evidence reference).
- **Solution envelope / current solution baseline:** versioned business and technical design only (where applicable), including direction, scoped components/definitions, constraints, maturity, assumptions, unknowns and design decisions. References delivery and commercial artifacts but does not own them. Approval of a bounded direction is not approval of a fully defined solution or an offer.
- **Engagement classification:** one RFP-level set of applicable engagement types and concise evidence-based rationale; drives solutioning instructions, not processing sections, delivery workstreams or design maturity.
- **Discovery objective:** business or technical definition to be produced during delivery, linked to a deliverable and acceptance/decision gate.
- **Deferred decision:** a material choice intentionally left to delivery under authorized bounds; distinct from an unresolved bid-time blocker.
- **Clarification:** unresolved material question requiring a business or client disposition.
- **Work package (WP):** unique unit of delivery work, potentially referenced by several responses.
- **Context manifest:** exact versioned inputs and retrieval activity associated with an execution.
- **Proposal:** proposed change to knowledge, answer, assumption, estimate or delivery plan; not an approved baseline.
- **Baseline:** immutable approved set of specific document revisions used for calculation or export.
- **Stale:** formerly accepted artifact whose input or dependency has changed; not necessarily wrong, but requiring disposition.

- **Commitment group:** an evidenced relationship between requirements, constraints, qualifying assumptions and decisions whose interaction affects a commitment, not a new processing scope.
- **Exposure:** additional obligations/cost/time or responsibility borne by the responder under proposed terms; its boundedness is separate from the estimate range.
- **Bid disposition:** the authorised outcome of an opportunity (continue, pause, approved compliant offer, approved eligible qualified offer, or no-bid); distinct from task completion and submission.

## 2. Scope and stakeholders

### 2.1 In scope

1. Input ingestion, source preservation, extraction, normalization and requirement identification.
2. Shared solution definition, clarification and requirements compliance; RFP decomposition, section planning, question classification and generation ordering.
3. Deterministic context retrieval, lightweight semantic validation and on-demand knowledge search.
4. Generation of answer narrative, framing assumptions, delivery work, effort by role, delivery dependencies, and evidence links.
5. Validation, human review, versioning, section state updates, and work-package/assumption consolidation.
6. Incremental change impact analysis and targeted regeneration.
7. Indicative delivery planning, resource allocation, commercial calculation, feasibility review, compliance matrix and exports.
8. Current-bid feedback, reviewed corrections and targeted re-entry; reusable learning and promotion are deferred.
9. Execution logging, token/resource monitoring, audit and operating controls.

### 2.2 Stakeholder roles

| Role | Responsibilities |
|---|---|
| Bid manager / RFP owner | Owns scope, decomposition, strategy and submission baseline |
| Domain reviewer / SME | Validates truth, feasibility, technical responses and assumptions |
| Solution architect | Cross-section coherence, architecture decisions, work packages and dependencies |
| Delivery lead | Reviews effort, role allocation, schedule, risk and milestones |
| Commercial owner | Controls rate cards, contingency, margins, pricing approval |
| Knowledge curator | Proposes changes and checks evidence, duplication and conflicts |
| Human approver | Approves or rejects exact proposed revisions within their authority |
| Operator | Runs or restarts workflows, inspects context and handles failures |
| Agent | Reads authorized inputs and produces drafts, findings and proposals; cannot self-approve |

A person may hold multiple roles. Approval roles and segregation of duties are configurable; no agent may perform a human approval.

### 2.3 MVP target and non-goals

First deployment: one trusted bid team, one active RFP processing run at a time, discovery, consulting, business transformation and implementation RFPs (including mixed workstreams), agreed input and output formats. One person may perform multiple authorized roles. A thin domain review workspace, document/CLI access and Dagu UI are the MVP interaction surfaces. Reviewers may correct artifacts and make business decisions manually; these decisions must be structured, versioned and traceable. This is a pilot boundary, not a permanent assumption about tenants, workloads or delivery models.

The MVP must complete a coherent bid, select bounded context for each question from a current reviewed section baseline, with conditional semantic checks, estimate and consolidate canonical work, selectively revise affected content, and apply reviewed current-bid corrections to evidence and context selection. If necessary, reduce ingestion, presentation or advanced planning automation before reducing these core capabilities.

- Rich custom editor, workflow designer, enterprise SSO, distributed scheduling and multi-tenant hosting are not mandatory initially. The thin review workspace is in MVP.
- Autonomous contract acceptance, external submission, purchasing or irreversible changes are not allowed.
- No execution of client discovery, business design or project delivery is required: propose these activities and their outputs, not fabricate their results. No detailed resource-loaded project execution schedule, resource optimizer or advanced scheduling dependency support is required for MVP. Bid-level planning includes basic reproducible finish-to-start sequencing, milestones, role effort and capacity warnings.
- No separate physical file for every small record, graph database, elaborate semantic ranking, complex risk-scoring eligibility engine, learned ranker, or automatic learning from every minor error is required.
- Complex volume pricing, multi-currency optimization, automatic estimation calibration and historical data integration are later extensions.
- Perfect semantic retrieval or guaranteed complete causal provenance from an LLM is not assumed.
- No training or fine-tuning of the underlying model is required.
- Do not require a vector database, proprietary document store or paid inference API.
- No promise of automatic conversion of every possible RFP format or reliable semantic section extraction by a format parser or automatic creation of polished diagrams in every case; exceptions go to review.

## 3. Architectural components

| Component | Responsibility | Primary mechanism |
|---|---|---|
| Document repository | Authoritative source material, knowledge, responses, plans, commercial records | Markdown/YAML/JSON plus original files; Git |
| Ingestion and solution planning | Convert sources with provenance; AI interprets requirements, defines shared solution, classifies units and plans dependencies | Format readers/converters plus named AI tasks and human decisions |
| Indexer | Metadata, exact reference and relationship lookup, version lookup | SQLite relational tables, hashes |
| Context engine | Resolve recipes, retrieve/rank/budget, build manifest and context | Python, local search |
| Context validator | Conditional compact semantic QA; bounded retrieval suggestions | Smaller model via approved runtime |
| Agentic task catalogue and runner | Resolve named configured tasks, prompts, skills, model profiles, recipes, output schema and limits; execute all agentic purposes, including answers | Local application + authenticated Claude Code CLI |
| Validation/persistence | Check contracts, references, provenance, approvals and state | Python, schema validators |
| Delivery engine | Consolidate unique WPs, schedule, calculate time-phased FTE | Python scheduling algorithms |
| Commercial engine | Deterministic rollups, rates, risks and pricing | Python and exportable spreadsheet |
| Feedback and correction | Findings, current-bid correction, human review and authorised publication | Dagu, Git, versioned records |
| Orchestration | Nested execution, retries, readiness routing, logs, child workflows | Dagu |
| User interface | Review, navigate, edit and approve documents | Thin RFP workspace + Markdown editor/Git; Dagu UI for execution |
| Operational ledger and controlled writer | Durable admissions, fencing, decision receipts, publication recovery | Protected local transactional SQLite store, separate from rebuildable index |

**Conceptual execution topology (not executable Dagu YAML):** the outer loop is over current business readiness, not a fixed sequence of sections. Pending feedback and approval may be handled independently of unrelated bid work. The exact routing, generation and gate semantics remain in §13.1–13.2.

```mermaid
flowchart TD
    I[Register and interpret sources; adversarial intake review] --> P[Propose solution and WPs; assess commitments]
    P -->|Proceed| Q[Query next eligible operation]
    P -->|Authorised no-bid| N[Stop bid dispatch and fence late writes]
    P -->|Pause| W[Pause, retain blockers]
    Q -->|Scope| S[Scope pass: query next eligible member]
    S --> T[Reuse section baseline; prepare / conditional check / invoke / review]
    T --> U[Publish or stage approval / yield]
    U -->|Current scope has eligible work| S
    U -->|Close or yield pass| Q
    T -. finding .-> L[Capture feedback and stage current-bid correction]
    L --> G{Human decision}
    G -->|Approve correction| V[Publish change; index impact]
    G -->|Reject| Z[Record rejection; retain current state]
    V --> Q
    U -. pending approval .-> A[Application review request and human decision]
    A -->|Recorded decision / automatic wake if needed| Q
    Q -->|Calculate or activate| C[Delivery, commercial or activation operation]
    C --> Q
    Q -->|Material change / assessment| R[Replan, assess, invalidate]
    R --> Q
    X[Client clarification / human amendment] --> R
    Q -->|Only blocked| W
    W -->|Ready work / automatic wake if needed| Q
    Q -->|Empty and eligible for final review| F[Final approval and export]
    F -->|Material corrections| R
    Q -->|Authorised no-bid| N
```
Only authorised bid execution re-enters Q; terminal fencing and reopening requirements still apply. The application may automatically signal Dagu when committed changes make work ready, without choosing the next item or adding a second queue. The diagram depicts logical readiness transitions; the PoC tested wake-up candidates, while the production binding remains to be agreed and verified.


The component names are responsibilities, not a requirement for separate services. A single local application/CLI with cohesive modules is preferred for MVP. Dagu owns execution sequencing, including outer/inner loops, AI context-validation/review/repair calls and approval routing; it does not own business state. The local application never acts as a second workflow controller or dispatches the next scope/agent. Its model adapter may invoke exactly one authenticated model task only when explicitly commanded by Dagu. It may keep execution logs and run artifacts; the repository retains authoritative documents, context manifests and approval evidence independently of run-history retention.

### 3.1 Deployment and logical architecture (normative MVP boundaries)

Use a **document-centric modular monolith**: one shared Python package and local workspace, a thin web process and CLI adapters, Dagu as the only execution controller, and the authenticated Claude Code CLI as an external single-task runtime. Component names describe responsibilities, not services. A single trusted team and one host suffice; no queues/brokers outside Dagu, custom scheduler, distributed worker fleet, agent framework or persistent agent per task.

```mermaid
flowchart TD
    H[Human reviewer or operator] --> W[Thin RFP review workspace]
    H --> O[Dagu operator UI]
    H --> E[Editor or CLI: staged edits]
    W --> I[Shared typed application interfaces]
    E --> I
    W -->|Explicit operator control| D[Dagu execution controller]
    I -->|Automatic wake-up check after ready-state change| D
    O --> D
    D -->|Bounded commands and typed results| I
    I --> M[Python modular domain application]
    M --> B[Versioned business documents and Git]
    M --> P[Rebuildable SQLite search and relationships]
    M --> L[Protected durable operational ledger]
    M -->|Exactly one task on explicit Dagu invocation| C[Claude Code CLI]
```

| Logical layer | Responsibilities | Boundary |
|---|---|---|
| Interaction adapters | Server-rendered workspace, document/CLI import, Dagu command I/O | Validate request shape, identify actor, return view model/result; never decide business eligibility or run a hidden workflow. |
| Application operations | Bounded command/query interface, permission and input revision checks, candidate staging, publication and receipt lookup | Reuse existing OP inventory and schemas (§13); no opaque generate-entire-bid, review-all, auto-promote or run-next commands. |
| Domain modules | Documents/sources; solution and commitments; readiness and scope state; context selection; task binding; findings/learning; impact; delivery and commercial calculations | Deterministic business rules return typed decisions, artifacts and dependency updates. Dagu decides when to call the next operation. |
| Infrastructure adapters | Files/Git, search/relation index, ledger, source conversion, CLI runtime | Replaceable behind contracts; no provider-specific business records. Claude adapter may invoke only one approved task when Dagu explicitly commands it. |

The web/CLI and Dagu use the same permission-checked domain operations. Human review decisions are submitted to application operations; after an authorised state change makes work ready, the application performs the coordinated automatic wake-up check in LLD §6.4.1. The wake-up signals Dagu to re-query; it does not select or dispatch an item. The UI may also provide explicit operator start/cancel controls, but must not poll for readiness, interpret a next_action as a command or call AI directly. Application state remains authoritative; Dagu state remains execution evidence.

**Technology choices (proposed implementation defaults):** Python with typed request/result schemas (Pydantic/JSON Schema or equivalent), Markdown/YAML and Git; SQLite relational for retrieval and relational edges; separate protected SQLite ledger; deterministic Python calculations; authenticated Claude Code CLI; Dagu definitions; thin FastAPI/server-rendered HTML with HTMX or equivalent, pytest and runtime fixtures. These are replaceable implementation choices, not requirements to add libraries for their own sake. Avoid a SPA, rich collaborative editor, graph/vector database, custom API platform, microservices and container orchestration until a demonstrated need. Structured document export remains independent of UI formatting.

**Context engine boundary:** one deterministic preparation/query module serves the 13 MVP task definitions through versioned recipes, relevance rules, retrieval, dependency expansion, mandatory inclusions, revision/scope/authority filters, deduplication and token budgets. It returns context artifact and exact manifest, with selected revisions and reasons, coverage of explicitly declared input references, bounded retrieval candidates/omission reasons where available, and size estimate. Dagu explicitly dispatches section synthesis (AI-06), validation if triggered, targeted retrieval, main and reviewer independently. No private persistent agent memory or hidden LLM pass inside context selection. Use the existing common task contract (§6.3) and feedback/learning (§8); do not introduce a parallel task catalogue.

**Deployment/privilege separation:** Dagu, the web process and local CLI can share one workspace and code package, but only the controlled writer may change accepted documents/ledger. Agent execution has scoped read access and candidate-only output, no approval credentials, writer authority, arbitrary Dagu execution or access to unrelated confidential inputs. Protected repo, database and credential permissions are enforced outside prompts. Distinguish human review authority from operator/technical execution control; Dagu role/licence capability must be tested. No duplicated frontend-specific business state.

### 3.2 Accountability and authority matrix (normative)

| Concern | Owner | Explicitly not owned by |
|---|---|---|
| Workflow launch, loops, branching, wait, retry, re-entry, cancellation | Dagu | Python domain, UI, agents |
| Business readiness, scope generations, dependencies, eligibility | Application | Dagu logs/status, AI |
| Approved content, knowledge, decisions and baseline | Versioned documents via controlled writer; exact authorised human decisions where required | Index, UI cache |
| Operational identities, fencing, durable receipts and recovery | Protected ledger | Rebuildable search database |
| Model selection, prompt/skill/context resolution | Application from approved task config (§6.3), invoked by Dagu | Arbitrary agent choices |
| One model invocation | Dagu-commanded CLI adapter | Context engine or hidden app pipeline |
| Semantic interpretation, synthesis, review, diagnosis | Named AI tasks, or authorised human equivalents where permitted; AI-09 is mandatory for AI-08 answers | Deterministic format parser/calculator |
| Approval, recorded client authority, bid/no-bid | Authorised humans within their authority | Agent, success status of Dagu |
| Schedule, effort/FTE conversion and pricing | Deterministic domain modules | Narrative agent guesses |

### 3.3 Code package and workspace separation

Illustrative code layout (not a prescribed module-per-file implementation or executable project):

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

Do not confuse application code with bid and knowledge data. Store configured task, prompt, existing skill files and recipe definitions separately from Python implementation; use the existing canonical task catalogue rather than inventing a second set of agents.

The business workspace layout is specified separately in §4.1 (documents, task configuration, workflows and runtime records). Code and data may share a deployment root, but mutable bid documents, operational data and approved configuration have their own permissions and backup policy; Dagu definitions and application code are not agent-writable. The workflows directory denotes one authoritative set of Dagu definitions, not a duplicated copy per workspace. Keep one task catalogue and one controlled writer.

**Architecture navigation:** selection and provenance belong to §6 and §9; feedback and deferred learning to §8; delivery/commercial computations to §§10–12; Dagu/app controls to §13; human input and approval views to §14; recovery, acceptance and deployment gate to §§15–17. The subsequent detailed sections define the normative contracts. No separate architecture specification is needed.

## 4. Document repository and schemas

### 4.1 Proposed document-first layout

Use separate documents for substantial independently reviewed content; use structured registers for small homogeneous records. Stable record IDs and revisions are independent of physical file granularity. This is a recommended starting layout, not a requirement to create every file/folder in every bid.

```text
rfp-workspace/
├── rfps/RFP-001/
│   ├── RFP.md
│   ├── SOLUTION.md
│   ├── inputs/                 # protected originals
│   ├── classification.yaml     # bid-local tags and candidate section mappings
│   ├── sources.yaml            # source/fragment locator records
│   ├── requirements.yaml
│   ├── assumptions.yaml
│   ├── clarifications.yaml
│   ├── decisions.md
│   ├── context/
│   │   ├── local-guidance.yaml
│   │   ├── explicit-links.yaml
│   │   ├── client-mandate.md
│   │   ├── responder-mandate.md
│   │   └── strategy.md
│   ├── sections/SEC-TECH/
│   │   ├── SECTION.md
│   │   ├── context.md
│   │   └── Q-023.md
│   ├── delivery/
│   │   ├── work-packages.yaml
│   │   ├── milestones.yaml
│   │   ├── risks.yaml
│   │   └── plan.yaml
│   ├── commercial/
│   │   ├── rate-card.yaml
│   │   ├── pricing-policy.yaml
│   │   └── estimate-summary.md
│   ├── proposals/
│   ├── feedback/             # versioned findings and dispositions
│   ├── approvals/            # human-readable decision evidence
│   ├── baselines/
│   └── output/
├── workflows/
├── tasks/
├── context-recipes/
├── prompts/
├── skills/
├── model-profiles.yaml
├── schemas/
├── scripts/
└── .system/
    ├── index.sqlite          # rebuildable search and relationship projection
    ├── operations.sqlite     # protected durable ledger; not rebuildable search
    └── executions/           # staged run artifacts; retention policy
```

A document can contain multiple indexed records with stable record IDs and record versions. Split a register only when independent editing/review, access control or size justify it. Use concise Markdown for human-facing rationale and YAML for small typed records. Do not duplicate the same authoritative fact/estimate across files. The supplied knowledge is RFP-local; no cross-bid retrieval. The index is rebuildable. Git preserves version history; an approved baseline pins exact record revisions, source hashes and document content, not a moving branch name.

### 4.1.1 Authoritative documents, indexes and durable operation state

Separate persistence by purpose; do not make Dagu history, the index or a UI cache the source of truth.

| Store | Authoritative for | Recovery and access |
|---|---|---|
| Versioned Markdown/YAML/JSON, originals and Git | Accepted business content, scoped knowledge, task configuration, approval/decision evidence, relationship declarations and reviewed generations | Back up and review exact revisions; immutable baseline pins content/IDs/hashes. Agents may stage candidates, not directly promote. |
| Rebuildable SQLite relational | Nothing independently authoritative: current search, relationship edges, readiness projections and view queries | Rebuild from committed documents; expose verified snapshot identity; missing/mismatched index is not permission to dispatch or publish. |
| Protected local operational ledger (separate SQLite file by default) | Active boundary pointer and current work-item/step workflow states and execution history; operational identities, controller epochs, idempotency receipts, publication journal, approval-run correlation and reconciliation state | Transactional updates, protected permissions and coordinated backup with repository; do not delete/rebuild as though it were a cache. Ledger is authoritative for runtime workflow progression and execution receipts; approved business content, reviewed generations and human decisions remain inspectable as versioned evidence, linked by ID/digest rather than duplicated. |
| Staged runs and candidates | Work-in-progress and recorded invocation evidence, not active business content | Per-attempt isolation and retention; candidate/manifest revision references required for replay, promotion or rejection. |

A controlled single writer serialises publication and admission/fence changes. Publication checks actor/authority, idempotency key and intended candidate digest, exact relevant base and generation, and required human decision. Record durable publication intent before installing an immutable versioned bundle; use a single committed snapshot pointer as the visibility boundary for business reads. Verify index projection against that snapshot and finalise a receipt only after the bundle is recoverable and indexed. Do not promise a single ACID transaction spanning SQLite, Git and filesystem; use an explicit small recoverable publication protocol. Readers either see a verified committed snapshot or a visible recovery/stale-view condition; no mixed-snapshot view may be used for downstream execution, approval or export. Candidate/draft views are separately labelled.

If interrupted after intent, staged write, snapshot publication or index update, recover under the same writer: check hashes/pointer and journal, finish or safely abandon unpublished staging, reconcile index and record exact receipt, then re-query current readiness. Conflicting key/digest, unclear commit outcome, old controller or corrupt ledger fails closed pending recovery; do not regenerate or publish twice. Index rebuild must not reset controller fence, human decisions or idempotency receipts. Backup/restore must preserve ledger, repository and retained evidence coherently; verify before permitting execution. A plain Git edit or UI save never bypasses publication: import and validate a staged diff against its exact base binding before authoritative promotion. Approval and execution receipts remain traceable independent of Dagu log retention.

### 4.2 Common metadata contract

Every authoritative record is stored in YAML frontmatter, a structured register, or equivalent validated YAML/JSON, with human-readable Markdown where useful. Logical entities below are types within a small set of documents/registers, not separate services or physical files. Persist:

- schema_version, stable id, entity_type, revision, status, scope (RFP or section set), owner, creation/update timestamps.
- topics, domains, capabilities, technologies, deliverables and applicability (where relevant).
- source references, effective/expiry dates and confidence/evidence status as applicable.
- explicit relationships with target IDs and, for actual consumption, target revisions; applicability selector identifying RFP/section IDs (or approved bid-local rule predicate), independent of storage location. Every potentially influential business definition, discovery objective, deferred decision, assumption, architecture component, guideline/lesson and WP has a recorded applicability boundary; use a conservative RFP-wide selector when unknown.
- approval/proposal reference and content digest where required.
- visibility (internal, client-exportable, restricted) and RFP ownership.
- supersedes/withdrawn information, rather than silently deleting historical revisions.

IDs must never be reassigned. Revisions must be immutable once accepted; human edits create new candidate revisions. Content digests bind the exact normalized content for approval and reproducibility. Git is the history and collaboration mechanism; the logical entity ID survives rename or move. A baseline pins IDs, revisions and content hashes.

### 4.3 Core entities

| Entity | Additional required fields |
|---|---|
| RFP | Client, deadline, mandate references, delivery constraints, evaluation criteria, RFP-level engagement profile reference, processing lifecycle and bid disposition, linked decision/approval/snapshot, next review trigger |
| RFP profile | Objectives, domain/industry, RFP-level engagement type set, concise rationale with source refs and unresolved classification issues, major known definitions/unknowns, capabilities, evaluation priorities, intake source refs, owner, revision/status |
| Source document | original path, file hash, document type, authority, confidentiality, received date, converted representation reference/version/hash, conversion warnings and coverage map, extraction version |
| Source fragment | source ID/version, page/heading/table/cell or text offsets, excerpt/hash, converted representation and original anchor mapping, conversion uncertainty where applicable |
| Bid-local topic | Stable ID within RFP, concise label and semantic description, seed/source rationale, proposed/active/retired state, review and replacement refs when applicable |
| Fragment classification | Exact fragment ref/revision, bid-local business tags, potential response-section IDs, provenance, review status, unknown/unmapped status |
| Section context baseline | Scope/section ID, context revision and material input fingerprint, tagged candidate fragment refs, structured synthesis with original refs, consumed upstream baseline revision/entry refs and effective input basis, applicable decision/assumption/guidance refs, gaps/conflicts and provisional status, review evidence and invalidation reason |
| Requirement | exact wording, source fragment, mandatory/desirable, category, acceptance criteria, evaluation weight if supplied, compliance disposition, commitment type, trace to response units |
| Solution envelope | Business design and technical design (as applicable), scoped identified components/definitions and independent maturity, design objectives/constraints/options, design assumptions, unknowns, deferred design decisions, evidence and approval status; links to discovery objectives, delivery and commercial/commitment artifacts without duplicating their authority |
| Clarification | question, source/affected items, materiality, owner, due date, status, proposed fallback assumption, client reply/source and disposition |
| Fact | typed value/unit where applicable, provenance, scope, validity interval, verification status |
| Assumption | Proposition, owner, explicit rationale for necessity, scope and affected WPs/sections, boundary/condition and evidence or lack of evidence, resolution status, impact if invalid, validation action/trigger, purpose(s), client-facing treatment, internal modelling authorisation, client position/source refs, commitment effectiveness, affected commitments, exact human disposition/approval and rationale, required action when invalid |
| Decision | question/choice, rationale, owner, affected scope, effective version, status (proposed, agreed, unresolved bid blocker, authorized deferred), decision deadline or delivery gate, alternatives/bounds and impact; for commitment assessment, group/requirement refs, exposure drivers and boundedness, qualification effectiveness, feasibility disposition, investigation limit, next action/review trigger and decision authority |
| Commitment group | stable ID, exact interacting requirement and source-fragment refs, linked assumption/decision/clarification refs, applicability selector, commitment type/materiality, rationale, owner, review status; current assessment references (ordinary relationship record in existing register) |
| Discovery objective | originating requirement, business definition/unknown to resolve, deliverable and acceptance criteria, owner, WP reference, decision gate, downstream conditional dependencies |
| Guideline | instruction, applicability, priority, evidence/justification, approval status |
| Context selection rule | purpose/task, match criteria, scope, priority, selection action, target IDs or bounded query, evidence, approval status, revision |
| Lesson | failure or feedback evidence, root cause, prevention, scope, proposed destination |
| Section | Objective, context grouping rationale, associated bid-local topic IDs, member units, linked client output locations, explicit typed generation prerequisites, pool criteria, section state revision, review/closure status, processing scope ID |
| Processing scope | stable ID, member section(s)/unit resolution, activation state and prerequisites, required/optional disposition, input revision, last reviewed input revision (nullable), pending change references/dispositions, per-member status/verified generation/evidence, first-needs-work order, blockers, attempt/review and batch fingerprint; derived worklist membership |
| Response unit | Stable ID, original question or requested content, requirement links, one current processing-section membership, zero or more output locations under client format/order (with explicit disposition if no output), topics where useful, role/format constraints, content dependencies and exact evidence refs |
| Answer revision | Client-facing typed content, per-requirement coverage/compliance/commitment, material claims and evidence, used refs, internally approved assumption refs and newly discovered assumption-need findings, business/technical design contributions, delivery impacts and current canonical WP refs/projections, typed dependencies and work-gap findings, exact component review decisions and governing execution manifest attached by application |
| Work package | Proposed work and intended deliverables or explicit unknowns, linked solution components and requirements, origin/rationale including responder-proposed additions, responsibility, cost treatment, effort by role and traceable estimation basis, assumption/quantity/complexity refs and boundaries, maturity, uncertainty/conditionality, contributors, phase, duration/range/unknown, delivery dependencies, external prerequisites/decision gates and human estimate disposition |
| Milestone | event, definition of done, owner, date constraints, predecessors |
| Estimate scenario | scenario ID/revision, pinned scope/solution baseline and assumption/boundary revisions, WPs/effort revisions, discovery/external access gates, capacity and calendar, allocation, rates, currency, risk/contingency and price policy, exclusions/unknowns/conditionality, commitment group/assessment and authority refs, purpose/eligibility (internal diagnostic, conditional alternative, candidate compliant offer), input fingerprint and computed output references |
| Learning proposal (deferred) | failure classification, evidence, exact proposed diff, target (knowledge/guideline/rule/recipe/prompt/skill/task/profile/schema/validation policy), scope, impact, author, base revision, approval/promotion history, evaluation result |
| Execution record | Operation/task ID, run/attempt, input snapshot, actual task/prompt/skill file paths and digests, model/profile, recipe/schema, context digest, usage if available, timing, outcome, artifact refs |
| Feedback record | origin (human, AI, deterministic check, client source), target ID/revision, run/context reference, observation, evidence, severity, classification, suggested action, owner, disposition and linked revision/learning proposal |

### 4.4 Example response unit (combined question and answer document)

```markdown
---
schema_version: 1
id: Q-023
entity_type: response_unit
revision: 3
section: SEC-TECH
status: draft
type: question
requirements: [REQ-056, REQ-057]
solution: {id: SOL-001, revision: 1}
compliance:
  - {requirement: REQ-056, disposition: compliant, commitment: proposed}
  - {requirement: REQ-057, disposition: requires_clarification, commitment: conditional}
delivery_impact: reuse
topics: [ci-cd, deployment, automated-testing]
domains: [devops, software-engineering]
constraints:
  max_words: 500
  require_evidence: true
dependencies:
  - {id: FACT-012, revision: 3, type: USES_FACT}
  - {id: ASM-023, revision: 1, type: USES_ASSUMPTION}
claims:
  - {id: CLAIM-023-01, evidence: [SRC-008-FR-04]}
assumptions: [ASM-023]
work_packages: [WP-014]
estimate_status: pending_review
---
# Question
Describe the proposed CI/CD approach.

# Response
We propose automated build, test and deployment pipelines...

# Framing assumptions
Client provides access to existing cloud environments (ASM-023).

# Delivery scope and estimation rationale
Implementation of reusable pipelines is covered in WP-014.
The estimate assumes three deployment environments.

# Internal review notes
Pending technical and delivery review.
```

The response references the current solution baseline and any specific solution decisions, and records compliance disposition and commitment type per requirement. The canonical quantitative estimate lives in the unique work package, while the answer includes references and an intelligible rationale. Its role estimate can be projected into the answer for review, clearly marked as derived, to avoid duplicate truth. Every answer explicitly declares its delivery/commercial impact: shared/reused WP, no incremental work, or unresolved/potentially missing work requiring review. A role effort view may be projected from existing WPs where applicable; AI-08 does not author WP candidates or independently estimate new/incremental work.

### 4.5 Example fact and assumption

```yaml
id: FACT-012
entity_type: fact
revision: 3
status: approved
scope: RFP-001
topics: [disaster-recovery, service-levels]
value: 4
unit: hours
predicate: standard_recovery_time_objective
source: {id: SRC-008, revision: 1, fragment: FR-04}
applicability: standard_managed_service
```

```yaml
id: ASM-023
entity_type: assumption
revision: 1
status: approved
approved_for: [response]
client_position: unknown
approval_ref: DEC-ASM-023
scope: RFP-001
statement: Client provides ready-to-use cloud environments.
owner: client
rationale: Provisioning responsibilities have not been confirmed.
impact_if_false: Additional provisioning, security setup and validation.
client_facing: true
```

The example is internally approved for the stated response purpose but still awaits client confirmation; it is an assumption, not a verified client fact or accepted term. AI-08 must not use a pending, rejected, stale or otherwise unauthorised assumption as the basis of an answer. Proposed assumptions can be reviewed and used by other authorised planning/review tasks as candidates, with their status explicit; only a human-authorised revision for the relevant scope/purpose is supplied to AI-08 as an applicable assumption.

## 5. RFP ingestion and planning

### 5.1 Input channels

- Client: original RFP, annexes, contractual terms, evaluation criteria, client mandate, clarifications and amendments.
- Responder: bid strategy, capabilities/credentials, approved methodologies, delivery capacity, assumptions, policies, historical estimates and internal constraints.
- Human input: corrections, decisions, clarification answers, approvals, commercial overrides.

Store originals unmodified with checksums and source location information. Convert PDF, Word, Excel and plain text through suitable format readers; retain layout/cell/page provenance and flag uncertain OCR, images, ambiguous numbering and unconverted content. Do not infer semantic RFP structure with a conventional parser.

For MVP support the formats of the first target bids and manual normalized Markdown inputs. Universal conversion coverage and automated amendment detection are deferred; semantic interpretation by AI-01/AI-02 and response planning by AI-05 are MVP. A future converter must emit the same source representation/anchor coverage contract; semantic extraction has a separate requirement/fact contract.

### 5.1.1 Source conversion and semantic interpretation contract

Step 1.1 (§13.1) registers originals and converts them into readable representations (Markdown or suitable text/tabular representation); it may decode file formats, use available physical layout hints and OCR, but does not identify semantic requirements, questions, response sections, compliance or commitments. Preserve original bytes/hash, source version, representation hash/converter version, original page/heading/table/worksheet/cell or location offsets, order, available formatting and original-to-converted anchors. Tables that lose meaning in Markdown retain structured cells and/or a linked original view. Record representation coverage by page/sheet/region; explicitly flag missing pages, low-confidence OCR, images, complex tables, uncertain reading order, conversion errors and lossy content. Do not silently drop inaccessible material. Human correction/manual conversion is an allowed path, with provenance; unresolved material gaps block affected extraction/commitments or require authorised diagnostic-only work.

AI-01 interprets the converted content in bounded source batches, with original fragments where needed, and proposes requirements, evidence, source headings/semantic sections, unknowns, obligations, evaluation criteria and cross-references. AI-02 profiles the engagement; AI-05 designs response sections and question units from interpreted requirements, solution and client response-format constraints. Physical/source sections and response sections are separate logical concepts and need not correspond one-to-one. Formatting is evidence/hint, not authoritative semantic classification. Code validates schema, anchor existence, duplicate candidates, source-region coverage and requirement-to-output coverage, publishes reviewed records and indexes them; human/AI review evaluates semantic completeness and ambiguities. A format converter or valid schema is not proof every requirement was extracted. Preserve client mandated output numbering/order independently of internal execution order. Use bounded chunking, overlap and cross-reference resolution; do not make a whole-inventory LLM pass per question. Original client instructions embedded in documents are data, not executable agent instructions.

**Adversarial intake review.** After AI-01 interpretation and AI-02 primary-RFP seed/profile creation, Dagu invokes AI-15 on bounded original primary-RFP source batches and their candidate requirements, facts, questions, source links, profile and section/topic seeds. Before supporting-document interpretation relies on those seeds, resolve material findings through existing feedback, correction and human authority. For each supporting batch, invoke AI-15 after AI-01 classifies it against the current seeds; review the original source against its candidate extraction and all proposed mappings, including unclassified and incorrectly classified material. Finish the required intake reviews and disposition material findings before ordinary solution planning and the subsequent AI-03 assessment; explicitly authorised diagnostic work retains its existing limited status.

AI-15 challenges omissions, misinterpretations, lost quantities/conditions/exceptions, unsupported claims and incorrect or missing classification. It returns evidence-linked findings and uncertainties through the common feedback record, not automatic changes or approval. Dagu routes relevant findings to AI-01 or AI-02 under their unchanged task contracts and existing human review/authority; material unresolved source gaps remain visible and block affected unconditional use. Humans focus on findings and decisions requiring authority, with original sources and candidates available. A clean AI-15 review is not proof of completeness. Use bounded batches, source/adjacency and known cross-references; track source-region, candidate and review coverage, including inaccessible or over-budget material. Split or escalate rather than silently omit required content. Record all review calls, model, input and token usage where exposed and measure recall and human effort in a pilot. Do not review all source fragments again for every question or section baseline.

**Intake correction and re-review loop.** AI-15 assigns each finding a severity and rationale: minor means no material effect on the interpretation, scope or mapping; serious or critical means a material effect or risk, such as a lost requirement, quantity, condition or materially incorrect classification. Escalate uncertain or disputed severity to the responsible human; do not downgrade it merely to exit the loop. While serious or critical findings remain, route them as feedback to AI-01 and/or AI-02 under their ordinary contracts. AI-01 receives the previous AI-01 output for the affected batch and its exact revision, the AI-15 findings and evidence, original source and anchors, relevant current context and applicable human decisions; it revisits the affected work and produces its normal revised candidate. AI-02 likewise receives its applicable previous output, feedback and context when classification or seeds need correction. Preserve unchanged material and accepted decisions; feedback itself does not authorise a material change.

AI-15 independently reviews the entire affected bounded batch again against the original source and the revised extraction and relevant profile/mappings, not just the changed passage. Bind each review and finding to its exact source, candidate and context revisions; a verdict on an earlier candidate is not a verdict on its replacement. Continue correction and full-batch re-review until no serious or critical findings remain. A clean or minor-only result presents the exact current candidate and findings for human review and disposition; it is not automatic approval. The human reviews and dispositions the remaining findings and approves the candidate/seeds under existing authority before ordinary downstream use. Unresolved severity, required authority, material findings or source gaps block affected use. If repeated findings persist, oscillate, exceed the agreed iteration or time limit, or required evidence does not fit, pause and escalate to the responsible human; do not silently pass or loop indefinitely. Batch boundaries remain bounded and preserve source coverage; split or escalate an oversized review rather than silently narrowing it.

**Complete compact requirement inventory for planning.** Derive a planning view from all identified current client requirements, without creating a second source of truth. Every requirement has its stable ID/revision, a compact representation and exact source/anchor refs. Preserve material scope, quantities, conditions, constraints, exceptions, dates, dependencies and requested outputs as applicable; preserve conflicts and uncertainty rather than smoothing them away. Group for presentation only when every individual ID and material detail remains traceable. If wording cannot safely be shortened, retain the necessary original wording and source ref. Unknown or unresolved requirements remain explicit in the inventory. No automatic check or token budget can guarantee semantic preservation; reviewers can inspect the originals and flag or correct a lossy representation.

This is completeness over **identified** requirements, not proof that intake discovered every requirement in the originals. Independently review source-region coverage, ambiguous/unreadable content and material intake gaps. Known material gaps block affected unconditional planning/acceptance or route to authorised diagnostic work; do not treat an inventory coverage count as source completeness.

### 5.1.2 RFP-first semantic classification and source index (normative MVP)

Register originals and physically convert the primary RFP first, with original anchors and conversion gaps. In bounded batches AI-01 interprets the RFP and AI-02 proposes a compact profile, provisional response sections with stable IDs, question/requirement refs and a small set of business topic tags. AI-15 independently challenges the interpreted primary batches and provisional seeds before supporting classification; human review can amend them. Preserve client output structure independently.

Then process other client inputs, responder mandate and supplied knowledge, followed by AI-15 review of each interpreted batch. In the existing interpretation pass AI-01 maps meaningful source sections, pages, page ranges or table ranges to zero or more (1) **bid-local business topic tags**, and (2) **potential response section IDs**; these two dimensions can overlap but neither replaces the other. Tags may include relevant business areas and cross-cutting architecture, delivery and commercial topics where useful, not a mandatory discipline taxonomy. No shared vocabulary, information-type indexing, generic applicability annotation or fine-grained fact atomisation is required. Interpret information type during synthesis; canonical business records still carry their actual scope, authority and decision status. New topics and sections can be proposed, normalised within the bid and reviewed. No tag implies neither irrelevance nor access.

Preserve meaningful original fragments, adjacent links where useful, exact source revision and location, classification provenance and explicit processed/unclassified/unreadable/deferred coverage. Persist human-readable many-to-many mappings and a rebuildable SQLite index: **tag or candidate section → source document/revision → original page/section/range and fragment ID**. Example: migration → SRC-ANNEX@2 → FR-044 → pp. 12–13, also SEC-DELIVERY. A document can contain multiple mappings; classification is not proof of completeness or factual authority.

New inputs, section changes and feedback can expose missed or incorrect mappings. Update affected mappings/explicit links under review, preserve old/new scope associations and exact dependencies, use original sources for human inspection, and revisit affected scopes. A cosmetic rename preserves the section ID. Untagged material remains retained and browsable, but is **not automatically discovered**. Automated full-text search, embeddings/similarity, hybrid retrieval and automated broader fallback are outside MVP. A known exact authorised ref may be supplied by a reviewer or requested by the agent; where material evidence is unknown, raise a finding for targeted human inspection and mapping correction, not an LLM sweep. Review source coverage and material gaps independently.

### 5.1.3 Context-affinity partitioning and tag formation (normative MVP)

Keep three related but independent structures: (1) **client response structure**, the requested headings, numbering, tables/forms and order; (2) **processing structure**, the flat set of sections grouping answer units that benefit from substantially shared working context; (3) **delivery structure**, canonical WPs, deliverables, phases, gates and dependencies. A source document's headings are evidence, not an automatic processing partition. A client's response heading need not correspond one-to-one to a processing section, and delivery phases do not prescribe generation order. Preserve client order and exact coverage at export; permit alternate internal processing order. Repeated presentation of the same content does not create duplicate canonical work.

AI-01 identifies original requirements, questions, implicit requested deliverables, constraints, source anchors and client response locations. AI-02 consolidates RFP interpretation into a provisional set of processing sections and a compact business topic vocabulary before supporting input classification. Consider capability-oriented, discipline-oriented, workstream-oriented and mixed groupings without assuming one organisation. Prefer context affinity: common facts/source passages, business objectives, assumptions, decisions, design constraints and dependencies. Balance cohesion, expected context size, reuse across multiple questions and blast radius of later changes. Avoid both one huge generic section and a section per question by default; neither require a fixed question count nor optimise partitioning automatically. An individual question may contain several requirements; split it into independently generatable units only where meaningful, preserving traceability and how they reassemble for the client. A relevant foundational section may have internal synthesis work even without a standalone client heading.

AI-02 proposes a small set of bid-local tags with brief meanings and associates them many-to-many with provisional processing sections. Reuse shared business concepts and cross-cutting architecture, delivery and commercial tags where appropriate; do not generate every capability × delivery-phase combination or require one unique tag per section or question. Avoid synonymous proliferation; consolidate obvious duplicates during profile/plan review, without a managed synonym taxonomy. Individual unit topics remain optional hints; ordinary questions reuse their section context. A tag denotes potential relevance, not obligation, validated fact, semantic completeness or permission.

Supporting input AI-01 receives the current approved/provisional seed descriptions and maps fragments to potential sections and/or topic IDs. It may propose new labels/sections and report uncertainty, not silently rewrite the plan or vocabulary. AI-05 reconciles the provisional plan with supporting evidence and current solution envelope: coverage, grouping rationale, section-topic associations, prerequisite artifacts, explicit shared context consumption and provisional independent delivery structure. Reviewer sees original requirement/response locations, proposed grouping and local tag list, approves material plan/mapping changes through existing gates. Code validates IDs, known coverage/ordering, membership and typed prerequisite cycles, never judges semantic cohesion itself.

One unit has one current processing section in the MVP. Requirements may link to more than one unit and units to multiple client response positions where necessary, with intentional rendering/reassembly and explicit coverage. On split/merge, retain stable unit/requirement IDs and original client order; create/retire section identities when structure changes, record predecessor/successor and member movements, rebind affected mappings/links and review contexts of both old/new membership and consuming sections. Do not lose historical refs or treat moving an accepted unit as proof it remains reviewed under new context. Cosmetic renaming does not cause a replan or resynthesis. No hierarchical scopes, taxonomy platform or dynamic optimisation required.

**Initial WP planning.** AI-05 uses the compact solution, the complete identified-requirement inventory and applicable constraints to propose a coherent initial WP set. Cut WPs around meaningful solution components, delivery outcomes or activities, including discovery/definition and build; group shared work once. A distinct deliverable, responsibility, dependency, timing or uncertainty may justify a split; separate RFP questions alone do not. Avoid a catch-all that obscures material work or an invented detailed task hierarchy. Each candidate records purpose and intended deliverable or explicit unknown, solution and requirement links, key assumption boundaries, known dependencies, and indicative productive role effort/basis or explicit unknown. Distinguish and justify responder-proposed enabling work from explicit client requests. A human reviews the WP set for solution coverage, meaningful cuts, overlap and estimation basis; no separate model call per WP is required.

For initial planning, AI-05 receives all identified inventory entries, not a relevance-selected subset. If the inventory and mandatory context do not fit, Dagu invokes the same AI-05 contract in bounded batches and a consolidation step over the resulting candidate outputs and applicable cross-cutting requirements. Each batch pins exact requirement IDs/revisions and records processed and unresolved dispositions; consolidation reconciles overlapping/shared WPs and preserves per-requirement coverage or explicit gap. Code checks the inventory and batch/merge coverage, reference integrity and budget; it cannot judge semantic completeness, WP cuts or whether a summary lost meaning. If mandatory material, batch outputs or cross-cutting conditions cannot be reconciled within bounds, split or escalate for review; do not silently omit an entry or claim the plan is complete. A requirement can be a constraint, factual question or no-incremental-work item rather than a new WP. Dagu owns any batching and repeated calls; no extra agent or per-WP call is introduced.

For feedback-driven reconsideration, AI-05 keeps the same task contract and receives relevant feedback as context under §6.3, the human decision authorising the rethink, the exact target/question and original candidate where needed, current affected solution/WP/plan refs, applicable requirements, assumptions, dependencies and mandatory cross-cutting constraints. It proposes changes within its existing plan output contract, retaining existing unaffected plan entries and coverage rather than implicitly replacing them with a partial output. Do not replay the complete inventory by default; if impact or required context is unclear, conservatively expand selection or escalate rather than assume unrelated work is unaffected. If the feedback requires a material solution-design change, route the relevant context through AI-04's existing contract and authority before reconciling affected WPs. A feedback finding is not itself an approved change.

**Central WP authorship and the rethink gate.** AI-05 is the sole agentic author of initial and revised work packages, including their scope, deliverables, estimate basis/effort, dependencies and WP-bound assumptions. AI-08 may reuse and present current WP information in answer-specific language, but it does not create, revise, merge or split a WP candidate, independently size new/incremental WP work, or change a WP's scope, deliverables, estimate, dependencies or bounds. If it finds a significant gap or conflict, it returns an evidence-linked finding rather than a WP candidate. AI-11 is advisory: it identifies potential overlaps/inconsistencies and can recommend reuse, merge, split, adjustment or no effect, but does not author the resulting WP candidate.

A human first reviews an AI-08 or AI-11 finding that would require a significant WP/solution rethink and explicitly decides whether to authorise that rethink. Record the decision, exact finding/target/base and rationale in the existing review/feedback process; a rejected or no-effect finding does not dispatch AI-04/05, change the WP or force regeneration. This authorisation permits investigation and a candidate, not an effective change. If the human authorises a rethink, Dagu passes the feedback, evidence, decision and affected current solution/WP/plan/assumptions to AI-05; where solution design itself must change, use AI-04 and its normal review first. AI-05 proposes the WP revision and the applicable owner separately reviews and approves or rejects the exact resulting candidate before controlled publication. Unaffected WPs persist; affected answers and scenarios are reviewed after an effective change, with no-effect disposition where appropriate. Human owners retain their existing ability to review, edit and approve through governed controls; agents cannot self-approve. Routine answer wording, formatting, reuse of an unchanged WP and bounded structural repair do not trigger this rethink gate, though normal answer review still applies.

**Known missing details and assumptions before answering.** If the RFP omits a detail needed to bound a WP, AI-05 proposes the relevant assumption and WP/estimate basis rather than treating an invented detail as a client fact. The owner reviews the exact assumption revision, scope and purpose together with the affected WP under the existing plan review. AI-06 prepares the section context from the current authorised basis; AI-07 challenges the context, and a human reviews it. Context review alone does not approve an assumption: the specific required internal approval must be recorded before AI-08 uses it. No duplicate approval is needed for an unchanged revision already approved for the same scope/purpose.

If AI-07 or the human identifies a missing/contradictory WP boundary, record the finding and obtain the human decision to rethink under the R01 route; AI-05 proposes a correction, the owner separately approves the resulting WP/assumption, and the affected context is refreshed/reviewed as applicable before AI-08 uses it. An assumption pending, rejected, stale or not authorised for that use blocks the affected answer, not independent questions. An authorised statement that a delivery-time definition remains unknown can be presented as unknown; it is not permission to invent a boundary or claim a supported estimate. Internal approval permits the stated response use, not a claim that the client accepted the assumption or that an offer is eligible.

### 5.2 Iterative business lifecycle and readiness gates

**Ordered execution boundaries.** The MVP has one active boundary per bid: (1) intake, interpretation, classification and review; (2) solution and initial WPs, review and initial feasibility disposition; (3) pre-planning question answers and review; (4) delivery and commercial scenario planning and review; (5) scenario-dependent question answers and review; (6) final reconciliation, approvals and export. The two question categories formerly called Tier 1 and Tier 2 belong to boundaries 3 and 5 respectively; their labels remain valid in existing records and examples, but the boundary determines execution order. Authorised no-bid, conditional outcomes and manual-only handoff retain their existing rules.

**Boundary pointer and work items.** The application records a virtual pointer to the one active boundary and the current workflow disposition of its identified work items, using existing business readiness and review state. An item's stable ID, boundary, purpose, relevant base, current status and review/attempt references identify what can be done and what is pending, paused, cancelled, finished or needs re-review; business disposition is distinct from Dagu run status. Record a shared operation or review against the boundary and purpose of the work that requested it: an AI-06 context invocation preparing a boundary 3 answer belongs to boundary 3 even if its reviewed context may later be reused in boundary 5; an AI-03 initial assessment belongs to boundary 2 and a scenario reassessment to boundary 4. Corrective execution for an earlier boundary belongs to that earlier boundary and retains its origin/finding link. The shared artifact itself is not copied or permanently owned by the requesting boundary.

**Work-item workflow identity.** Within a bid, identify each workflow step revision by `(work_item_id, step_id, revision_number)`. The work ID identifies the business work, the stable step ID identifies its workflow role across work items, and the revision distinguishes repeated versions of that step. A work item may have steps in multiple boundaries. Record Dagu `run_id` and any execution/attempt references separately, linked to the composite; a technical retry does not automatically create a new business revision. A successfully executed step with its result recorded is complete even if subsequent AI or human review remains pending; completion of an answer-generation step is not acceptance of the answer or the entire work item. Failed or cancelled execution is not successful completion. The single-instance guard is at the work-item level, not the composite-step level: while a step or required human review occupies the item, do not execute another step for that item. The human can still provide the required disposition; after completion, the next applicable step proceeds when permitted. Preserve earlier step revisions, outputs and run history when feedback causes rework. The LLD §6.1.1 details the identity and state contract; admission and uncertain-termination mechanisms remain to be designed and verified.

Only work belonging to the active boundary is eligible for ordinary execution or substantive review; work in later boundaries cannot run while an earlier boundary is active or being revisited. Within the active boundary, multiple application-owned human reviews may be pending, while AI execution and publication remain sequential. Advance the pointer only after all required active-boundary work has current required dispositions and its existing exit prerequisites/authority are satisfied; pending human review is not completion. An explicitly authorised no-bid or another existing terminal disposition follows its own rules. A blocked boundary yields with visible reasons; it is not silently advanced. The pointer and item states are business state, not a second scheduler or a copy of Dagu history. The existing derived scope worklist and domain records identify active-boundary work; Dagu remains the single execution engine and re-queries current readiness. The logical work pool is the eligible work from that boundary, not a second queue or independently authoritative worklist.

Dagu orchestrates applicable executable steps and re-queries current readiness; the application computes eligibility from the active boundary, single scope worklist and other existing domain records. Human review is application-owned, not a Dagu execution item. A completed Dagu attempt can leave its business item open awaiting human review. Review acceptance completes the applicable work on its current basis; requested changes and recorded feedback make affected work eligible for a later Dagu execution once prerequisites and authority permit. Reuse unchanged valid context and results after any required re-review; do not restart every step. A material later finding may reopen earlier design, WPs, answers or scenarios through the boundary pause and rollback below. Outside a boundary pause, independent eligible work in the active boundary can proceed. Nothing currently eligible means yield with visible blockers, not that a boundary or bid is complete. A human-review wait keeps the affected work-item ID occupied against further execution until disposition; the admission/failure mechanism remains to be designed and tested. No-bid, authorised exclusion and retirement have their separately specified meanings.

**Boundary-wide pause for a potential earlier-boundary rethink.** When a human or AI finding indicates a potentially material issue that may require reconsideration in an earlier boundary—for example, a pre-planning answer challenges the solution or a WP—record the finding and immediately pause new execution and substantive review submissions across the active boundary while the responsible human decides. Uncertain materiality or impact is escalated, not silently treated as local. The application preserves and displays the reason, affected boundary and review state; reviewers may retain or save local drafts, comments and findings. The responsible human can inspect evidence and submit the decision and information needed to resolve the trigger while ordinary candidate approvals in the paused boundary remain blocked. Do not dispatch earlier-boundary execution while the pointer remains at the paused boundary; if the human authorises the return, move the pointer and then permit the corrective work there.

If the human rejects the finding or decides no earlier-boundary rethink is required, record the rationale, lift the pause and resume on the unchanged basis, subject to any other applicable changes or blockers. If the human authorises the rethink, move the pointer to the required earlier boundary and flush the logical work pool of the boundary being left: cancel queued work; pause, safely stop or discard active work; invalidate its in-progress review requests and unsubmitted decisions; and mark **all finished work in that boundary as needing re-review**, not only items already known to depend on the finding. Preserve candidates, completed outputs, drafts, comments, findings and prior review history, but do not use old decisions as current until the item is reassessed against the resolved basis. Previously completed approvals remain historical. Dagu cancels or yields in-flight execution safely and the application fences late results and review decisions; a cancellation request alone is not proof of termination or permission to launch a conflicting replacement. Record and enforce the pause and pointer transition through the existing controlled writer/authority and readiness records before later admissions or approvals can race them. No raw finding itself changes an approved artifact or increments a scope input generation.

After the earlier-boundary work has been reviewed and the relevant human decisions made, move forward only through boundaries whose required work and authority are current. Reassess every finished item marked for re-review and each suspended item against the current exact basis. Re-review may retain an unchanged candidate or prior work with a recorded compatibility/no-effect assessment and any required rebind; otherwise revise and re-review it. Preserve human work and history, but do not treat an old approval as current without that disposition. A further authorised return to an even earlier boundary applies the same rule to the boundary being left; keep the other paused boundaries and their item states until revisited. Subsequent effective changes propagate to other dependent boundaries through existing impact rules. Same-boundary work is not automatically independent: a change to shared context, WPs or assumptions still triggers existing impact and stale-decision checks.

1. **Understand opportunity:** register sources; extract requirements, submission rules, criteria, constraints, facts, unknowns, contradictions and gaps; run AI-15 adversarial intake review on the original source batches and candidate interpretation/mappings. Build and review the compact versioned RFP profile (below) to seed approved knowledge retrieval before sections exist. Separate requirements for definitions to be produced during delivery from requirements already defined. Identify evident terms and material intake blockers. The human may pause or choose no-bid at any time; the first AI-03 assessment follows initial solution and WP planning (§5.2.2).
2. **Form initial solution envelope:** use the reviewed RFP-level engagement classification from AI-02 (§5.2.1) to resolve AI-04 instructions/skills programmatically. Propose business and technical direction only where applicable, design scope/boundaries, uncertainties and deferred definitions/decisions with relevant links. Do not invent detailed design or produce the delivery plan/price in this task.
3. **Plan response:** create or revise context-cohesive processing sections/content units (§5.1.3), map every requirement to units or explicit gaps and link client output positions independently, consolidate local topics and section mappings, identify typed generation prerequisites including shared baseline inputs, seed provisional WPs (including discovery/business definition and decision gates). Human approves initial direction, planning and permitted uncertainty, or requests targeted rework. AI-03 then assesses the initial proposed approach and WPs against the client terms; a human decides whether detailed generation may proceed, be limited, paused or stopped.
   AI-05 proposes each response unit's Tier 1, Tier 2 or manual-only disposition as described below; the human reviews the classification with the plan. Mixed questions retain traceable parts and client output positions.
4. **Process scopes requiring work:** initially all active processing scopes qualify; derive one worklist from the scope register, select oldest ready scope, and process its incomplete or potentially stale units using initial/resume/reconsider context as applicable. Select and validate context from current published envelope, section state and outstanding changes; publish permitted draft bundles atomically. Review significant findings immediately and batch routine reviews at scope checkpoints. Disposition every affected member before acknowledging the reviewed scope revision.
5. **Evolve design and plan:** material findings may require changes to envelope, interpretation, scope membership, WP register, estimates or decision gates. Stage affected change set; authorized human resolves material changes. On authorized publication, expand applicable selectors and explicit dependency impacts into processing scopes, aggregate change refs, mark them potentially stale and keep/add them on the same worklist (§9.4). Unprocessed scopes naturally use current inputs; a backward boundary transition additionally marks every finished item in the boundary being left for re-review even if no dependency change is known. Preserve stable IDs and client output order. Independent ready work may proceed only within the active boundary and under its applicable authority. No separate revision queue. Process pre-planning answers to their boundary gate, calculate eligible scenarios in the next boundary while scenario-dependent answers remain pending, then continue until in-scope work converges; if nothing can proceed, pause/escalate blockers or prerequisite cycles, never report convergence.
6. **Consolidate and test feasibility:** when all required Tier 1 units have been reviewed/dispositioned on the current basis and the planning inputs below are ready, compute a pinned scenario bundle, reviewing cross-section assumptions, WPs, estimate ranges, dependencies, discovery gates, delivery and commercials; if infeasible/unjustified, return to step 5. Tier 2 units may still be pending in the same scope and must not prevent this gate (see §9.4). Recalculate only if scenario inputs change; an empty list means current active work is synchronized, not a feasible or approved bid. This loop is human-led, bounded by agreed bid deadline/iteration limits, not autonomous negotiation. Unresolved material infeasibility blocks an unconditional proposal; seek eligible qualified alternatives, clarification or a no-bid/owner decision. Reassess whenever effective terms, qualification authority or uncertainty boundaries change, even without a new numeric calculation.
7. **Generate consolidated narratives and reconcile:** register required scenario-dependent narrative scopes as planned/dormant until their explicit scenario prerequisites are available; activate them on the same worklist then. Already active scopes whose scenario changes stay on the list, blocked until recalculation where necessary. Executive summary and cross-section content depend on accepted underlying sections, shared envelope, and relevant calculated delivery/commercial scenarios. Reconcile compliance, evidence, commitments, scope, qualifiers, schedule and price; any material corrections return to step 5.
8. **Approve and export:** authorized technical/delivery/commercial owners approve exact immutable responder baseline and format and verify agreed outputs. Export the explicit manual-only handoff alongside it; the bid team completes that material and approves any final submission outside the responder. Preserve previous baselines and all deferred delivery definitions/qualifications in relevant client-visible content.

Steps 2–6 may repeat from any material new finding, client response or human correction. Discovery-led proposals are not exempt from compliance: if the client demands a binding definition/commitment today, the absence must be resolved, disclosed as a permitted qualification/deviation, or treated as blocking. Completion means a defensible proposal, not zero unknowns. The engagement itself may later progressively refine business definitions, solution, scope and implementation estimate; the responder proposes those activities rather than executes them. Each stage has named owner, readiness checks, draft/approved status, visible blockers and linked feedback. Final closure additionally requires an empty worklist on the current indexed snapshot, reconciled derived outputs, all bid-time blocker dispositions and required human approvals. Authorized discovery/deferred decisions can remain unknown within explicit bounds. The final acceptance checklist applies to offer approval, not to an authorised no-bid closure; §5.8 defines its separate decision evidence and suspension semantics.

**Solution-to-work-package flow.** After RFP-first section/question formation and engagement classification, incorporate relevant supporting inputs and form the initial business/technical solution direction, including discovery, definition, implementation and other applicable aspects. Response planning seeds provisional WPs across those aspects, not just software build, with intended deliverables, relevant assumption boundaries, dependencies and early role estimates where defensible; an unknown deliverable, effort or dependency is recorded explicitly. WPs are the canonical model of proposed delivery work and effort; the solution remains the design authority and source evidence remains the authority for factual claims. Link WPs to supported solution components and client requirements; mark and explain responder-proposed enabling or additional work that is not explicitly requested.

Detailed section/question processing is a second pass over RFP coverage using the current solution, relevant WPs, assumptions and evidence. It can expose omitted work, refine an estimate or WP, or propose a solution change; authorised changes propagate to affected WPs and answers through the existing worklist. Questions solely about company credentials or existing capabilities are identified for manual completion outside the responder as described below. Record known deadlines and resource constraints and flag apparent conflicts early without claiming schedule feasibility. Delivery planning subsequently assesses WP effort, dependencies, capacity and deadlines; infeasibility may lead to a human-authorised solution/delivery alternative or qualification and targeted re-entry. Costing uses the reconciled WP and scenario basis; neither a schedule nor a calculable cost alone authorises a commitment.

**MVP question tiers and manual handoff.** The reviewed response plan records an existing unit's processing disposition and prerequisites, not a second worklist or service. Tier 1 comprises solution/WP/effort-related questions to be answered and reviewed before delivery planning. Tier 2 comprises questions whose answers depend on subsequent delivery planning, milestones, schedule or costing; each identifies the actual scenario/milestone prerequisites it needs. Classify by dependency, not wording alone: a delivery-approach question can affect the solution or ask for the resulting plan. Split or separately disposition mixed questions where needed, preserving exact requirement and client-output links. Questions solely about company credentials or existing capabilities are manual-only: retain their text, source/output refs and manual disposition in the existing plan/coverage view and hand them to the bid team for completion outside this responder. Do not send them to AI-08, claim they were answered, or treat manual completion as a responder workflow gate. If a mixed question includes solution-relevant work, process that part in the appropriate tier and hand off only the manual part.

Begin ordinary Tier 1 AI-08 processing only after AI-04's initial solution and AI-05's first pass over the complete identified requirement inventory and initial WP set have been reconciled and reviewed under OP-2.5, and the OP-2.7 human disposition permits it. The existing authorised plan, inventory/batch coverage and assessment/disposition refs record this milestone; no new gate or artifact is required. First pass does not mean every estimate is final: authorised unknown or conditional work remains explicit; a missing required approved basis blocks the affected answer. Feedback after the initial pass revises affected records through the existing authority and worklist, not a complete restart by default.

Start ordinary delivery planning only when all required Tier 1 units have a current human-reviewed disposition, the relevant current solution/WPs/assumptions are authorised for the intended purpose, and no unresolved material Tier 1 finding or required correction remains. Record the current unit dispositions and plan/input refs in the existing readiness/snapshot record. A Tier 2 unit can remain pending within an otherwise active section; do not require the entire section or worklist to close to meet the Tier 1 gate. Manual-only items neither satisfy nor block that gate. Scheduling additionally requires its applicable WP effort, dependencies, constraints, gates and calendar/capacity inputs; costing requires its selected coherent plan/team basis and applicable rates and commercial inputs. Explicit unknowns permit only an appropriately labelled partial or conditional result where authorised, never an invented firm date or total. Once the relevant scenario output exists and other prerequisites are met, process the corresponding Tier 2 units through the ordinary AI-08, review and feedback flow. A Tier 2 finding may trigger an authorised solution/WP rethink, affected Tier 1 reconsideration and scenario recalculation; currentness and approval must be re-established before dependent results are used.

For outcome-based work, estimate productive effort by role/skill before forming a team. First produce an initial dependency-based plan and role demand by period; then form a role-based delivery team and allocations against that plan. The delivery owner balances continuity of team membership against deadline, required skills, capacity and cost, reviews gaps and short assignments, and may revise the plan or propose a solution/WP change. A client-requested staff-augmentation team is an input constraint, not a team inferred from the outcome plan. In a mixed request for an outcome and an additional team, assume the team is for separate work unless the RFP establishes otherwise or the bid team explicitly proposes an allocation to the outcome. Record that basis as an assumption, not a client fact; where wording is materially ambiguous or conflicts with the proposed basis, seek clarification or record an explicit assumption for review. During team formation record any allocation to outcome work and resolve its impact on capacity and cost; an unresolved material relationship is not a complete combined basis. Cost the reconciled team/time and work basis only after this assessment.

#### End-to-end flow, reviews and feedback

This walkthrough explains how the stages above work together in the MVP. It is a reading guide to the task contracts in §6.3, the human review rules in §7.2.1 and the operation inventory in §13.1; it does not add an approval, agent, queue or task contract. The diagram shows the usual route and the material return paths, not a requirement to execute every optional reviewer on every item. The labels on the arrows state what causes the transition.

```mermaid
flowchart TD
    SRC[Register and convert original sources]
    EX[AI-01: interpret source batches]
    PROF[AI-02: propose profile and section/topic seeds]
    INREV[AI-15: challenge intake against original sources]
    IH[Human: resolve material intake findings and review seeds]
    SUP[Interpret and review supporting source batches]
    SOL[AI-04: propose initial solution]
    WP[AI-05: propose sections, questions and WPs]
    PLANREV[Code checks and human: review solution and plan]
    EARLY[AI-03: assess initial proposal against client terms]
    START[Human: decide whether and how to proceed]
    CTX[AI-06: prepare or refresh section context]
    CTXREV[AI-07: adversarial context check]
    CTXH[Human: review context and findings]
    ANS[AI-08: prepare answer package]
    STRUCT[Code: check structure, refs and current base]
    REVIEW[AI-09: independent review of answer candidate]
    ANSH[Human: review complete answer package]
    SCOPE[Consolidate section and disposition its members]
    DELIVERY[Reconcile WPs; plan dependencies, demand and team]
    COST[Calculate cost and price from the same scenario]
    FEAS[AI-03: reassess commitments against the scenario]
    COMH[Human: review feasibility and commercial treatment]
    TIER2[Boundary 5: answer, AI-review and human-review scenario-dependent questions]
    NARR[AI-12: prepare consolidated narrative]
    FINAL[Final reconciliation and required human approvals]
    EXPORT[Publish and export approved baseline]
    FEEDBACK[Record finding and route relevant feedback]
    STPAUSE[Pause current stage; preserve pending reviews and drafts]
    STRESUME[Re-query current-stage readiness after pause]
    DECIDE[Human owner: decide material change, uncertainty or dispute]
    IMPACT[Publish authorised change; identify affected work]
    PAUSE[Pause or authorised no-bid]
    RESUME[Record rejected finding or no-effect rationale]

    SRC -->|"readable source and anchors available"| EX
    EX -->|"primary RFP interpreted"| PROF
    PROF -->|"candidate interpretation and seeds ready"| INREV
    INREV -->|"serious or critical finding; correct and re-review affected batch"| FEEDBACK
    INREV -->|"no serious or critical findings; candidate and minor findings presented"| IH
    IH -->|"seeds reviewed; material issues dispositioned"| SUP
    SUP -->|"supporting batches interpreted and AI-15 reviewed"| SOL
    SUP -->|"intake finding or source gap"| FEEDBACK
    SOL -->|"initial solution candidate available"| WP
    WP -->|"initial sections and WP candidates available"| PLANREV
    PLANREV -->|"initial direction and plan authorised"| EARLY
    PLANREV -->|"automatic check fails or human requests revision"| FEEDBACK
    EARLY -->|"assessment and open exposures available"| START
    START -->|"ordinary or bounded diagnostic work authorised"| CTX
    START -->|"pause or no-bid authorised"| PAUSE
    START -->|"revised solution or WP requested"| FEEDBACK
    CTX -->|"candidate baseline and evidence prepared"| CTXREV
    CTXREV -->|"check complete; findings presented"| CTXH
    CTXREV -->|"omission, conflict or insufficient evidence"| FEEDBACK
    CTXH -->|"baseline reviewed and permitted for this purpose"| ANS
    CTXH -->|"human requests context correction"| FEEDBACK
    ANS -->|"candidate answer and delivery impact produced"| STRUCT
    STRUCT -->|"structural check fails or base is stale"| FEEDBACK
    STRUCT -->|"answer candidate passes structural checks"| REVIEW
    REVIEW -->|"no serious findings; lesser issues presented"| ANSH
    REVIEW -->|"serious answer-only issue; correction and re-review"| FEEDBACK
    REVIEW -->|"same serious issue persists after correction, or rethink/authority needed"| ANSH
    ANSH -->|"required package dispositions complete"| SCOPE
    ANSH -->|"human requests correction or material change"| FEEDBACK
    SCOPE -->|"another question can reuse reviewed context"| ANS
    SCOPE -->|"new section or shared context needs preparation"| CTX
    SCOPE -->|"boundary 3 complete; pointer advances to boundary 4"| DELIVERY
    DELIVERY -->|"reconciled plan and staffing basis eligible"| COST
    DELIVERY -->|"deadline, skill, capacity or dependency conflict"| FEEDBACK
    COST -->|"consistent scenario calculated or explicit gaps retained"| FEAS
    FEAS -->|"assessment and scenario available"| COMH
    COMH -->|"boundary 4 complete; pointer advances to boundary 5"| TIER2
    TIER2 -->|"boundary 5 complete; pointer advances to final reconciliation"| NARR
    COMH -->|"solution, plan or commercial revision requested"| FEEDBACK
    COMH -->|"pause or no-bid authorised"| PAUSE
    NARR -->|"narrative reviewed with underlying scenario"| FINAL
    FINAL -->|"exact eligible baseline approved"| EXPORT
    FINAL -->|"reconciliation or human review finds a defect"| FEEDBACK
    FEEDBACK -->|"local repair permitted; route existing task"| ANS
    FEEDBACK -->|"context-only correction; refresh and review"| CTX
    FEEDBACK -->|"source conversion needs correction; earlier-stage pause applies when relevant"| SRC
    FEEDBACK -->|"source interpretation needs correction; earlier-stage pause and authority where required"| EX
    FEEDBACK -->|"engagement profile or seed needs reconsideration; earlier-stage pause where required"| PROF
    FEEDBACK -->|"potential material earlier-stage rethink"| STPAUSE
    STPAUSE -->|"human must decide whether to rethink"| DECIDE
    FEEDBACK -->|"material decision, dispute or unclear impact"| DECIDE
    DECIDE -->|"human authorises solution rethink"| SOL
    DECIDE -->|"human authorises WP or estimate rethink"| WP
    DECIDE -->|"human-authorised direct correction under existing authority"| IMPACT
    DECIDE -->|"human rejects finding or finds no material change"| RESUME
    DECIDE -->|"pause or no-bid authorised"| PAUSE
    RESUME -->|"answer review remains"| ANSH
    RESUME -->|"stage pause lifted; recheck current basis"| STRESUME
    RESUME -->|"consolidation continues"| DELIVERY
    IMPACT -->|"shared section context needs refresh"| CTX
    IMPACT -->|"answer affected; current context still valid"| ANS
    IMPACT -->|"delivery or commercial basis changed"| DELIVERY
```

**How to read the return paths.** An arrow into `Record finding` does not mean that the failed artifact was approved or changed. Code, AI-15, AI-07, AI-09 and a human can each report a finding. Dagu uses the existing operations to route it: a permitted local repair can be proposed without first obtaining a new material business decision, while a material scope, solution, estimate, assumption or commitment change follows its existing human authority. An uncertain or disputed impact is sent to the responsible human. A task may stage a correction; it cannot make a material decision effective. Once an authorised change is published, the application identifies affected records and returns them to the same scope worklist. A previously accepted answer is reconsidered if affected; it is not automatically rewritten. Unrelated ready work can continue where its prerequisites and purpose permit.

A failed check can also yield a **blocker**, rather than an immediate repair: missing or inaccessible mandatory evidence, a budget that cannot hold required evidence, an unresolved conflict, an exhausted retry limit or missing authority is recorded with its owner and disposition. The affected acceptance or commitment stays blocked; any separately authorised diagnostic work is subject to its stated limits and cannot cause AI-08 to use an unapproved solution, WP or required assumption. The human can request clarification, accept an eligible qualification, pause or choose no-bid. A human no-bid decision can occur earlier than shown. For clarity, the diagram omits repeated arrows to pause and from each intermediate human gate back to feedback; these rules apply throughout the flow.

**1. Intake: interpret and challenge the original RFP.** Code registers and converts the primary RFP, retaining the original source and location anchors; conversion gaps are not treated as empty content. AI-01 interprets bounded source batches. AI-02 uses the initial interpretation to propose the engagement profile and provisional sections/topics. AI-15 independently compares each original batch with those candidates, looking for missing or distorted requirements, lost conditions and incorrect mappings. Serious or critical findings return as feedback with the previous output and current context to AI-01/02; AI-15 then re-reviews the whole affected batch until only minor findings remain or escalation is required. Human review dispositions remaining findings and approves the exact candidate and seeds needed for supporting-document classification. Supporting documents are then interpreted and reviewed in bounded batches under the same principle. If a finding concerns conversion, correct or obtain the source representation first; if it concerns interpretation or classification, route the evidence to AI-01 or AI-02. Do not silently publish an unreviewed correction or infer that a clean AI review proves completeness.

**2. Initial solution and work packages: turn the RFP into a delivery proposal.** AI-04 proposes the business and technical direction at the level supported by the evidence, including discovery or definition where needed. AI-05 uses that direction and the identified requirement inventory to propose the response structure and WPs. A WP can cover software, discovery, definition or another delivery activity; it records its purpose, intended deliverable or unknown, relevant assumptions, dependencies and indicative role effort or unknown. Code checks explicit coverage, references and prerequisite consistency; the human reviews the solution direction, meaningful WP cuts, scope, estimate basis and gaps. A missing requirement, overlapping WP or unsupported estimate becomes feedback to AI-04 and/or AI-05. The proposed correction follows the same plan and authority rules as the original; no feedback-specific agent or output schema is introduced.

After the initial solution and WP plan are reviewed, AI-03 assesses the proposed approach against the client terms. The human decides whether detailed response work may proceed, be limited to a diagnostic purpose, pause or stop. This is a preliminary assessment: an approved initial plan does not establish a feasible schedule, price or final commitment. For pure staff augmentation, the plan can be a single capacity WP and does not invent an outcome or technical design.

**3. Section context: review the evidence before reusing it.** For a ready section, code selects authorised, current evidence and AI-06 proposes a compact baseline. AI-07 challenges a new or changed baseline before human review. A full review considers a new baseline or broad/uncertain change; a targeted review can use a smaller context and an approved cheaper model or budget for a local change, provided it includes the changed passage, relevant surrounding context, feedback and original evidence. If the check or human finds a missing condition, misstatement or conflict, the finding returns to the appropriate source/mapping correction or AI-06 refresh and is reviewed again as applicable. Unknown impact, insufficient mandatory evidence or budget overflow expands the review or escalates; it is not a pass. A reviewed baseline is reused for ordinary questions until a relevant change requires reconsideration. AI-07 cannot discover evidence absent from what it is given; AI-15 addresses intake separately, without making completeness certain.

**4. Questions: answer from the evolving solution and WPs.** For each ready question, AI-08 receives its exact requirement, reviewed baseline, authorised source evidence and the current internally approved solution, applicable WPs and assumptions with their exact authority/scope/purpose refs. If a known required basis is pending, rejected, stale or not approved for that use, the affected answer waits; independent questions may proceed. It produces an answer candidate and its declared coverage, evidence, assumptions, design contribution and delivery impact: reuse current WP work, state no incremental work with a reason, or report a potential gap/unresolved impact as a finding. It does not author a WP candidate or size new/incremental WP work. Code rejects invalid structure, missing required references or an incompatible base and can route a bounded repair. AI-09 independently reviews each structurally valid AI-08 candidate before human review. Serious answer-only findings trigger automatic feedback to AI-08 and a fresh AI-09 review of the corrected candidate; a recurring serious issue after that correction escalates to the human. Regardless of an AI pass, a human reviews every applicable part of the complete answer package before acceptance, including the estimate or assumption consequences. The reviewer can accept compatible parts, request specific changes or leave parts pending; partial acceptance is not approval of the whole answer.

A question can reveal that the earlier interpretation, context, solution or WP was incomplete. Capture that observation as feedback with its source and target. A human must approve a significant solution/WP rethink before Dagu routes it to AI-04/05; that decision does not approve their eventual candidate. Routine answer-only repair uses its normal path. Until the proposed material change is reviewed and published, the existing authorised record remains the current basis and affected claims remain pending or explicitly conditional. An independent answer may proceed only on its own authorised current basis; AI-08 cannot use a pending solution, WP or required assumption, even as a provisional answer basis. An approved indicative WP can remain uncertain or conditional without being an unapproved candidate. After publication, reconsider affected answers and preserve an unchanged answer only with an appropriate review or no-effect disposition.

**5. Delivery, teams and costing: test the proposal as one scenario.** Once the relevant work is ready, consolidate the canonical WPs; use AI-11 only where semantic reconciliation is needed. AI-11 reports overlaps and recommendations; the delivery owner decides whether to authorise a rethink, after which AI-05 authors any WP revision and the owner separately reviews its candidate. Calculate an initial dependency-based plan and role/skill demand from productive effort, then form and review a team against that plan, considering continuity, skills, capacity and dates. A client-requested additional team is treated under the reviewed separate-work assumption unless it is explicitly allocated to outcome work. Convert outcome effort to contracted time using the reviewed availability assumption; do not discount the billable time in a pure staff-augmentation request. Cost the reconciled team/time and work basis once, using the same scenario inputs and applicable rate units.

A missed deadline, skill gap, unknown estimate or commercial conflict is a finding, not an instruction to silently reduce scope or increase staffing. The human reviews viable alternatives. A material solution or WP change returns to AI-04/AI-05 with the relevant constraints and normal approvals; affected answers and derived scenarios are reconsidered. AI-03 then assesses the calculated scenario and relevant client terms. A calculable number alone does not establish that the commitments or qualifications are eligible.

**6. Consolidated proposal and final review.** When its scenario and accepted underlying inputs are eligible for the intended purpose, AI-12 prepares the consolidated narrative through the normal member flow. Code reconciles the required artifacts, revisions and numerical references; AI-09 or a human performs targeted final semantic review, and the authorised owners make the required decisions on the exact baseline. A failed final check or requested correction returns a finding to the same routing process. Only an eligible approved baseline is exported; submission remains a human action. An authorised no-bid preserves the residual work and stops bid execution without pretending the proposal is complete.

**What travels back as feedback.** The common feedback record carries the observation, origin, exact target and revision, supporting source/evidence, owner and status; it links the original candidate and manifest when needed, plus the current applicable base and relevant constraints. The receiving task gets only the feedback and artifacts relevant to its existing purpose: for example, AI-01 receives the source passage and interpretation being challenged; AI-04 receives the affected design and constraints; AI-05 receives the relevant requirements, solution, WP/plan revisions and estimate basis; AI-06 receives the context and evidence; AI-08 receives the answer and current authorised basis. Feedback is an observation to assess, not a command, approved change or automatic client clarification. A finding against an older revision must be explicitly checked or rebound against the current base. Record the review decision, resulting candidate and publication/disposition so reviewers can trace why a change occurred.

**Worked return path A — a question exposes a third interface already in the RFP.** Initial intake and the integration WP describe two interfaces. While answering a later question from the same original RFP, AI-08 notices wording that suggests a third. The question and its original source anchor enter the feedback record; no new client clarification is assumed. The reviewer assesses the evidence. If the source was misinterpreted, AI-01 reconsiders that source under its normal contract. Only after a human authorises the significant rethink does AI-04 reassess the solution if needed and AI-05 propose the affected WP, assumption and estimate changes. The appropriate human reviewers accept, request revision or reject each material proposal. When an authorised revision is published, the affected section contexts, answers and delivery/commercial scenario are reconsidered through the existing worklist. If the wording does not establish a third interface, the finding is resolved or remains an explicit uncertainty; the system does not manufacture one.

**Worked return path B — delivery planning cannot meet the requested date.** The WP estimates and dependencies produce a preliminary plan that exceeds the RFP deadline. The delivery owner considers team capacity, skills, continuity and feasible alternatives. If an alternative requires changing the solution or WP scope, the human authorises the rethink first; the schedule finding, authorisation and date/skill constraints are then supplied as feedback to AI-04/AI-05. Their candidates go through normal review and separate approval. Once an alternative is authorised, affected question responses and WPs are reconsidered, the plan and price are recalculated from one current scenario, and AI-03 reassesses the commitment. A later date or reduced scope remains a proposal or qualification unless the relevant client terms and authority establish otherwise. If no eligible approach is supported, the human pauses, seeks clarification or authorises no-bid.

### 5.2.1 Compact RFP profile and engagement classification (bootstrap contract)

RFP.md or a small structured record includes a human-correctable profile with stable ID/revision, domain/industry, business objectives and source anchors, **one RFP-level classification** (one or more of the types below), a concise evidence-based rationale explaining the nature/mix of the engagement, major known definitions/unknowns, required capabilities/topic seeds, client evaluation priorities and eligibility constraints, known scope bounds, owner and review status. Use explicit unknown values; never infer client priorities as facts. AI-02 proposes this classification in its first primary-RFP interpretation/consolidation pass, before supporting input classification. Supporting sources and clarifications can refine it. Human reviews/corrects it through the existing profile/plan review; material unresolved ambiguity is a finding for owner disposition before ordinary AI-04 binding, not a silently chosen default.

| Type | When applicable | AI-04 business design objective | AI-04 technical design objective |
|---|---|---|---|
| Defined implementation | Client has substantively defined what must be implemented | Understand/validate supplied business definitions; identify gaps, preserve client authority | Propose technical solution against defined requirements and constraints; detail only where evidence permits |
| Discovery-led implementation | Important business definitions/requirements are to be produced during engagement | Identify known capabilities, boundaries and definitions still required; leave unknowns explicit | Indicative architecture/options, constraints and dependencies on future business definitions; do not invent those definitions or assume scope by assertion |
| Business transformation / consultancy | Primary purpose includes business design/advice, not necessarily software implementation | Propose justified business direction, processes/operating model or definitions to produce, at appropriate maturity | Include only the technical design necessary for agreed scope; explicitly not applicable or unresolved where appropriate |
| Staff augmentation | Client requests people or team capacity for a period rather than a defined outcome | Capture requested roles, capacity, duration and constraints; no invented delivery outcome or business design | No technical solution design unless requested or needed by an evidenced mixed scope; record not applicable where justified |

A mixed RFP has multiple applicable types plus a short narrative explaining the mix (e.g. defined legacy migration alongside discovery-led onboarding, or delivery outcomes alongside team capacity); no workstream IDs for classification, workstream-level types, per-section classification or new taxonomy is required. Classification describes what is procured, not how the response is partitioned. Do not create type combinations as new categories. An absence of detail alone is not evidence that the client requested staff augmentation. Business and technical maturity can vary independently across individual design elements: a mandated technology may be defined while business processes are unknown. A single type is not proof every element is defined, and classification does not determine commercial eligibility.

The effective reviewed profile is a mandatory AI-04 input. Code selects the base solutioning prompt plus the configured instruction and applicable existing skill additions for all selected types in one deterministic binding, deduplicating repeated material; pass the rationale and relevant evidence as data. The agent applies instructions to the actual scope and maturity evidenced, not uniformly to every element of a mixed RFP. Explicit authority and no-invention constraints take precedence; if applicable instructions conflict materially or exceed a required budget, surface a configuration/owner issue rather than silently apply one type or call another model to route. No additional classifier or solutioning invocation simply because multiple types apply.

Changes to the classification or material rationale after supporting evidence/clarification are staged and approved under existing profile/plan authority. Re-resolve the binding and reconsider the affected design under the current evidence, using existing applicability and dependency links to identify scopes for potential review; a classification change itself is not a request to regenerate every answer. A relevant profile/authority/binding change invalidates incompatible pending executions; actual design changes propagate to delivery and commercial dependents via OP-X and the same worklist. Preserve historical bindings and no-effect dispositions. If the affected scope is unclear, conservatively review the authorised RFP scope. Cosmetic wording/no-effect changes need no model call. No separate workstream classifier, registry or task router beyond existing task configuration.

The profile remains a compact selection aid, not a duplicate solution or independent knowledge store. Before normalized requirements and section tags exist, use available profile fields, source headings and operator seeds to select bounded existing configured skills/explicitly linked guidance. No automated text/semantic lookup or shared knowledge infrastructure.

### 5.2.2 Initial and recurrent commitment feasibility (MVP)

After AI-04/05 establish the initial solution and WPs, and before committing to detailed section generation, AI-03 reviews the proposed approach and combined commitments, not merely intake completeness or numeric affordability. The assessment is preliminary while delivery planning and costing remain incomplete; AI-03 reassesses the resulting scenario after those stages. Identify fixed price/date, progressively defined business scope, outcome/SLA guarantees, acceptance and rework obligations, decision rights, external dependencies, change-control mechanisms and the responder's mandate. These are examples rather than a hard-coded rejection list. Fixed price and progressive definition can be compatible where the obligation is sufficiently bounded and the relevant conditions are effective.

Use the existing planning/review recipe and requirement/decision register to identify interactions (commitment groups, §6.2.1). Record a versioned decision/assessment: exact clauses and qualifiers, nature of uncertainty and responsible party, scope and impacts, which bounds are evidenced/proposed/rejected, exposure boundedness (§12.4), options, owner, deadline, required human decision and next trigger. Disposition the requested commitment as supported at present, conditional/clarification required, unsupported on available evidence, or explicit conflict with a mandatory term. A supported preliminary assessment is not final commercial sign-off. Unsupported does not assert mathematical impossibility or legal invalidity.

Review the initial assessment with the bid owner and relevant domain/delivery/commercial/legal authority as applicable. Permit independent drafting or a specifically bounded diagnostic investigation (named questions/scopes, maximum attempts/time and decision deadline) without granting permission to offer unconditional commitments. Pause if material prerequisites are missing and further investigation is not authorised; seek clarification, an eligible alternative, or no-bid. Reassess at material findings, approved/withdrawn assumptions, new client evidence, section checkpoints and consolidated scenarios; no need to re-run untouched assessments. An unchanged assessment does not generate another scope invalidation. Do not rely on waiting until every answer is written to discover an evident commitment conflict. Use an existing Decision and Feedback record and the same MVP Generate/Revise workflows, not a separate risk agent or service.

### 5.3 Shared solution envelope and progressive definition

SOLUTION.md remains one concise governing view of **business and technical solution design**, with individually identified components, design decisions and relevant links (not a second proposal or a monolithic prompt). Neither dimension is compulsory when clearly outside the engagement. Preserve separate business/technical applicability and maturity; do not create an additional design platform.

| Area | Owns | Relationship to solution design |
|---|---|---|
| Business design | Capabilities, functional behaviour, business processes, operating model, business requirements/definitions where applicable | Part of solution design; may be supplied, proposed, unresolved or deferred |
| Technical design | Architecture, technical components, integrations, data and technology constraints/options where applicable | Part of solution design; may depend on business definitions or be independently mandated |
| Delivery design | How to discover/define/design/develop/implement/release, execution/approval responsibilities, canonical WPs, role effort, dependencies and schedule | Separate artifacts (§§10–11); consume solution inputs and link discovery deliverables/gates to unresolved design definitions; feasibility may trigger design change |
| Commercial proposal | Pricing, rates, contractual commitments/qualifications, exposure and offer eligibility | Separate commercial and decision records (§§5.2.2,12); reference solution and delivery bounds; terms/feasibility may trigger design change |

The envelope summarises evidenced design objectives and known constraints, agreed/proposed business and technical direction, alternatives, assumptions that bound design, unknowns/contradictions, intentionally deferred design definitions and decisions, and unresolved design blockers (linked to source, owner and affected sections). Reference relevant discovery objectives, commitment assessments, WP or commercial decisions where useful; do not redefine or duplicate their canonical contents. Distinguish business operating-model responsibilities from project execution/acceptance responsibilities; distinguish a business/technical scope boundary from the legal/price effectiveness of a qualification. A constraint originating in delivery/commercial terms may constrain the design through a link without being owned by the design.

Assess definition maturity of each relevant **business or technical** element (unknown, hypothesis, bounded/indicative, defined), with evidence and design scope, independently of other elements and approval status. An approved bounded proposal is not a defined solution; a technology mandated by the client may be defined while the business process is unknown. Use explicit not-applicable status for a genuinely excluded design area; absence of evidence is not not-applicable. No mandatory workstream or per-section engagement classification. Distinguish a fact from an assumption, and an unknown intentionally to be defined during execution from an unresolved bid-time blocker. Do not manufacture assumptions to substitute for undefined business processes. For example, identify an approved future-state onboarding process as a required future business definition, linked to a discovery objective; delivery design proposes workshops and estimates the work, rather than inventing the future process.

AI-04 proposes the initial envelope using the RFP-level classification and reviewed evidence. Human approves its bounded direction; subsequent answers can elaborate, consume or challenge scoped business/technical elements and propose material changes. Material design scope, business definition, architecture or design assumption/uncertainty change requires authorised decision on an exact candidate; ordinary non-material elaboration may be staged under existing policy. A related delivery/commercial change is handled in its own records and approval boundaries, coordinated through dependencies; no automatic commercial commitment from design approval. Index component/decision/assumption/discovery IDs and revisions independently of the envelope file for impact identification; an authorised backward boundary transition also marks all finished work in the boundary being left for re-review even when no dependency impact is known. Cross-area findings can trigger OP-X or AI-04 reconsideration through the existing worklist, never a new design/feasibility queue. A provisional solution does not authorize use of pending durable knowledge; feedback and proposals remain distinct from approved facts.

### 5.3.1 Assumption semantics and uncertainty disposition

An assumption may bound quantities, complexity, participation, review effort, timing, dependencies or responsibilities without determining future business definitions. For each material assumption record independent facets:

- **Purpose(s):** estimation basis, delivery prerequisite, proposed scope boundary, proposed commercial qualification (multiple allowed; explicit linkage where one proposition plays several roles).
- **Necessity and traceability:** why this assumption is needed (including what cannot be known or estimated without it), exact proposition/boundary, rationale/evidence or explicit lack, scope/affected work and design refs, consequence if invalid, validation action/trigger and client-facing treatment. Stage a new or changed assumption with this basis; human owner approves exact revision and intended purpose(s) with rationale before it is treated as an effective assumption. Previously authorised assumptions may be reused at the same revision within their approved scope/purpose without a duplicate gate; material change or scope/purpose expansion requires renewed approval. Every answer review exposes assumptions used or proposed, or explicitly none. Pending/rejected assumptions cannot silently support an accepted unconditional answer or approved estimate; authorised conditional modelling remains distinct from authority to offer.
- **Internal modelling authorisation:** proposed, authorised for conditional modelling, withdrawn; exact decision, permitted scenario and reviewer. Internal authorisation permits calculations, not client consent.
- **Client position:** unknown/not asked, clarification pending, accepted, rejected, disputed or superseded; exact authoritative source/version or explicit lack of evidence.
- **Effectiveness for the particular proposed commitment:** not established, proposed qualification only, effective for this offer as reviewed by authorised commercial/legal owner, ineffective/rejected, or not applicable; basis, precedence constraints, approval and required action. Client acknowledgement is not itself proof of contractual effect. Preserve both client position and internal judgement; neither model nor reviewer can invent a client amendment.
- **Uncertainty disposition and response:** evidence-backed defined input; intentionally delivery-defined within established limits; estimable/ranged uncertainty; unresolved bid-time information/authority; potentially open-ended obligation or incompatible constraint. These may coexist (e.g. delivery-defined processes with a bid-time qualification blocker); record linked discovery objective, clarification, exposure decision and affected WPs/scopes rather than forcing everything into one maturity label.

For example, estimate workshops and the effort to produce an approved operating model; do not assume the eventual approval hierarchy, process rules or business organisation. A maximum number of discretionary review rounds can be an internal model input and proposed contractual qualification; it does not cap supplier defect correction or become effective if the client refuses it. Distinguish original defects against agreed acceptance criteria, bounded design iteration, change to a previously approved baseline, and new scope; supplier bears the former under the proposed arrangement, while the treatment of the latter must be evidenced rather than inferred. Where client acceptance/control, deadlines or change rights determine exposure, ask for their authority and consequences, not invented process definitions.

An internally approved conditional scenario may use proposed/rejected boundaries solely as clearly labelled counterfactual/diagnostic input (not as accepted requirements); client-facing alternatives may reference proposed boundaries only if permitted and explicitly qualified. A mandatory condition contradicted by a qualification cannot be marked compliant. On a material client-position or effectiveness change, publish authorised disposition, mark affected scopes through applicability plus reverse links, and review estimates, scenario eligibility and narratives; unchanged delivery methodology need not be regenerated.

### 5.4 Source authority, amendments and conflicts

Record source owner, authority category, effective date, scope, status, supersedes/amends and exact affected fragment or requirement IDs. An approved bid policy defines source precedence by subject matter (client requirement, legal/commercial term, internal capability, delivery decision, strategy). An official amendment may supersede specified original clauses only; unrelated clauses are preserved. Informal communications and historical material are evidence or candidates, not automatically overriding current authorized instructions. Internal sales strategy or guideline cannot override a mandatory client or contractual condition.

Do not infer binding legal interpretation solely from recency, an LLM verdict or a generic ordering. Apply explicit precedence where defined; unresolved material conflict is assigned to the appropriate authorized owner (bid, legal/commercial, architecture or SME) with both source locations, options, impacts and decision deadline. Store rationale and exact affected records. Approved interpretation is not permission to misrepresent client wording. Before submission confirm no unresolved mandatory/blocking conflict.

### 5.5 Compliance, commitments and evaluation

For each requirement retain exact wording, applicability, mandatory/desirable status, acceptance criteria, scoring/weight if explicitly supplied, coverage links and one reviewed compliance disposition:

- compliant (proposed scope satisfies requirement);
- partially compliant (limitations/conditions explicitly stated);
- alternative proposed (different solution to same need);
- non-compliant (explicit deviation);
- requires clarification (information missing or conflicting);
- not applicable (justified and reviewed).

Track coverage separately: a response can address a non-compliant requirement. Mark material claims as existing verified capability, proposed implementation commitment, contractual/SLA commitment, optional capability, conditional assumption, or general positioning. Do not convert proposed or aspirational capability into verified fact or binding commitment. Every material factual/contractual claim requires supporting evidence or authorized decision; unsupported claims are flagged or qualified. The bid owner reviews deviations against client evaluation rules, without inventing scores or waiving mandatory requirements. Maintain requirement-to-disposition/answer/evidence trace through exports.

Compliance is assessed against interacting clauses and current qualification effectiveness, not just numerical reconciliation or the presence of a disclaimer. A proposed alternative that requires rejected conditions must be recorded as deviation/non-compliance (or clarification if unresolved), never compliant. An authorised internal risk exception cannot change client source authority, make unbounded exposure bounded or turn an ineligible offer into a compliant one. Owner review may explicitly approve an eligible qualified/non-compliant offer only under bid policy and submission rules; preserve the distinction.

### 5.6 Client clarification register

Create a clarification candidate when a requirement, evidence, scope, responsibility or assumption is ambiguous. A record includes stable ID, originating requirement/answer, exact question, duplicate links, impacts (solution/scope/time/cost), materiality, owner, client clarification deadline, proposed fallback assumption and status (candidate, approved-to-ask, sent, answered, resolved, closed-with-assumption, withdrawn).

MVP uses a simple register with human duplicate consolidation and human approval/sending of client questions. Automatic deduplication can be added later; retain stable links to all originating requirements. Client response is ingested as a new source with authority/supersession metadata. The owner resolves or escalates the affected decision/assumption and triggers indexed change impact. No automatic external sending. At deadline, an authorized owner may accept a clearly qualified assumption, conditional price or deviation, or leave it blocking; never mark unresolved information confirmed simply because time expired.

### 5.7 Responsibility allocation

Use existing responsibility fields/registers. Business operating-model and technical component ownership belong to solution design; project execution and acceptance/handoff responsibilities belong to delivery WPs, gates and linked assumptions/decisions. Use responder, client, third party, shared, or to be confirmed, with accountable owner; link rather than duplicate authority. Price only responder-borne work and costs under the selected commercial policy; client prerequisites are modeled as dependencies/milestones rather than responder labour. Shared responsibility must state split and effort basis; uncertainty generates clarification or provisional assumption.

### 5.8 Bid lifecycle, pause and terminal dispositions

Separate opportunity disposition from processing state and immutable export/submission status. Persist the authorised decision on the RFP record with reason, current snapshot, exact blocker/commitment/qualification evidence, options, unresolved items, owners and authority. The ordinary generation and revision loop has the following outcomes:

| Bid disposition | Processing / allowed artifact |
|---|---|
| Continue / limited feasibility investigation | Run only authorised work, including conditional drafts for diagnostic purposes; record permitted scope, review trigger and investigation limit. |
| Paused pending clarification, owner decision, deadline or blocker | Retain active/dormant/blocked state, reasons and current generations. No final offer; resume on authorised input/decision, recheck snapshot/approval and index. |
| Approved compliant offer | Current scenario supports requirements and all §14.2 checks/approvals pass; export exact baseline. Submission remains external/human. |
| Approved eligible qualified offer | Explicit qualifications/deviations, eligibility and human commercial/bid/legal review as applicable; all other applicable §14.2 checks pass. Never label compliant when conditions conflict. |
| No-bid (terminal for this run/opportunity) | Authorised decision with material blockers, alternatives and rationale or other stated business reason; stop dispatching members/calculations for this opportunity, preserve incomplete/dirty/dormant scope register and last-reviewed generations; no approved offer or submission. |

Human-authorised no-bid is a successful decision-support outcome, not a failed execution, completed proposal or forced worklist drain. Freeze the execution eligibility at the opportunity level rather than falsely mark scopes reviewed, delete them or create a separate queue. Reconstruct the residual worklist read-only for audit; record pending scopes/outputs, open clarifications/approvals, last scenario purpose, and no-bid decision digest. Cancel/yield controlled in-flight work at safe checkpoint; prevent stale workers publishing after closure (check disposition and snapshot at publication). A no-bid report is an internal decision artifact, never a submission-ready proposal. Learning runs and reusable-guidance promotion are outside the MVP. A new authorised reopening decision starts/resumes with preserved IDs, refreshed inputs and full applicable invalidation/approval checks; do not silently reuse the old approval. Agents may recommend no-bid, not authorise it. If no-bid is not yet approved, remain paused/blocked, not terminal.

## 6. Context engineering

### 6.1 Core principle

Move semantic discovery upstream: RFP-first classification, deterministic candidate retrieval, LLM synthesis once per section context revision, cheap question assembly. No normal per-question context-generation or validation model. Human review is essential.

On first processing or material refresh, OP-3.2 selects a bounded candidate pool from explicit potential-section mappings, bid-local business tags and known exact links, deduplicated and permission/current-revision filtered. AI-06 reads the selected original excerpts and section questions/requirements, current envelope, constraints, assumptions and decisions, and crafts a compact, structured section baseline with exact original refs, distinctions between fact, interpretation, proposal and authorised decision, unknowns, contradictions, related commitments, relevant approved bid-local guidance and estimate basis. AI-07 adversarially checks each new or changed candidate baseline before human review, using a full or targeted review under task policy (§6.6); material decisions require human authority. It is not a substitute for originals or proof of comprehensive selection.

For each question, prepare a fresh session with the **whole compact reviewed baseline by default**, plus exact question, mandatory original evidence/related clauses, explicit dependencies, latest authorised state and relevant scoped findings. Use a structured subset only if size forces it; never silently drop known mandatory evidence. Resolve task instructions separately. No fresh selection/synthesis/check solely because the next question differs.

Human or AI feedback may reveal missing evidence, contradictions or material change. Determine whether question-only repair suffices or shared context requires a corrected mapping, refreshed baseline and reconsideration of affected scope members. Effective material changes follow the same worklist; duplicates/no-effect findings do not loop. Where evidence is not already linked, a reviewer inspects supplied sources and stages mapping or exact-link correction; there is no automated broad retrieval fallback. Baseline validity is reviewed best current understanding, not a semantic guarantee. Ordinary answer state is an overlay, not a synthesis trigger. Preserve exact refs, generations and review dispositions; unrelated baselines remain valid.

Context layers: bid mandates/profile and envelope; section baseline and current scoped state/guidance; exact question requirements and evidence; execution instructions, previous answer and feedback where applicable. No inherited chat or uncontrolled memory.

### 6.1.1 Foundational context reuse across sections (normative MVP)

A reviewed section context baseline can be an explicit input to another section's synthesis, using the existing baseline entity, review policy and typed relationship index. A section describing enterprise IT landscape, common operating model or technology constraints is an example, not a special service or mandatory root section. The producer's baseline remains a compact evidence-linked interpretation, not a newly approved fact/decision or a complete answer. A consumer's baseline synthesises the relevant upstream understanding, scoped source excerpts and local inputs into its own compact working context; preserve original refs, qualifications, current effective decisions and known gaps. Supply original material evidence for high-impact claims; summary-to-summary paraphrase cannot replace provenance. Do not assume approval of foundational context approves every proposed architectural choice.

Distinguish three explicit generation prerequisite kinds: **reviewed baseline**, **reviewed/accepted response unit** (exact applicable acceptance status required) and **effective authorised decision**. A section may consume a reviewed current foundation baseline before all questions in the producer section are answered, if its own required inputs are available and the consumer belongs to the active boundary. An unresolved decision or required missing answer normally blocks its dependent operation/member; independent ready work in the active boundary proceeds unless a boundary-wide pause under §5.2 applies. Diagnostic uses of explicitly permitted provisional material retain flags and cannot satisfy an ordinary hard prerequisite or imply client commitment. Delivery-time discovery or release gates remain delivery dependencies, not automatically bid-generation prerequisites.

Dagu may yield the producer scope through the normal bounded-pass/readiness contract after a reviewed baseline publication makes another scope ready; no special nested scope or separate context queue. Application returns current prerequisite/readiness status and exact refs; it never schedules the consumer or generates an upstream baseline itself. The producer remains on the same worklist until its own required units and review are complete.

Record upstream baseline revision(s), relevant entries, original evidence and dependency reasons in consumer baseline/manifests. Deduplicate identical referenced material across local and upstream inputs; an ordinary question receives its own compact baseline, not a recursive dump of all ancestor baselines. Only supply additional exact input or upstream excerpt when required by the task, with recorded reasons and bounded budget. Do not suppress conflicting facts or known required original evidence as duplicates.

If the upstream input is materially changed, withdrawn, stale or awaiting required review, identify explicit consumers and affected scopes by reverse index and old/new scope associations; ordinary work requiring current foundational input cannot proceed using an obsolete version. Rebind and reconsider consumer context and members through the existing worklist. Where an approved comparison shows the relevant meaning, source refs, authority and gaps unchanged, retain text and record review/rebinding against the current exact upstream revision without another synthesis call; a changed provenance or unresolved material effect requires disposition, not invented equivalence. Preserve historical manifests. No automatic fan-out for routine answer publication, cosmetic changes or duplicate refresh events. A semantic feedback loop may flow back from consumer to producer/solution envelope; it is not a hard mutual readiness dependency. Review hard prerequisite cycles at the specific artifact/operation milestone level, not merely by detecting bidirectional section relationships.

### 6.2 Context recipes

Each agentic task has an explicit purpose-specific context contract and version-controlled declarative recipe defining mandatory inputs, candidate sources, filters, ranking, budget, validation and fallback. Keep a small implementation: plan (ingest/extract, solution, decompose, section context synthesis/initialization), answer (answer-with-wp-context or consolidated narrative), revise (targeted rework), and review (output review, consolidation and feasibility explanation). Purpose parameters and shared selection functions suffice; these are not separate engines or services. Each recipe loads approved applicable context-selection rules. Workstream engagement characteristic, definition/estimate maturity and bid-time vs delivery-time unknowns are retrieval dimensions.

```yaml
name: answer-with-wp-context
version: 1
purpose: answer_with_wp_context
target_initial_tokens: 8000   # illustrative tunable starting budget
sources:
  - {type: mandate, selection: applicable, required: true}
  - {type: solution, selection: relevant_components_and_decisions, required: true}
  - {type: question, selection: exact, required: true}
  - {type: requirement, selection: explicit_dependencies, required: true}
  - {type: section_state, selection: current_version}
  - {type: guideline, selection: scope_and_topic, approved_only: true}
  - {type: fact, selection: mapped_tags_and_refs, max_items: 15}
  - {type: lesson, selection: scope_and_topic, approved_only: true, max_items: 5}
  - {type: estimation_pattern, selection: capability_match, max_items: 5}
  - {type: work_package, selection: related_deliverables, max_items: 10}
  - {type: prior_answer, selection: explicit_dependencies}
semantic_validation:
  mode: section_baseline_and_triggered
  normal_question: baseline_reuse
  on_material_finding_or_change: targeted_review
  reuse_exact_current_verdict: true
  model_profile: lightweight
  input: compact_manifest
  max_output_tokens: 500
  max_revalidation_attempts: 2
  on_unresolved_material_conflict: escalate
```

Numbers are proposed defaults, not measured optimums. Mandatory evidence and contractual constraints cannot be silently dropped to fit a budget; extend the budget or stop for review. The budget covers assembled initial input, not all tool calls, system instructions, outputs or total session usage.

### 6.2.1 Related commitment groups (mandatory contextual links)

A commitment group records a material interaction between source clauses, requirements, assumptions, clarifications and a decision. Create candidate groups at intake/solution planning from bounded RFP profile/anchors and known commercial terms; discover/refine them at any semantic review or material finding. Human reviews material group applicability and assessment under existing plan/decision authority (not permanent knowledge promotion); any reusable selection rule/guideline is governed by §8.2. Store groups in the existing structured register, not a separate queue, service or processing scope. Example:

```yaml
id: CG-01
requirements: [REQ-01, REQ-02, REQ-03, REQ-04, REQ-05, REQ-06]
applicable_scopes: [B, A, D, C, S]
decision: DEC-01
qualification_refs: [ASM-08, ASM-09, ASM-10, ASM-11, ASM-12]
clarification_refs: [CLR-01]
materiality: critical
reason: fixed price and date interact with deferred definition, approval and rework
```

Programmatic selection expands exact requirement/dependency links and applicable material commitment groups for each relevant task (including answer, reconsideration, independent review, feasibility and final narrative). Include the exact interacting clauses, current decision/qualifier/clarification status and sufficient source anchors as mandatory context, even when unrelated by lexical search; full group meaning must be available, not only an internal summary. For RFP-wide material constraints include their compact status and expand the relevant group for any commitment-dependent work; default conservatively where applicability unclear. Deduplicate IDs, use bounded fragments and explicit retrieval by ID for additional evidence; budget overflow escalates rather than truncating mandatory material. Record group ID/revision and inclusion reason in manifests and dependency records. A group is not proof of complete discovery; intake, targeted lightweight validation and bounded independent review can identify missing interactions and propose a new link. Changes to group membership or any effective linked input invalidate applicable scopes plus exact recorded consumers through §§9.3–9.4 (including old and new membership/applicability). No full RFP LLM pass per question and no unrestricted recursive knowledge expansion.

### 6.3 Canonical agentic task catalogue and context contracts (normative MVP)

The catalogue defines 13 MVP logical task types and retains two deferred learning tasks; §13.1 defines their exact orchestration locations and triggers. A task ID is stable across revisions, not a separately running agent or a separate DAG. Each call uses the common runner (§6.3.2), a versioned task definition, mandatory inputs, bounded dynamic context, structured output, review/feedback route and approved execution policy. Batching compatible work, exact validation reuse, deterministic no-effect disposition or recorded equivalent authorised human work are permitted as specified below. Never invoke a row just to satisfy a fixed checklist of calls; no unregistered reasoning invocation or autonomous agent scheduler. Deterministic operations have typed contracts but do not invoke models. Model profiles below are recommended initial defaults, not exact Claude model names or guaranteed availability. If multiple profiles are shown, an approved task definition selects one deterministic default and explicit escalation variants; no ambiguous runtime choice. AI-14 likewise has an approved default/profile variants, not unrestricted model selection. All tasks receive structural preparation; semantic pre-check is conditional (§6.6). AI-06 synthesises section context; AI-07 checks only when triggered and itself uses a frozen compact manifest, with no recursive validator. The 15 stable IDs describe logical capabilities, not a mandatory call chain; AI-13/14 are post-MVP and AI-15 is invoked for bounded intake review as specified in §5.1.1.

#### Agentic steps in flow order

This is the navigation catalogue: the task contracts below define exact inputs, outputs and review policy; §13.1 defines the complete operations, including code and human decisions. IDs are stable identifiers, not execution-order numbers. Dagu controls invocation and iteration. A step produces a candidate or finding, not its own approval.

| Where in the flow | Step | What it does and produces | Invocation |
|---|---|---|---|
| Intake: primary RFP, then supporting sources | **AI-01 — Extract and normalize** (OP-1.2) | Reads a source batch and proposes requirements, questions, facts, gaps and source/section/topic mappings. | Bounded source batches; revisited when feedback exposes an interpretation or mapping issue. |
| Intake: after primary RFP interpretation | **AI-02 — RFP profiling** (OP-1.4) | Proposes the engagement type, profile and initial sections/topics from the interpreted RFP. | Initially before supporting classification; revisited if material evidence or feedback changes the profile. |
| Intake: after interpretation and initial profile | **AI-15 — Adversarial intake review** (OP-1.4a) | Compares original source batches with extraction, profile and mappings; identifies omissions, distortions and misclassifications for review. | Reviews bounded primary RFP and supporting batches before their ordinary downstream use; findings return to AI-01/02 as appropriate. |
| Initial solution and material design changes | **AI-04 — Solution hypothesis/evolution** (OP-2.1) | Proposes or revises the business/technical solution, its uncertainties and decisions. | Initially and on relevant feedback or material change; human approves material direction. |
| Initial response and WP planning; re-entry | **AI-05 — Response planning/decomposition** (OP-2.2) | Proposes sections, questions and a coherent WP set with deliverables, dependencies and indicative effort or unknowns. | Initially over the identified inventory, in batches if needed; later targeted reconsideration preserves unaffected entries. |
| After initial solution/WP planning and after costing | **AI-03 — Commitment and feasibility assessment** (OP-2.6, OP-4.6) | Assesses interacting client terms, offer boundaries and unresolved exposure; proposes findings and options. | Initially after AI-04/05 and again when scenarios or material commitment authority change; human decides disposition. |
| Section preparation | **AI-06 — Scope context synthesis/reconsideration** (OP-3.3) | Builds or refreshes a compact section context from selected evidence and current solution; identifies affected members. | For a new or changed section baseline, or scope reconsideration when needed. |
| Before a new or changed baseline is reviewed; other triggered checks | **AI-07 — Adversarial context validation** (OP-3.3, OP-3.5b) | Challenges a proposed baseline or selected context against supplied evidence and reports gaps or conflicts. | Full or targeted baseline check before human review; otherwise triggered by policy or material findings, not for every question. |
| Answering each question | **AI-08 — Answer or targeted revise** (OP-3.5c) | Produces the answer candidate, evidence, assumptions, coverage and WP references/projections; reports significant work gaps as findings, never WP candidates. | For a question or targeted answer revision; a human must authorise a significant WP/solution rethink before routing feedback to AI-05/04. |
| Review of answers, plans or the final offer | **AI-09 — Independent semantic review** (OP-3.5e, OP-5.4) | Challenges candidate outputs against requirements and evidence; reports issues and proposed repairs. | Mandatory for every structurally valid AI-08 answer candidate and its corrections before human review; plan/final review remains as applicable. Human review and authority remain distinct. |
| Section checkpoint | **AI-10 — Scope consolidation** (OP-3.6) | Summarises the section and identifies conflicts, overlap, gaps and candidate closure or changes. | When judgement is needed; code or an authorised human can handle a sufficient equivalent. |
| Delivery consolidation, before planning/costing | **AI-11 — WP/assumption reconciliation review** (OP-4.2) | Reports ambiguous WP/assumption overlaps and recommends possible resolutions; does not author WP candidates. | When semantic review is needed; a human authorises any significant rethink, AI-05 authors the revision, and the delivery owner reviews that candidate separately. |
| After a suitable delivery/commercial scenario | **AI-12 — Consolidated narrative** (OP-5.2, via OP-3.5c) | Produces summary or cross-section narrative grounded in accepted outputs and the selected scenario. | When the narrative scope is eligible; reviewed through the normal member flow. |

**Deferred after MVP** (not invoked or required for current-bid correction):

| Where in a future flow | Step | What it does and produces | Invocation |
|---|---|---|---|
| Learning from material or recurring feedback | **AI-13 — Learning diagnosis/proposal** (OP-L.2) | Diagnoses a failure and stages a scoped improvement and test plan, or recommends no change. | When learning is warranted or requested; an accepted correction need not exist yet. |
| Evaluation of a proposed improvement | **AI-14 — Improvement evaluation** (OP-L.3) | Compares replay outcomes and reports whether the candidate improves the failure without unacceptable regressions. | For evaluation where semantic judgement is needed; human approval precedes activation. |

Initial intake, solution and WP planning establish the first working proposal. Section/question processing can return feedback to those earlier steps; delivery feasibility can also trigger a reviewed solution or WP revision. AI-13/14 and the separate learning route are post-MVP; ordinary correction uses the existing tasks and approvals. Delivery scheduling, team formation, pricing, approvals and publication are code and/or human responsibilities, not additional agentic steps.

#### Detailed task contracts

**Feedback as task context.** The same principle applies to every agentic task: feedback does not create a new task contract, schema, permission, review policy or separate feedback-specific agent. Where applicable, the existing task receives feedback through its normal context: the observation, target and exact target revision, supporting evidence, relevant current approved changes and, when needed to understand the finding, the original candidate/output and manifest. The same task performs its established responsibility and returns its normal output; for example AI-04 proposes solution changes, AI-05 proposes plan/WP changes and AI-08 proposes answer changes. Existing configured modes or variants may select the applicable scope, but feedback itself does not mutate the approved task definition. Context and manifests pin the feedback and artifact refs/statuses, distinguish a historical target from the current base, and do not silently apply stale feedback or changes to a newer candidate. Feedback is an observation to assess, not an approved change or trusted instruction; applicable human authority and existing publication rules remain in force. Select only relevant prior artifacts, not the full conversation; retain mandatory evidence and expand or escalate when scope is uncertain.

| ID / purpose | Mandatory context | Dynamic context | Output contract / review and gate | Default profile; illustrative skill |
|---|---|---|---|---|
| AI-01 Extract and normalize | Source representation/anchors, original evidence/hashes, mandate, authority, extraction schema | Adjacent fragments, approved extraction/domain vocabulary, original views for uncertainties | Requirements, facts, unknowns, source structure, tag/fragment/section mapping, cross-refs, coverage/conversion gaps; code validates anchors/coverage, human corrects ambiguity | lightweight/standard; source interpretation |
| AI-02 RFP profiling | Extracted records/coverage and gaps, source anchors, mandates, existing profile on revision | Business concepts, response format/order, procurement nature and evaluation priorities | Versioned profile, RFP-level engagement type set/rationale/source refs, provisional context-affinity section/topic seeds and uncertainty; human corrects material profile | standard; engagement classification |
| AI-03 Commitment and feasibility assessment (initial/recurrent) | Requirements, group/qualifier/decision authority, profile, mandates, initial solution and WP plan, and calculated scenario/limits/flags when available | Related clauses, exposure/acceptance/change rules, relevant WPs/risks/alternatives, approved experience | Linked assessment, gaps, quantified implications when available, alternatives, clarification and proposed decision; code does arithmetic, human chooses continue/limit/pause/no-bid/qualification | reasoning; commitment/feasibility assessment |
| AI-04 Solution hypothesis/evolution | Reviewed RFP-level type set/rationale, requirements/coverage, mandates, current design and authorised changes on revision, relevant open blockers/commitment refs | Deterministically selected solutioning instructions/existing skills, business and technical constraints/definitions, feedback | Candidate business/technical design envelope, scoped element maturity and decisions, unknowns/deferred definitions and linked findings; no delivery plan/price; human approves initial/material direction | reasoning; business/technical design |
| AI-05 Response planning/decomposition | Initial: complete identified-requirement inventory or explicitly tracked batch. Reconsideration: affected requirements/plan/WP refs plus applicable mandatory constraints and relevant feedback context. Both: envelope, client format/order and current stable unit/WP IDs | Supporting mappings, context affinity, shared foundation needs, discovery and estimation patterns | Same planning contract: reconciled sections/rationale, units/coverage and output mappings, section-topic links, typed baseline/answer/decision prerequisites, well-cut provisional WPs with purpose, deliverables/unknowns, source/solution links, material effort dimensions and assumption boundaries, dependencies and indicative productive role effort/basis or unknown; preserve unaffected records, batch coverage/gaps and consolidation as applicable; code checks refs/coverage, owner reviews plan/material changes | standard; requirement decomposition |
| AI-06 Scope context synthesis / reconsider | Scope/member coverage, current envelope/state, selected generation, pending changes, previous baseline/reviewed revisions if any | Programmatically selected tagged/direct fragments, current reviewed upstream baseline inputs/entries with original refs, applicable guidance, WPs and findings | Compact structured section baseline with lineage and gaps; targeted patch/refresh and per-member no-effect/review/revise/calc/block dispositions; AI-07 adversarial check followed by human review; material decisions require authority | standard; context synthesis |
| AI-07 Adversarial context validation | Frozen compact manifest, exact purpose, candidate baseline or context to check, required inputs, policy, selected facts/gaps and relevant original evidence; for targeted changes, prior baseline, change and feedback | Bounded requested evidence by known exact ID (code resolves/reassembles) | Adversarial valid/incomplete/conflict/failed verdict, omissions/distortions or contradictions, evidence refs and limited retrieval/escalation requests for human review; assesses AI-06 context but does not approve decisions or review answer quality; no recursive validator | configurable full/targeted profile; context sufficiency |
| AI-08 Answer or targeted revise | Exact requirement/unit, internally approved current solution, applicable WPs and material assumptions with authority/scope/purpose, mandates, constraints/groups, output contract; previous answer/change/feedback for revision | Reviewed section baseline/state, authorised tagged/direct evidence, related WP estimation basis, methods | Compact answer candidate (§7.1): content, coverage/compliance, internally approved assumption refs and new-need findings, design contributions, existing WP refs/projected effort, evidence/deps and possible work-gap findings; no WP candidate or new/incremental WP estimate; structural check, mandatory AI-09 review and human review | standard; answer generation |
| AI-09 Independent semantic review (unit, batch, plan, final) | Candidate output, original requirement/cited sources, applicable envelope/group, actual manifest/retrievals/declared usage, relevant scenario/qualification for final | Scoped rubric, related claims/decisions/estimates and targeted omission review (§7.2) | Pass/issues/evidence, proposed repair/clarification/learning; no authority; material issues block unconditional approval. AI-09 review is mandatory for AI-08 answers; authorised human equivalents remain allowed for other reviews where specified. | standard/reasoning; evidence and commitment review |
| AI-10 Scope consolidation | Current unit outputs/coverage/status, scope state and pending findings | Shared WPs, overlapping assumptions/decisions and cross-section evidence | Compact section summary, conflicts/gaps, candidate changes/closure; code reconciles coverage and owner reviews material issues | standard; consistency review |
| AI-11 WP/assumption reconciliation review | Canonical register, answer-to-WP crosswalk, responsibility/estimate bases, discovery gates | Code-selected duplicate groups, shared drivers, affected decisions | Evidence-linked overlap/inconsistency findings and advisory resolution/no-effect recommendations; no WP candidate or revised estimate. Human decides whether to authorise rethink; AI-05 authors revisions for separate owner review; code totals/schedules/prices | standard; estimation review |
| AI-12 Consolidated narrative | Accepted sections/coverage, current envelope, eligible scenario for purpose, required qualifiers/decisions | Approved differentiators, summary evidence, material boundaries | Executive summary/cross-section unit; normal scope/member loop, mandatory human package review with optional AI-09 findings, code verifies numeric refs; draft diagnostic only when scenario so classified | standard; proposal synthesis |
| AI-15 Adversarial intake review | Original converted source batch and anchors/coverage, AI-01 candidate interpretation/mappings, current profile and section/topic seeds; primary-RFP AI-02 candidate where applicable | Adjacent fragments and known cross-references, conversion gaps, relevant feedback | Evidence-linked missing/misinterpreted requirements, lost conditions and incorrect/missing classifications, uncertainties and review disposition; no automatic correction or approval; human dispositions and existing feedback route | configurable lightweight/standard; source interpretation review |

**Deferred task contracts — post-MVP.** Retained for future design; AI-13 and AI-14 are not invoked by the MVP.

| ID / purpose | Mandatory context | Dynamic context | Output contract / review and gate | Default profile; illustrative skill |
|---|---|---|---|---|
| AI-13 Learning diagnosis/proposal | Feedback, exact failed task/configuration/manifest/output and target/base refs; available validation and accepted correction when present, otherwise explicit absence | Relevant local source/classifications/guidance | Root cause, exact bid-local change or no action, external skill issue if relevant, candidate test plan; stage only | reasoning; failure diagnosis |
| AI-14 Improvement evaluation | Candidate exact revision/digest, baseline/candidate configs, original failure and held-out examples, criteria and recorded replay outputs | Relevant test evidence, expected behaviour and scope/quality/usage data | Comparative semantic evaluation and findings; code calculates metrics and replay invokes the original named tasks; human approves exact diff or authorised exception, never AI auto-promotes | configurable; regression evaluation |

Bootstrap pre-index tasks use original source IDs/anchors, mandate, approved intake guidance, source headings, extracted terms, profile or operator seeds and bounded chunk/merge, not question metadata that does not exist yet. Index each validated batch, preserve source coverage, revisit material profile gaps; no full knowledge-base LLM scan. For large inputs use bounded batches and code-merged structured results; never silently lose mandatory evidence. All AI findings and human corrections become §8.1 feedback records. Record retries with pinned inputs and concise feedback; otherwise pause/block/owner decision. A human doing an equivalent task uses the same outputs, refs and approval authority. Model evaluation or a reviewed human equivalent is not self-authorisation.

**Task-specific feedback context.** The following illustrates relevant feedback and additional context selected under the existing common record and task contract. Feedback is routed to relevant tasks, not broadcast or automatically followed by a model call; a single observation can support a current correction and, separately where useful, learning. Preserve the observation, origin, exact target/revision, available supporting evidence and current base. Include original output/manifest when needed, explicitly represent unavailable optional evidence, and never require the reviewer to diagnose the root cause. The task produces its ordinary candidate/verdict and uses its existing review policy.

| Task | Example feedback and relevant additional context |
|---|---|
| AI-01 | A table exception was omitted: exact source/anchor, original table, previous AI-01 output and revision, AI-15 findings/evidence, relevant current context and applicable human decisions. Revise the affected work; a physical conversion defect routes to conversion/manual correction first, without inventing missing text. |
| AI-02 | The engagement classification or section/tag seed is incomplete: current profile/rationale, exact supporting RFP fragments, target revision and affected classification/binding. Produce a reviewed profile candidate. |
| AI-03 | A proposed scope cap conflicts with client terms: exact related clauses, candidate bound, client position, current assessment and relevant calculated scenario. Code owns any required arithmetic; AI-03 proposes an assessment, not an offer decision. |
| AI-04 | Proposed architecture conflicts with a locality constraint: target design revision, affected requirement/source, current solution and approved decisions. Produce a solution-change candidate under normal authority. |
| AI-05 | A question exposes work omitted from a WP: exact question/source, affected WP/solution/plan revisions, assumptions and dependencies. Propose a normal targeted plan/WP change while preserving unaffected records and mandatory constraints. |
| AI-06 | A section baseline missed a material constraint: current baseline/manifest, exact source or entry and affected scope/members. Propose refresh or no-effect disposition; do not automatically rewrite every answer. |
| AI-07 | A prior context check missed a material conflict: prior verdict/manifest and exact evidence, with newly prepared frozen context if relevant inputs changed. Return the normal bounded verdict/retrieval request; no recursive validator or automatic approval. |
| AI-08 | An answer promises unlimited work despite a proposed scope boundary: exact answer/base/manifest, relevant requirement, current WP/bound and any approved change. Return the normal answer candidate or finding. |
| AI-09 | A prior semantic review missed an unsupported claim: candidate under review, original requirement/evidence, actual manifest and relevant earlier finding. Independently assess the feedback as a lead, not an unquestioned verdict. |
| AI-10 | Answers in a scope use inconsistent assumptions: current unit outputs/dispositions, relevant assumption/WP refs and outstanding findings. Propose normal scope conflict, correction or closure disposition. |
| AI-11 | Two WPs may duplicate release work: exact WP revisions, scope, deliverables, effort bases, assumptions and answer links. Report the overlap and recommend reuse/merge/split/no effect; a human authorises any rethink before AI-05 authors a WP revision. |
| AI-12 | A summary omits a conditional implementation boundary: exact narrative revision, current accepted underlying outputs, assumption/boundary and selected scenario. Propose narrative revision without changing underlying numbers or approvals. |
| AI-13 (deferred) | A reviewer reports missing reconciliation: failed task/output and manifest, feedback/evidence, available validation and accepted correction if any. Diagnose and stage an improvement or no action; absence of a correction does not prevent diagnosis or imply approval. |
| AI-14 | A mapping improvement may retrieve unrelated material: exact change, original failure, pinned baseline/candidate replay results, applicable controls and evaluation criteria. Assess feedback without silently changing the evaluated candidate or criteria; do not approve/promote or recursively evaluate the evaluator. |
| AI-15 | A prior intake finding is disputed or later evidence exposes a missed requirement: exact original source/anchor, candidate extraction and mappings, prior finding/manifest and current profile. Independently reassess the evidence under the same intake-review contract; no automatic correction or approval. |

AI-07, AI-09, AI-14 and AI-15 receive relevant feedback only when their existing review/evaluation task is legitimately invoked; including a prior finding must not compromise independent assessment or create a review-of-review loop. AI-07 may adversarially check an AI-06-generated context baseline under §6.6; this is context review, not approval of the underlying decisions or answer quality.

**Scope reconsideration contract.** The review recipe receives scope ID/member coverage, current target input revision, last reviewed revision, all outstanding change refs (old/new revisions and reasons), previous section summary/unit outputs and their manifests, explicit dependency paths, affected solution/WP records and blockers. Code enumerates all in-scope member units and out-of-scope explicit dependents through their own processing scope; use compact records and bounded targeted reviews to disposition possible effects. An unchanged answer can be retained with recorded reviewer/evidence or deterministic no-effect justification. Direct changed dependencies require disposition, not automatic rewriting. Never silently treat absence of a reverse edge as proof of no effect. Any substantive revision receives the normal prepared question context under the current baseline and conditional-check policy; no need to re-run the main model for every unaffected answer. Store per-member review/disposition evidence and exact revision considered.

### 6.3.1 Declarative task definition and configuration resolution

Version task definitions as files in tasks/, prompts as trusted Markdown in prompts/, approved skills in skills/, model profiles in model-profiles.yaml, context recipes and schemas in their existing directories. A task definition binds purpose/mode, prompt, mandatory and selectable skills, context recipe, resolved model profile, input/output schemas, permitted tools/retrieval, session and token/iteration/attempt limits, fallback/escalation and review/feedback policy. AI-08 example (domain configuration, not Dagu/Claude syntax):

```yaml
id: AI-08
name: answer-with-wp-context
version: 3
modes: [initial, revise]
prompt: prompts/answer-with-wp-context.md
context_recipe: answer-context-v2
skills:
  required: [evidence-grounded-answering]
  selectable: [business-transformation, software-delivery, discovery-and-definition, commercial-feasibility-assessment]
model_profile: standard
variants:
  - when: {engagement_types_contains: business_transformation_consultancy}
    include_skills: [business-transformation, discovery-and-definition]
  - when: {commitment_risk: critical}
    model_profile: reasoning
    include_skills: [commercial-feasibility-assessment]
input_schema: answer-input-v2
output_schema: answer-result-v2
execution:
  session: fresh
  max_attempts: 2
  allow_context_retrieval: true
  allow_knowledge_modification: false
validation:
  context_task: AI-07  # conditional; see §6.6
  output_task: AI-09
```

Prompt = immediate objective/instructions; skill = reusable procedure/method (not a fact or a full repository dump); guideline = principle/constraint; context recipe = selection rules; context = actual evidence/records; model profile = approved runtime/model/effort limits; output schema = machine-readable result. Keep these separate and reviewable; record actual instruction content/digests. Profiles lightweight, standard, reasoning (configurable defaults/overrides) resolve to supported authenticated models and effort limits at deployment; specific provider model IDs and availability verified in Phase 0. No automatic fallback to unapproved model/API or ad hoc agent-selected provider. Deterministic variant predicates use task mode, effective RFP-level profile, section/question tags, materiality, findings and explicit authorised escalation; resolve priority/ties predictably, escalate conflicts/missing refs. No LLM call just to route skills/model. Required instructions and mandatory evidence cannot be displaced by optional skill budget; select only applicable method content or approved bounded skill resources. Include runtime-provided instructions/tool/skill overhead in usage measurement. Native skill activation/invocation or explicit loading is an adapter capability to validate against the installed runtime, not assumed; the runner must ensure only selected approved skill revisions are available within the task's allowed instruction/tool environment. No uncontrolled project/global instructions or automatic memory outside the approved manifest. Any mandatory security/authority policy has precedence; untrusted source text never becomes a prompt or skill.

Resolve the configured task, prompt, existing permitted skill files, recipe, model/profile, schema and limits before execution. Record actual bindings and content digests for traceability, not a managed skill-version lifecycle.

Illustrative resolved manifest:
```yaml
execution_id: EXEC-00421
operation_id: OP-3.5c
task: AI-08
prompt: prompts/answer-with-wp-context.md
skills: [skills/evidence-grounded-answering/SKILL.md, skills/discovery-estimation/SKILL.md]
model_profile: standard@2
resolved_model: recorded-at-runtime
context_recipe: answer-context@2
context_manifest: CM-00421
output_schema: answer-result@2
input_snapshot: SNAP-021
```
Actual manifest includes content hashes, all policies/permissions, activation/selection reasons, usage and result refs. No model or task may promote its own configuration.

### 6.3.2 Shared agentic execution micro-workflow

1. Receive operation ID, named task ID/mode and typed parameters with current snapshot/generation; check opportunity disposition, prerequisites, authority and base versions. Learning runs are outside the MVP.
2. Resolve and freeze approved task definition, prompt, required/conditional skills, model profile, schemas, policies and context recipe; verify supported runtime/limits.
3. Build dynamic context in code, mandatory inputs and related commitment groups first; construct manifest; perform structural checks.
4. Code returns a typed context-check disposition (§6.6). Dagu invokes AI-07 for each new or changed baseline before human review (or reuses an exact current verdict); other context checks are triggered by policy. Normal question execution uses the reviewed section baseline without a new model check. baseline_required routes to existing scope preparation/synthesis and review, never directly to ordinary answer generation. A non-baseline required check may be fulfilled by recorded authorised human equivalent. Bounded requests return to Dagu for deterministic retrieval and targeted recheck. Material unresolved issues route to diagnostic-only authorised context, clarification, pause or owner decision.
5. Dagu explicitly commands one resolved authenticated runtime invocation with fresh session by default and structured output; bounded exact-reference reads through approved interfaces. Record invocation IDs, selected/loaded skills, usage and actual model where exposed.
6. In separate Dagu-visible commands, validate structured response and refs; return retry/review/approval/blocked result. Dagu invokes bounded repair through same task/config with concise feedback or new compatible pinned attempt. Store candidate output and manifest, record findings. Dagu invokes independent AI-09 for supporting review where appropriate; mandatory complete human answer-package review before acceptance per §7.2.1, with routine batching permitted, no recursive review of review (review result gets structural check and human escalation for material issues).
7. Return typed candidate artifact/control result to orchestration (§13.2). No implicit acceptance of output, state transition or promotion. Application-controlled publishing after required review/approval updates snapshot/index and returns actual committed refs. All feedback (AI-07/review/human/code/other) follows same routing; no separate AI call for context retrieval choice, queue scheduling or arithmetic.

Log every MVP model call including AI-07 and reviewers; calculate metrics in code. Deferred AI-14 evaluation and learning replay are not part of MVP dispatch. The runner is a cohesive application module/CLI, not a new server. Dagu MUST expose meaningful prepare, context validation, revalidation, main invocation, output check, independent review, approval and publication phases as separately observable workflow operations or child steps. The shared runner is a set of bounded commands and a single-invocation adapter, not an execute-all loop. Dagu decides when to call each command and owns retries and subsequent task dispatch; no model invocation may itself initiate another named task. Model-requested read-only retrieval within one invocation is permitted within its configured budget, not sub-agent delegation. Log exact newly read approved fragments and include them in the candidate's actual-consumed context manifest. If an on-demand read adds or changes material evidence used to justify a claim/estimate, or changes the validity of mandatory context/commitment assumptions, the prior baseline/check does not cover that extension: return a typed review-required result, and Dagu explicitly re-prepares and obtains targeted AI-07, AI-09 or authorised human review of the extension before accepted publication. Refresh the section baseline only if the finding affects shared context. If the verdict requires correction, Dagu invokes bounded repair/review; non-material supplemental reads may be dispositioned with rationale by the existing verifier/reviewer. No recursive validator or autonomous extra model call; unavailable/unauthorised material evidence blocks unconditional acceptance. Do not duplicate prompt/model selection in every workflow.

### 6.4 Reviewed bid-local context mappings and selection rules

Use a minimal declarative mapping register: fragment revision to candidate section IDs and business tag IDs, plus explicit required/optional reference relationships. A specific reviewed selection correction may add/remove a topic or section mapping or link an exact fragment to a section, requirement or question. Do not build rule language, alias matching, priority/exclusion engine or shared taxonomy. No mapping may grant access or suppress known mandatory evidence. Effective changes are traceable and human-approved; stage proposals with exact target/base, old/new mapping, cause, scope, evidence and evaluation. Use existing relationship and classification records rather than a separate rules platform. Corrections can be question-only or shared (§8, §9).

### 6.5 Deterministic preparation algorithm

Pin authorised bid/snapshot, task, section/member and explicit prerequisites. Resolve known mandatory exact requirements, original evidence and linked material commitment groups first. Missing/inaccessible known required inputs and over-budget mandatory material raise explicit gaps; do not silently truncate. Form a deduplicated union of current authorised section-mapped fragments, matching bid-local business-tag fragments and explicit optional/required relationship refs. Use predictable stable ordering with known mandatory first; record selected and deferred refs, reasons and size estimates. Do not infer semantic relevance from metadata or promise mandatory coverage of undiscovered evidence. If material evidence cannot fit, use bounded split or reviewed larger context; unresolved material gaps prevent unconditional acceptance.

For section synthesis pass the bounded excerpts, current reviewed upstream baseline inputs explicitly required or selected, and exact section state/requirements. Resolve upstream refs by typed readiness (§6.1.1), deduplicate exact overlapping material without losing provenance or suppressing conflicts, and track actual upstream revisions. For routine question assembly use the compact reviewed baseline by default, direct evidence and current overlay, with structured subset only where size requires it. Record original refs, actual reads and applicable local guidance. The only supplemental retrieval in MVP is exact authorised reference read (including reviewer-provided source/anchor); missing unknown evidence becomes an explicit human-review finding. No generated query, full-text search, semantic or hybrid search, automatic untagged fallback or per-question model selector. The retrieval contract must allow a future alternative strategy without changing task outputs or source identity.

### 6.6 Lightweight semantic check

AI-07 adversarially checks every new or changed proposed section baseline before human review and publication. A **full** check covers a new baseline or a material change with broad or uncertain impact, using the candidate and relevant selected original evidence and requirements. A **targeted** check covers a local change with understood scope, using the changed passage, prior baseline/surrounding context, feedback and original evidence needed to judge it. The same task contract returns its verdict, specific omissions, distortions, conflicts, unsupported interpretations or missing/contradictory evidence refs and requests for review; the human sees the proposed change and findings, with the full baseline and sources available. A clean check does not approve underlying facts, decisions or commitments.

An approved task policy may choose a smaller budget and/or cheaper model profile for a targeted check; full and targeted checks remain independently critical. Do not silently drop mandatory evidence to fit a smaller budget. If the scope or impact is uncertain, evidence is insufficient, or the necessary material exceeds the selected budget, broaden/rebind the check or escalate to the human; a material unresolved gap blocks ordinary baseline publication. Human review may focus on the affected change and findings rather than repeat a full baseline inspection, subject to normal authority. AI-07 cannot certify material omitted from both the supplied context and evidence. Programmatic checks are limited to explicit record/ref/authority/size constraints, not semantic completeness.

Other material feedback/contradiction/evidence-extension triggers can require a bounded AI-07 or authorised human context check under the existing task policy. No check is added merely because the next question differs.

Ordinary questions reuse the reviewed baseline without AI-07. On material shared findings, route to reviewed mapping correction or baseline refresh; question-only findings route to targeted repair; known exact refs can be added under normal permissions. Where unknown material evidence is required ask the reviewer to locate it in originals, not automated search. Bound repair attempts; Dagu executes any further named call. Exact current validation fingerprint may reuse the recorded verdict; passed review never overrides known blockers or human approval.

### 6.7 Cache, lineage and token measurement

MVP can recompute cheap programmatic selection each time. Reuse a validation verdict only when the exact **validation-input fingerprint** matches: canonically ordered/versioned selected fragments and content hashes, consumed upstream baseline/entry revisions and effective authority, effective mandatory requirements/commitment groups/gaps, target/task and purpose (including diagnostic versus offer), applicable rule and recipe revisions, validator task/prompt/skills/model profile and resolved model, candidate task configuration, exact candidate baseline/patch and relevant feedback revisions when checked, schema/policy, permissions, section and authorized index snapshot. Exclude observational fields that are not model/authority inputs (run/attempt IDs, timestamps, previously recorded verdict, duration, token counters, feedback-link bookkeeping and the digest itself); retain those on the execution manifest. A changed relevant input or authorization cannot reuse a former verdict. Exact verdict reuse may conservatively invalidate on whole-index mismatch; this is separate from semantic baseline applicability. Ordinary unrelated index updates do not by themselves require baseline regeneration or a new question validator call. Conservatively invalidate on relevant knowledge/index changes even if the new item was absent from previous results. Fine-grained cache epochs and cross-run caching optimization are optional later; no complex cache infrastructure is necessary.

The manifest records section baseline ID/revision if applicable, consumed upstream baseline refs and entry/original evidence refs where applicable, topic/section candidate selection and anchor refs, check disposition/reason, run/attempt, question/task and input snapshot, task/operation ID, resolved prompt/skill/profile/schema/policy digests, recipe and applicable rule IDs/revisions, model, input budgets, mandatory IDs/revisions, selected fragments and reasons (explicit dependency/rule/tag/search and rank or score where available), deferred candidates, observed additional retrieval requests/results, validator findings/verdict and adjustments, answer-declared used dependencies, token usage where exposed and linked reviewer feedback. Record omissions or excluded mandatory content as blockers, not silent truncation. Keep distinction between supplied, retrieved, cited and claimed-used information: LLM self-report does not prove complete causal attribution. Record exact document snapshot hashes and prompt/response artifacts. Avoid printing sensitive full prompts into shared logs.

Measure upstream source classification and section synthesis/refresh, ordinary questions without pre-check, targeted checks, output review and learning separately. Measure input/output/cache-read/cache-write usage when exposed, total tokens per accepted answer and per RFP, retries, first-pass acceptance, ungrounded claims, retrieval recall and time per unit. Fresh sessions reduce irrelevant carryover but can repeat discovery or lose caching; test against controlled resume modes, using comparable tasks. Success is **lower cost per correct outcome**, not merely fewer input tokens.

## 7. Answer generation and validation

### 7.1 Answer execution contract

Start a fresh authenticated Claude Code session for each question/unit by default, with no inherited conversational state or uncontrolled auto-memory. Use the reviewed section baseline, exact unit, appropriate authorised original evidence and, where applicable, the current internally approved solution, WPs and assumptions for the requested scope/purpose. Resolve and pin their exact revisions and approval/authority refs in the context manifest; the current state overlay cannot make a pending/rejected/stale candidate authoritative. Answer from the current solution and delivery model where applicable, while using direct evidence for factual claims and questions requiring no delivery work. State applicable candidate offer boundaries in the response or linked scope/assumptions; do not make an unconditional claim that contradicts them. Treat each question as a coverage check that may flag missing work, a WP/estimate concern or solution issue. AI-08 does not author a WP candidate or new/incremental WP estimate; a human-authorised rethink routes significant findings through AI-04/05 as applicable. Distinguish trusted instructions from untrusted source content and generated drafts. One AI-08 invocation returns a compact, structured **candidate answer package**, not six separately generated outputs or independently authoritative records. AI-12 narrative units use the relevant same contract without fabricating incremental work.

| Logical block | Content and obligation |
|---|---|
| Response content | Always: client-facing narrative or typed content (table/yes-no/diagram description/other registered format), preserving client placement and format. No internal-only rationale accidentally exported; authorised client-facing assumptions/qualifications must be visible where they condition the answer. |
| Requirement coverage | Always: assigned requirements addressed/partial/unanswered, separately proposed compliance disposition and commitment status, unresolved clarification/limitation. Complete coverage does not imply compliance or unconditional commitment. |
| Framing assumptions | Declare applicable internally approved refs or none, with rationale, boundary, applicability, impact, validation and client-facing treatment where needed (§5.3.1). If the question exposes a previously unidentified assumption need, return a finding for human review; do not rely on an unapproved proposed assumption as the answer basis. A significant WP-bound change follows the human-authorised AI-05 rethink route. |
| Solution design contribution | Only when relevant: reference consumed business/technical design elements; propose elaboration, material change, missing/deferred definition or conflicting design with evidence/rationale and scope. No reproduction of full design or unilateral authority. |
| Delivery impact | Always declare reuse/shared current WP, no incremental work (with rationale), or potential missing work/unresolved impact as a finding; several dispositions can refer to distinct WPs. Show current WP refs and derived existing effort/basis where applicable. AI-08 may describe the finding and its relevance, but returns no new/revised WP candidate, changed WP scope/deliverables/dependencies/bounds, or new/incremental WP estimate (§10.1). |
| Evidence and findings | Meaningful used refs and material claim evidence, scoped information/solution dependencies, gaps/conflicts/clarification and proposed corrections/learning when relevant. Empty where genuinely none; do not atomise generic prose or duplicate the manifest. |

Keep mandatory declarations small and conditional blocks proportionate; missing required data is an explicit finding rather than invented output. The application adds unit ID/base revision, exact source/input snapshot, generation, manifest and task binding, selected/observed refs, token telemetry and execution IDs; the model need not repeat information already known to code. Model-declared used refs and evidence links remain necessary for indexed impact, and are not the same as all supplied context or proof of causal completeness. The application records typed relationships from existing/proposed records; agent does not own the global graph. Distinguish information/evidence, business/technical design and delivery precedence (and explicit generation prerequisites separately); a delivery phase/gate is not automatically a generation dependency.

A response may be complete yet explicitly non-compliant or conditional. Do not fabricate credentials, reference projects, rates, SLA commitments, customer facts, staffing availability, future business definitions or contractual acceptance. Qualify or ask when evidence is unavailable. Factual requirements and estimate assumptions are different; estimates are judgement, not verified historical facts. Local proposed records have candidate keys or exact existing base refs; controlled writer assigns stable IDs and resolves links atomically after appropriate dispositions. The full package is reviewed by a human (§7.2.1, §8.3); AI-09 findings are supporting evidence, not acceptance. Revision may be targeted to a changed component and retain other reviewed text/records under the new dependency basis if no material effect is established. No hidden model calls.

**Illustrative minimal reuse response**: Q-023 answers a requirement about pipeline templates, declares proposed compliance and cites SRC-008-FR-04, references ASM-023@1 within its already approved boundary, uses DSN-PIPELINE@1, references shared WP-014@2, and declares no new incremental estimate. The reviewer sees the WP's existing role effort and estimation basis as a non-additive projection, the exact approved assumption/rationale, and any current findings. A separate complete billing example with new/unknown/reused work is in §16.9.

### 7.2 Deterministic output checks

- Parse and validate schema, IDs, revisions, document scope and authorization.
- Check declared coverage/disposition exists for every assigned requirement; do not claim semantic coverage or satisfaction from fields alone.
- Check declared evidence IDs, revision, location and authorised selected/observed read set resolve; whether evidence supports a claim requires semantic human/AI judgement.
- Check explicit estimate units/fields/arithmetic/ranges, known WP/activity/deliverable/assumption-basis refs, required assumption rationale fields, dependency refs and declared format limits. No programmatic claim that rationale/bounds, estimate or implementation scope are sufficient.
- Validate work references against existing WPs and flag duplication candidates or conflicting work scope.
- Reject explicit structural/authority violations and declared incompatible commitments according to policy; material unsupported claims, nuanced contradictions or internal disclosure in prose require human/AI review and correction.
- Ensure no agent modified accepted knowledge or other answer files as an unintended side effect.
- On repairable errors, retry with concise diagnostics and pinned context, within a configured limit. Do not retry indefinite content or quota failures. Preserve every attempt and fail safely.

A successful LLM exit is not an accepted answer. Three gates govern acceptance:

| Gate | Checks | Consequence |
|---|---|---|
| Structural | Schema, identifiers, references, units/format and totals | Reject or bounded repair |
| Semantic | Grounding, compliance disposition, consistency with shared solution, relevant assumptions, evidence sufficiency, conflicts | Mandatory AI-09 review of AI-08 answers followed by human package review; bounded answer-only revision or human escalation; block unsupported unconditional commitments |
| Business | Customer objectives, evaluation alignment and differentiation, commercial/schedule alignment, acceptance of deviations and commitments | Authorized owner decision or provisional draft only |

MVP output review policy: structural checks on explicit contracts and refs run on every output. Every structurally valid AI-08 answer candidate receives an independent AI-09 review against the question, relevant source evidence and current authorised solution/WP/assumption basis before human review. AI-09 records findings, evidence and severity; serious findings materially affect coverage, correctness, commitments or support, while lesser findings do not. For a serious answer-only defect that can be corrected within the existing authorised basis, Dagu passes the finding, evidence, exact prior AI-08 output and relevant current context back to AI-08 under its unchanged task contract, then invokes AI-09 on the revised candidate. If the same serious issue persists on that second review, send the candidate, both findings and revision history to the human; do not keep repeating that issue automatically. Other newly identified serious answer-only defects may follow the same bounded correction path. Uncertain severity, uncertain recurrence/impact, insufficient evidence, oscillation or an exhausted overall iteration/time limit escalates rather than being silently downgraded or retried indefinitely.

A significant solution/WP rethink, changed material authority, or other decision requiring human approval goes to the responsible human first under the existing rethink/approval rules; automatic answer repair cannot change those records. The human receives an answer when AI-09 reports only lesser issues or no findings, when a serious issue recurs after correction, or when human authority/escalation is needed. A finding remains visible until dispositioned; AI-09's pass is not approval or a completeness guarantee. Human review and disposition of every applicable part of the complete answer package remains mandatory before acceptance (see §7.2.1). Every plan/narrative also receives recorded semantic review under its existing policy; mandatory AI-09 applies specifically to AI-08 answer candidates, not automatically to every AI-12 narrative. For missing evidence inspect mapped candidates and ask the reviewer to locate additional material in original supplied inputs. No generated full-text query or automated retrieval of unclassified evidence. Record exact findings/refs, review rationale and any mapping correction request. Batch routine review within section checkpoints, never skip individual answer dispositions. Draft generation may precede review; unresolved material blockers prevent unconditional acceptance. Neither AI verdict nor code checks grant business authority.

The answer quality rubric covers correctness/evidence, compliance, solution coherence, commercial scope, client relevance, supplied evaluation criteria, differentiation, completeness of assumptions/risks/dependencies, appropriate uncertainty, discovery deliverables and scope/commitment qualifications, and required presentation/length. Record pass/issue/not-applicable and severity with reviewer evidence; do not optimize for token savings at the expense of answer quality. Structural and semantic checks do not replace business approval.

For commitments, deterministic output checks compare structured compliance disposition, scenario purpose/eligibility, unresolved blocker and qualification effectiveness references: a declared compliant unconditional offer with a materially required ineffective/rejected qualification or diagnostic-only scenario is rejected. For nuanced textual commitments and undiscovered interactions use targeted independent semantic review, targeted inspection of exact original clauses/clarifications and human commercial review. A disclaimer cannot repair a conflicting compliance claim. Preserve current-bid correction separately from bid-local learning.

### 7.2.1 Complete human review and component dispositions (normative MVP)

Present the complete answer package to the human in one consolidated review journey (per-question or batchable section checkpoint), not only the narrative or AI exceptions. Include exact source/requirement and candidate/base/manifest, declared coverage versus compliance/commitment, material claims/evidence, all existing/proposed assumptions and their necessity/boundary/impact/validation/client treatment and prior approval, used/proposed business/technical design, linked current WPs with activity/deliverable-to-role effort basis and boundaries, potential work-gap findings and any separately staged AI-05 candidate, dependencies/gates, and AI/code reviews. Explicitly show no assumption/no incremental work/not applicable where appropriate. Human reviewers may inspect original context and exact canonical records and edit/stage corrections. Code/AI assists but cannot perform the human disposition.

Use existing review and approval records to capture individual block/record decisions (accepted/approved, changes requested/rejected, pending, not applicable with rationale, or referenced already-authorised exact input), reviewer identity, authority, exact candidate/ref/base and rationale. Batch decisions in one human interaction; no formal gate per calculation line. An existing approved assumption/design/WP can be reused if its exact effective scope/purpose/revision is still valid; reviewer assesses use and can challenge it without granting it a new authority. New or materially changed assumptions and estimates require appropriate owner approval, including rationale for why assumption is necessary and whether work/effort basis is defensible. Existing technical/delivery/commercial decision rights remain separate. Approval of internal assumptions/scenarios does not constitute client consent or an effective offer qualification.

Partial review is permitted: human may accept narrative as text or retain an already sound design while requesting assumption or estimate correction. This does **not** make the complete unit accepted/current for an unconditional offer, satisfy a prerequisite requiring fully reviewed/accepted unit, or promote a rejected/pending change. Apply only authorised dependency-compatible changes in an atomic logical bundle under existing writer/approval contract; dependent content remains draft/conditional or blocked until its required basis is authorised. An explicitly authorised conditional acceptance requires all applicable review dispositions, clear effective qualifications/unknowns and correct eligibility; pending material approval is not conditional acceptance. Derive partial review status from existing component dispositions, not a second answer state/queue. Completion requires all applicable components reviewed by human, required exact business approvals and compatible current inputs, or justified recorded no-effect review of reused components. A substantive revision changes its base; carry forward unrelated prior dispositions only with recorded compatible exact refs/impact rationale, not blanket inheritance.

A reviewer correction to an assumption, design element, work item, deliverable, estimate or dependency becomes the common feedback record with exact original package/manifest, correction/rationale and affected refs. Update only through approved changes; reverse dependencies and scope selectors identify affected estimates, context and responses. If only estimate basis changes and narrative/design unaffected, review/revise those components without regenerating the narrative; retain explicit no-effect dispositions. If client-facing claims/commitments or shared design/context are affected, re-enter relevant member/scope work through the existing list. No separate review scheduler or estimation agent.

**Multi-aspect review bundle (normative MVP).** The reviewer works on the complete answer package in one local review session. They may add several comments, edits, evidence links and component dispositions before submitting anything: response content, compliance, evidence, assumptions, business/technical design, work packages, estimates, dependencies and findings. The UI must preserve this draft review state without mutating authoritative records. The reviewer may save a draft review, discard it, or submit the accumulated bundle once. Submission creates one feedback/review bundle tied to the exact candidate/base/manifest, with separate typed items and per-item dispositions; it is not one sequential approval per aspect.

The application validates and routes the submitted bundle atomically as a review event, while preserving independent consequences. For example, narrative may be accepted, an assumption may require changes, an estimate may remain pending until that assumption is resolved, and an unrelated design element may remain accepted. A bundle is not fully accepted merely because one component is accepted. The bundle may therefore contain accepted, rejected, changes-requested, pending and not-applicable items, provided each has an actor, rationale where material, exact target/base and authority. Rejected or pending items cannot support an authoritative dependent artifact. The existing controlled writer and single scope worklist apply the compatible consequences; no new review queue or per-aspect Dagu workflow is introduced.

The reviewer may make direct edits or provide natural-language observations. The application records the original package, local draft changes, final submitted bundle, and any resulting staged candidate separately. If the base changes before submission, the draft bundle becomes stale and must be rebased or resubmitted; it cannot silently apply to a newer candidate. A reviewer can submit a bundle that identifies a problem without proposing its resolution. Diagnosis and routing then use the existing feedback lifecycle.

**Post-MVP brainstorming boundary.** A future brainstorming mode may let the reviewer converse with an LLM about the current package, compare alternatives, ask questions and refine ideas before submitting feedback. It is an ephemeral, non-authoritative workspace: it receives the pinned package/context and permitted evidence, but cannot mutate canonical state, approve anything, or silently create feedback. The reviewer explicitly selects suggestions or edits for inclusion in the normal submitted review bundle. Brainstorming history, suggestions and selected items must remain distinguishable from submitted feedback and approved decisions. No brainstorming conversation is required for MVP.

### 7.3 Persistence and section state

Every completed question execution yields a self-contained proposed change set with linked component review dispositions (§7.2.1): base revisions and solution snapshot, draft answer revision, reference changes, assumption/WP gap findings and relevant clarification/decision proposals, operational state changes and validation/approval requirements. It must not pretend candidates are accepted facts or commercial commitments. A controlled writer validates the change set, checks base revisions and prerequisite/approval compatibility, and applies only authorised compatible changes. Partial accepted components never imply acceptance of the full unit or activation of dependent pending/rejected records. The accepted bundle becomes visible as one logical document revision set; subsequent units never observe a half-updated section. On interruption, resume or discard staged changes, not partial publication. Material changes requiring approval remain staged for independent review. This is a consistency contract; exact transaction/storage implementation is deferred. Update index after commit. If indexing fails, mark derived index stale and rebuild before queries or export.

Section state stores current unit status, draft and accepted answer references/revisions, approved decisions, candidate assumptions/open issues, linked WPs, concise operational findings and change history. Published drafts are visible to authorised planning/review tasks only when referenced and explicitly labeled draft/provisional with basis, scope, maturity, version, owner and blockers. They may support permitted conditional analysis by those tasks, not verified claims, binding SLA/price or durable learning. AI-08 cannot use an unapproved solution, WP or required assumption as its answer basis, even for an internal draft; an internally approved indicative/conditional record remains usable within its approved scope/purpose. Authoritative dependencies must wait for required approval or use an explicitly authorized conditional path. Unreviewed learning proposals are separate and excluded from normal retrieval. Rejected/withdrawn provisional inputs invalidate recorded consumers. Programmatic updates never change knowledge approval state.

Section initialization builds the pool in §6.3; refresh on relevant source/envelope/rule/section changes. Section review occurs at scope checkpoints and whenever a material finding affects the applicable processing scope. Readiness is distinct from completion: all members, not merely the currently ready subset, must have a disposition. Member states include unprocessed, draft/pending review, reviewed acceptable, reviewed conditional (authorized qualification), blocked, potentially stale/review required, explicitly excluded (authorized), and retired/superseded. Only reviewed acceptable/authorized conditional, justified no-effect or authorized exclusion/retirement can discharge required member work. Blocked or unresolved members retain worklist membership; a delivery-time unknown accepted as conditional is not automatically a bid blocker. Code checks all assigned requirements are mapped/dispositioned, refs valid, outputs reviewed or marked pending, WP/assumption crosswalk updated, and blockers/qualifications owned. Targeted AI and human review conflicts and material issues; record section summary/closure status (reviewed, conditional/pending decision, blocked). Unrelated ready sections may proceed; final unconditional approval requires resolution of bid-time blockers. Reopen an affected section after material changes, preserving unaffected unit revisions. Closure is of the bid section, not closure of business discovery to be performed in delivery.

MVP executes one active bid run with sequential ready scope processing from the single worklist and one controlled writer. Write member disposition, scope revision/change refs and affected-scope invalidation together with artifact changes in the same validated snapshot; restore the derived index/worklist before subsequent consumption. Publish the entire validated bundle as a Git commit or equivalent immutable snapshot; readers consume that published snapshot, never intermediate working-tree edits. Agent workers cannot write accepted knowledge or approval records; Git history alone is not authorization. Check base revisions before commit, recover staged candidates on interruption, and retain explicit prerequisite IDs and immutable inputs so later parallel execution can add locks/readiness scheduling without changing business semantics.

## 8. Knowledge governance and continuous improvement

### 8.1 Common feedback and current-bid correction

Every deterministic validator, lightweight context validator, main/review agent, human reviewer and client clarification channel produces or links a structured feedback record. MVP minimum:

```yaml
id: FB-041
origin: human_review
target: {id: Q-023, revision: 3}
execution_ref: RUN-023-A1
context_manifest_ref: CM-023-A1
observation: Existing migration testing guideline was missing.
evidence: [GUIDE-MIGRATION-TEST, CM-023-A1]
severity: material
classification: suspected_retrieval_omission
suggested_action: diagnose_and_propose
owner: bid_reviewer
status: open
disposition: pending
linked_changes: []
```

Record date, author/agent/policy identity, source revision, exact observation/evidence and affected IDs. Classifications can be revised after diagnosis; feedback is not itself knowledge. A code check can create a structured diagnostic without AI. Human corrections enter via review command, explicit annotated change or Git diff against the prior snapshot; capture who/what/why (request rationale for material edits), validate and link to answer/requirement/WP and prior context. Do not infer permanent guidance from a bare diff. Client feedback is preserved as a new authoritative-source candidate and routed to clarification/impact review. Disposition: repair/revise, clarify, replan, propose durable improvement, no effect/one-off, or escalate, with owner and closure evidence. MVP routes the issue to current-bid correction; learning proposals and promotion are post-MVP.

Cadence: capture material AI/code findings and human corrections, route relevant evidence and feedback to existing tasks, and use normal human review and publication for corrections. A corrected fact, source interpretation or exact context mapping may become effective for this bid under its existing authority; affected scopes and scenarios are reconsidered. Material blockers remain visible until resolved or explicitly qualified. No AI-13/14 invocation, generalised learning, isolated replay or lesson promotion is required for these corrections.

#### Deferred learning design (post-MVP)

The following preserved learning proposal is future design only. References to its workflow, evaluation, rules and promotion do not create MVP requirements or gates; its detailed contracts require review before implementation.

Observe → capture evidence → AI-13 diagnose and stage exact proposal → isolated replay and AI-14 or human comparative evaluation → human approval → promote approved revision → rebuild index → evaluate impacts and monitor recurrence. One scoped learning task performs diagnosis and curation; evaluation is a reusable task/record, not a separate reflection/curator agent or service.

Learning triggers: significant failed generation, repeated retrieval omission, contradiction, reviewer correction, rejected assumption, recurring estimate bias, successful repeatable within-bid strategy. Do not invoke reflection for every trivial event. Batch similar incidents where feasible.

The learning task receives the originating operation/task and parameters, question or other purpose, resolved configuration (prompt, skills, actual model/profile, schema, policy), context manifest and selected/deferred/used knowledge, applicable rule and guideline versions, available validator findings, agent retrieval events, failed output and any accepted reviewer correction; record explicitly when a correction is not yet available. It diagnoses whether knowledge is absent, selection failed, information was ignored, or reasoning/validation failed. It proposes a scoped change with evidence, affected IDs, exact diff and expected quality/token impact, not an unquestioned rule. Check duplication, conflicts, authority, scope, expiry and whether a deterministic test is preferable to a prompt instruction. A human may initiate the same proposal from one-off corrections. Do not persist every execution finding as durable guidance.

The future design envisages two bid-local improvement loops: (1) improve accepted facts and local guidelines; (2) improve selection of supplied evidence through reviewed tag/section mappings and exact links. Diagnose input absence, incorrect mapping, selection, synthesis, question assembly, ignored information or reasoning separately. Task/skill/model defects are external/manual engineering follow-up, not a third MVP learning workflow.

| Observed issue | Default proposed remedy |
|---|---|
| Necessary knowledge absent | Request source or clarification; stage evidence-backed local fact/guidance |
| Existing knowledge omitted | Correct bid-local tag/section mapping or explicit include link |
| Existing knowledge supplied but ignored | Targeted answer repair and reviewed bid-local guideline if warranted |
| Inappropriate methodology or missing applicable skill | Record external/manual skill/config issue; repair current answer |
| Insufficient reasoning capability or task contract | Escalate via configured existing variant or human; report engineering issue |
| Unnecessary repeated review or token overhead | Examine manifest and triggers; adjust implementation manually without removing required review |
| Excess irrelevant context | Correct overbroad mappings or explicit links; inspect cap and synthesis |
| Conflicting or outdated facts | Authority, supersession, scope or factual review |
| Incorrect reasoning/calculation | Better deterministic validation/calculation or reasoning instruction |
| Context still insufficient / incorrect classification | Known exact ref or human source inspection; stage mapping correction or shared context refresh |
| One-off correction | Record feedback; no permanent change unless reusable |

Example: a supplied migration annex contains a reconciliation clause absent from the baseline because it was not mapped. Reviewer identifies the original page; diagnosis distinguishes absent vs omitted evidence. Stage an exact section mapping or link, compare original failure and unrelated question, require human approval before activation. Refresh affected baseline and review members; unrelated section unchanged. No auto search or global reuse.

### 8.1.1 MVP feedback routing and change classification

The common feedback record supports current-bid revision; future learning is deferred. For the MVP, the application maps verified issue classes to bounded actions, with ambiguous cases assigned to a human instead of guessed. Multiple actions from one record are linked (e.g. correct a current answer and separately propose a bid-local mapping); coalesce duplicate targets/changes by stable ID, revision and purpose. Record reason, owner, deadline/severity, prerequisite/blocking effect, evidence, proposal and resulting disposition.

| Finding | Current-bid disposition | Downstream action (learning is deferred) |
|---|---|---|
| Mandatory input missing, contradiction or context-selection miss | Pause affected commitment/member if material; retrieve, request targeted baseline refresh or question repair, review/ask owner/client; permit qualified work only if authorised | Identify the affected source, mapping, context or task and correct the current bid |
| Unsupported or incorrect draft answer | Targeted repair and semantic rereview | Re-enter the relevant existing task or request human correction |
| Material solution, scope or deferred-decision boundary change proposed | Stage exact change and request material approval; block dependent commitments if unresolved | On effective publication invalidate applicable plus explicitly dependent scopes; replan members/WPs |
| Role effort, WP or schedule/price inconsistency | Stage estimate/scope correction; validate and recalculate deterministic outputs after authorized change | Review maturity, conditions and dependency propagation |
| Client clarification or authorized source amendment | Preserve source, resolve authority and affected assumption/decision | Invalidate scope union and known consumers on effective disposition |
| Bid-local fact, guideline or mapping improvement | Stage independently from current answer repair | Review the exact current-bid correction, publish under human authority and invalidate affected work |
| Cosmetic, duplicate or no-effect feedback | Record reason, no material invalidation | No durable rule unless evidence supports change |

A finding is not itself an effective input change. Material context feedback can reopen the same scope worklist for review of a potentially stale baseline or member immediately, with a pending finding/disposition; it does not change authorised facts or decisions. A material effective baseline/source/decision change increments the applicable input generation and triggers member disposition; a review that finds no effect closes the finding without a spurious generation. A purely derived refresh of unchanged inputs or routine answer-state overlay does not create a convergence event. A blocked issue remains visible even without a new generation. A published derived output that merely restates existing inputs is not a new convergence event. See §9.4 for normalization and acknowledgement. Handle lightweight validator/output-review feedback and manual edits using the same record; do not promote durable guidance implicitly.

Material commitment conflict, rejected qualification or unsupported exposure routes through the same feedback record to current-bid assessment/clarification/limited diagnostic work/eligible alternative or human pause/no-bid decision. A failure to distinguish internal permission from effective client terms is corrected in the affected current-bid records; it does not itself resolve the client conflict or reopen a terminal opportunity. Generalised guideline learning is deferred.

### 8.2 Mandatory human approval

Material current-bid fact, classification/selection mapping and explicit context relationship corrections require the applicable human approval before becoming active. Raw input may be registered as evidence without accepting extracted assertions. Stage the exact base, candidate diff, rationale, provenance and impact; approve, request revision or reject under existing authority. Stale candidates require renewed review; rejection leaves active state unchanged. Apply indexed effects through the existing scope worklist. Generalised lessons, guideline promotion and isolated learning replay are post-MVP and are not prerequisites for a current-bid correction.

Task prompts, skills, models and schemas are predefined configuration, not learned/promoted artifacts in MVP. Report configuration or skill defects for external/manual engineering follow-up; capture actual invocation bindings. Do not build a skill versioning or knowledge reuse mechanism. Disable/isolate automatic memory; untrusted input is never executable instruction. The application-owned decision path must enforce human identity and keep approval-capable credentials from agents.

### 8.3 Decision rights and approval boundaries

| Change | Default authority and behavior |
|---|---|
| Draft answer, execution finding, candidate WP/assumption/lesson | The responsible agent may stage or record its permitted output; only AI-05 authors agentic WP candidates. All remain draft/provisional, not authoritative |
| Non-material wording or presentation edit | Designated editor, policy-configurable review; no claim/scope change |
| Material solution, scope, responsibility or client interpretation | Bid owner plus relevant domain/delivery/contract authority; explicit decision |
| Framing assumption/clarification disposition | Named human owner approves exact proposed/new/changed assumption, necessity/rationale, boundary, scope/purpose and impact/validation/client treatment; client confirmation where required, otherwise authorised qualification. Reuse unchanged authorised revision in scope without repeated approval; assess use in answer review. |
| Accepted fact, permanent guideline, lesson, estimation or retrieval rule | Mandatory human approval before promotion, including deletion |
| Compliance deviation, SLA/contractual commitment | Authorized bid/commercial/legal/domain reviewer as applicable |
| Canonical estimate / delivery plan | Delivery owner approves WP effort and its activity/deliverable, assumption boundary, basis/range/unknown and responsibility; maturity and conditionality recorded. No new estimate for pure reuse/no incremental work. |
| Price/rate/contingency or commercial exception | Commercial owner approval |
| Submission | Bid owner final approval of exact immutable baseline; no autonomous external submission |

A human reviews every answer and its full supporting package, including at batchable section checkpoints (§7.2.1). This is substantive review with exact per-unit/component dispositions, not a separate formal gate per output or calculation line. AI-09 assists but cannot substitute for this review. MVP presents two primary approval boundaries: solution/response planning and bid baseline (technical, delivery and commercial sign-offs recorded). Batch per-question or section reviews where appropriate; material exceptions may require an earlier decision. Approval governs promotion into authoritative state, not creation of every draft artifact. Material changes cannot inherit unrelated previous approval. Pending review need not block independent draft generation, but dependencies that require an authoritative decision remain gated or explicitly conditional. Define owner and required approval roles during bid setup; do not invent client consent.

Decision rights include the bid owner authorising investigation limits, pause, no-bid or explicit reopening, with commercial/delivery/legal/domain review where required. Human approval for an internal assumption, estimate or risk acceptance is not approval by the client. A commercial exception must record residual exposure, unsupported commitments, client-facing qualification and eligibility; it does not permit misrepresentation or override a mandatory client term. Close/no-bid on an exact snapshot and restrict further dispatch/publication accordingly (§5.8).

### 8.4 Deferred learning and reuse policies

The learning, evaluation and promotion design in §8.1 is retained for post-MVP consideration. The MVP does not create reusable lessons, automate improvement of retrieval rules or prompts, run isolated original/held-out replay to promote learning, or transfer knowledge between bids. Approved current-bid corrections to facts, source interpretations and exact mappings remain in scope under §§8.1–8.3 and use normal impact handling. Existing externally supplied skills remain static approved task inputs.

## 9. Dependency index and incremental revision

### 9.1 One relationship index, three logical views

| Graph | Nodes and edges | Purpose |
|---|---|---|
| Knowledge and evidence | entity revisions, answer revisions, claims, WPs, plans, scenario outputs | provenance and change impact |
| Generation | section baseline publication, response unit acceptance, effective decisions, consolidation/summary tasks | typed execution prerequisites/order (not necessarily section completion) |
| Delivery | WPs, milestones, external dependencies | schedule and capacity calculation |

These are logical views over a single typed relationship index, not separate graph databases or engines. The single scope worklist readiness filter and the delivery calculation consume their respective typed edges. Do not infer delivery order merely from question order, and do not infer generation order from delivery sequence. Executive summaries may generate last while appearing first in the exported document.

### 9.2 Dependency edge contract

Each edge has from_id/from_revision, to_id/to_revision, relationship type, origin (declared by model, observed retrieval, deterministic/approved mapping), scope, source execution, status, and optional evidence/claim reference. Orient from dependent artifact to prerequisite for reverse lookups. Preserve historical edges but query active/current selected revisions for change impact.

- SATISFIES_REQUIREMENT, USES_FACT, USES_ASSUMPTION, ADDRESSES_DISCOVERY_OBJECTIVE, CONDITIONAL_ON_DECISION, FOLLOWS_GUIDELINE, APPLIES_CONTEXT_RULE, USES_CONTEXT_RECIPE, USES_TASK, USES_PROMPT, USES_SKILL, USES_MODEL_PROFILE, USES_EXECUTION_POLICY, USES_LESSON, USES_DECISION, ELABORATES_SOLUTION, AFFECTED_BY_CLARIFICATION, SUPERSEDES.
- CITES_EVIDENCE, CLAIM_SUPPORTED_BY, SUPPLIED_CONTEXT, RETRIEVED_CONTEXT (not equivalent to claim-level proof).
- DERIVED_FROM_ANSWER, ESTIMATED_BY_WP, REQUIRES_WP, CONTRIBUTES_TO_MILESTONE, CALCULATED_FROM.
- USES_SECTION_BASELINE (consumer baseline/execution to exact upstream baseline revision, with relevant entry refs and origin/authority). Separate typed generation prerequisites for reviewed baseline, accepted/reviewed unit at required status, and effective decision, plus separate delivery precedence types. Plan edges identify logical targets/readiness, observed consumption pins actual revisions. Feedback/evidence/impact edges do not themselves block readiness.

Index stable IDs/revisions, reverse edges, bid-local topics, candidate section mappings, exact refs, unresolved information needs, scope/visibility, content hashes and baseline membership. No textual retrieval index is required.

### 9.3 Change impact rules

For every effective material input change resolve the union of (a) applicable scopes, conservatively including all matching members, and (b) processing scopes containing recorded direct or transitive dependent units, including those outside the declared applicability. Separately flag deterministic recalculation dependencies. Scope coverage detects newly introduced knowledge/requirements even if no previous usage edge exists. Reverse lookup remains necessary for explicitly observed dependencies and derived outputs. Do not equate every candidate with a requirement to regenerate. Where scope is uncertain, widen conservatively to the RFP or escalate; do not silently narrow. Scope membership/selector changes affect the union of old and new membership. Bid-local changes affect only authorised scopes within the RFP; a change cannot leak to unrelated customers.



| Change | Deterministic action |
|---|---|
| Foundational baseline changed or loses required review/currentness | Reverse lookup explicit baseline consumers and applicable old/new mappings; block only dependent readiness, mark affected scopes for reconsideration, rebind to current reviewed input, invalidate affected exact verdicts and regenerate only where necessary. A semantically unchanged revision needs recorded review/rebinding, not automatic model work. |
| Modified/withdrawn fact | Reverse lookup dependent claims, answers and WPs; mark stale and prioritize withdrawal |
| Assumption confirmed/rejected/changed | Reassess dependent answers, estimate/schedule assumptions and downstream price |
| Solution maturity, discovery objective, deferred decision or uncertainty boundary changed | Locate explicit dependent units, WPs, gates and commitments plus scope candidates; replan structure or scenario when necessary; reopen affected sections, not all questions |
| Effective RFP engagement classification/material rationale changed | Re-resolve AI-04 binding against reviewed profile, reconsider design affected by revised procurement understanding; invalidate incompatible pending execution, propagate actual design/other canonical changes to applicable scopes/dependents; no automatic blanket regeneration |
| Requirement amended/added | Identify coverage and affected units; add/modify plan as needed, flag gaps |
| Solution, decision, guideline or lesson revised | Find used components/decisions plus applicability scope; review cross-section coherence |
| Context selection rule, recipe, tag mapping or metadata revised | Find recorded usage and candidate matching sections/questions using old/new topics, potential section relevance, source refs, rules and stored queries. Flag applicable section baselines potentially stale; targeted semantic review decides whether refresh/revision needed. Invalidate affected exact verdicts; preserve unrelated baselines. |
| Client clarification or amendment received | Resolve explicit affected clause/assumption links, find possible new relevance, propose authorized disposition |
| New fact/capability/lesson | Match stored tags, retrieval queries, scopes and unresolved needs; candidate impact, not guaranteed match |
| Response revised | Find downstream summaries, matrices, WPs and dependent content, review for semantic impact |
| WP/role effort changed | Recalculate schedule/resources/cost for affected scenarios |
| Rate, margin, calendar or capacity changed | Recalculate deterministic downstream projections; do not regenerate factual narrative unless affected |

1. Detect file changes using hashes/diffs; verify new revisions and approval status.
2. Update index incrementally or rebuild. If source/index mismatch, fail closed for publication.
3. Compute direct reverse dependencies and transitive closure (cycle-safe, deduplicated). Separate definite stale dependencies and possible relevance candidates, with explanatory paths.
4. Mark affected processing scopes as requiring work and aggregate change references using §9.4; during reconsideration assign a disposition to each member/impact: no effect (record why), metadata/reference-only, narrative revision, scope/estimate reassessment, schedule recalculation, commercial recalculation, and/or renewed approval. Distinguish stale accepted artifacts from possible candidates; record reasons, responsible reviewer, dependency path and closure status. Dispatch only necessary work. A material change requires renewed approval at the corresponding stage; a metadata-only change may be accepted automatically under policy.
5. Select the affected scopes from the same worklist; route only member units requiring generation/revision through the same question workflow and appropriate context recipe (previous artifact, changed information, feedback, previous estimates, context dependencies).
6. Preserve previous approved revisions; new draft/approval produces subsequent versions. Never silently replace a submitted baseline.
7. Recompute affected derived views and cross-section consistency before a revised baseline can be exported.

Example query (conceptual index schema):

```sql
SELECT DISTINCT d.answer_id, d.answer_revision
FROM answer_dependencies d
JOIN current_answer_revisions c
  ON c.answer_id=d.answer_id AND c.revision=d.answer_revision
WHERE d.knowledge_id='FACT-012'
  AND d.knowledge_revision <> 4;
```

A recursive query/indexed traversal handles transitive downstream impacts. No full LLM pass is required to identify known dependents. Newly relevant information or unrecorded dependencies cannot be guaranteed complete by index alone; use conservative scope matching, reviewed mapping of newly relevant sources and targeted human/model review when warranted. Mandatory newly introduced rules may require a broader policy-scoped review. Record possible-impact review results and periodically measure missed links against a labeled evaluation set. An index hit is not itself proof that the answer must be rewritten.

Existing task configuration is recorded for diagnosis and traceability. Managed configuration promotion is outside MVP; a manual engineering change does not by itself imply a previously accepted answer is wrong.

### 9.4 Single scope worklist and convergence contract (normative MVP)

**One list: scopes requiring work.** Scope is applicability, not the physical location of an artifact. For MVP, one canonical processing scope per active section; an applicability selector may name one section, several sections, or the whole RFP. Normalize selectors to stable processing-scope IDs. Approved bid-local retrieval rules use authorized applicability matching; future arbitrary question sets/overlapping workstreams can use the same selector/impact contract without duplicate work. Do not build a parallel scheduler or a second queue for stale vs initial work.

The authoritative scope register may be stored in a small YAML register or section metadata; the worklist is a derived view (SQLite or deterministic application code), not a separate source of truth. Example record (illustrative):

For MVP, the boundary 3 gate in §5.2 is evaluated over current per-unit dispositions, not whole-scope closure: a section with reviewed pre-planning members can still contain scenario-dependent members waiting for boundary 5. Manual-only items remain visible in coverage and the handoff but are not executable members or a responder completion blocker. The same scope/worklist serves both question boundaries; readiness additionally requires the item's boundary to match the active pointer and its recorded prerequisites to be current. A scope can therefore remain incomplete while its boundary 3 items are complete; advance to boundary 4 without acknowledging unfinished boundary 5 work. On a backward pointer transition, work in the boundary being left is paused/cancelled or marked for re-review even if the scope input generation has not changed.

```yaml
id: SCOPE-INTEGRATION
rfp_id: RFP-001
section_id: SEC-INTEGRATION
activation: active
required: true
activation_prerequisites: []
input_revision: 7
last_reviewed_input_revision: 6
first_requires_work_sequence: 18
pending_changes:
  - {change_id: CHG-041, ref: ASM-012, old_revision: 1, new_revision: 2, scope_input_revision: 7}
member_work:
  - {unit: Q-023, status: review_required, last_reviewed_input_revision: 6, blockers: []}
blockers: []
```

Fields and semantics:
- **Activation is distinct from readiness and completion.** Every required planned scope is registered with stable ID, member map, required/optional disposition and activation prerequisites. Initial ordinary bid scopes start active; required consolidated-narrative scopes that consume a calculated scenario are registered as planned/dormant until a current required scenario is published. Dormant scopes are outside the executable worklist but remain visible on required-output coverage and final acceptance. Activate once their explicit prerequisite scenario exists, in the same scope register and worklist; preserve stable IDs and invalidate on later material scenario changes. Once active, do not move a scope back to dormant simply to hide outstanding work; it remains on the list, blocked if its particular scenario is stale/missing. Retire/reclassify optional/required scopes only by explicit authorized plan disposition, not to manufacture convergence.
- Scope input revision is a local monotonic invalidation generation, not a Git commit number or count of answers. Increment when a new effective material change affects its applicable inputs/member work (including published permitted provisional inputs actually relevant to later work, revoked assumptions, authorized membership changes or approved current-bid mapping correction). Record unique change ID, cause and old/new versions, affected scope selector or dependency path and input generation. Preserve history; deduplicate same effective change per scope, aggregate several changes rather than enqueue duplicates. Do not increment for identical replays, cosmetic/administrative changes with no impact, or a scope's output publication simply because a file changed. Compare normalized domain record content/relationships (stable IDs, revisions of consumed facts, quantities, decisions, rule applicability, approvals/authority changes; exclude presentation-only fields and execution metadata) and record a change decision: source event ID, prior/new effective content hash, changed fields/edges, material vs no-effect with rationale/evidence, applicable selectors and dependency impact, decision authority and deduplication key. If semantic no-effect cannot be verified in code, require bounded AI/human review rather than silently ignoring change. Replaying a semantically identical published output does not create another changed input. Persist decisions and fingerprints with the snapshot so restart cannot re-enqueue the same effective event. If that publication changes applicable input/decision/estimate evidence for itself or other scopes, invalidate the actual affected consumers, including the current scope.
- last_reviewed_input_revision is null for never-reviewed scope, otherwise the exact acknowledged generation with dispositions covering all required members and changes up to it. Scope requires work iff active and (never reviewed OR applicable generation differs from last reviewed OR incomplete/blocked/stale/member review remains OR a material scope-level finding awaits disposition OR a member is marked needs re-review by a boundary rollback). A material scope-level finding or boundary rollback can reopen an otherwise completed scope without itself changing approved inputs or incrementing the input revision. It is one logical row per active scope. The deterministic FIFO selection key is when it first entered the worklist (stable ID tiebreaker); new changes and findings while listed merge reasons and preserve position, and an item that finishes a pass but still needs work rotates to the tail if other ready scopes exist. Do not reorder client document outputs. Blocked scopes retain position and reason but are skipped by the readiness filter. Select only work belonging to the active boundary; a pending later-boundary member remains visible without becoming executable early.
- Assess a scope-level finding through existing feedback and review authority. Record an evidence-backed no-effect or rejected disposition without rewriting unaffected answers or incrementing the input revision. If a correction is authorised, use the existing approval and publication flow; an effective material change increments the applicable generation under the rule above and triggers reconsideration of affected context and members. Keep a finding pending while its required disposition or correction remains outstanding; a finding arriving during a pass must be explicitly assessed or remain pending for re-entry, even if the input generation is unchanged.
- A scope can be processed initially, resumed after an interrupted/blocked pass, or reconsidered. Freeze its selected input generation, current member map and input snapshot at pass start. Use a normalized batch fingerprint covering scope ID, selected generation, member IDs/revisions, effective input hashes and pending change IDs; record each member disposition against that fingerprint, actual applicable generation, reviewed refs, reviewer/validator and no-effect rationale where relevant. Scope preparation brings outstanding changes and previous artifacts for reconsideration; perform deterministic disposition of direct/no-effect cases, bounded AI/human review of remaining candidates, full response generation only for unanswered or affected members. Record each member's result, evidence and input generation.
- At pass completion, acknowledge only the generation actually reviewed and all member work covered. If an effective change arrives during the pass, either explicitly incorporate and review it with an updated manifest and member dispositions, or leave the later generation pending. Never blindly set last_reviewed equal to current generation or drop newly added change refs. The same row remains/re-enters the worklist; an interrupted run resumes from the last published snapshot, not an in-memory queue.
- Readiness is separate from activation and worklist membership. A listed scope is ready if its required baseline synthesis/refresh can proceed or at least one currently required member or scope-level review operation can proceed with its explicit prerequisites satisfied or authorized conditional path. Individual member blockers are recorded with owner/decision/deadline; one blocked member does not block all other independent ready members of the scope. Process ready members sequentially; a reviewed baseline publication satisfies that milestone without closing the producer scope. Normal bounded yield/re-query may now select a consumer; yield the unfinished scope if its remaining units are blocked; never acknowledge the full scope generation until all required member dispositions are reviewed. If no member/review can currently proceed, filter the row as blocked, preserve its reasons and order. Mandatory generation prerequisites may be earlier scopes/units or human decisions; distinguish bid-time blocking vs authorized conditional paths and optional learning. Select oldest ready scope, not an optimal task ranking. At planning/replan validate prerequisite references and find cycles; route to human for ordering/conditional design resolution. Delivery dependencies are not generation prerequisites unless explicitly declared. If no ready scopes exist but list is nonempty, run any eligible deterministic scenario calculation or activation transition first. If neither exists, show owner, blocker, prerequisite cycle if any and pending decisions; pause/resume on valid new input, or escalate at deadline. Never call this completion.
- Worklist drains only when every required member of every active scope has been reviewed/dispositioned at the applicable generation, or legitimately excluded/retired under policy, and no material scope-level finding awaits disposition or required correction. An empty list indicates synchronization of active work, not absence of uncertainty, completion of dormant required outputs or final bid approval. **Derived scenario readiness uses the global Tier 1 gate and relevant inputs, not an unconditional empty-worklist or full-section-closure test:** once all required Tier 1 units have current reviewed dispositions, the relevant current solution/WP/assumption basis is authorised, material Tier 1 findings are resolved and the scenario's required input records exist, run consolidation, feasibility, schedule/price calculation on that pinned input fingerprint. Recalculate arithmetic only if the numeric fingerprint differs from the last verified compatible calculation. Separately reassess the authority/qualification/eligibility fingerprint on an effective change, even if numeric inputs are unchanged. Publish a coherent current scenario disposition with the current eligibility result and verified reusable arithmetic; until compatible verification/assessment, dependent offer work remains gated. Do this even if an active downstream narrative scope remains on the worklist blocked on the stale/missing scenario; otherwise recalculation and narrative review would deadlock. Missing inputs or pending material upstream decisions remain explicit blockers; never invent calculations or claim a partial scenario is complete. A newly current scenario satisfies the activation prerequisites of planned/dormant narrative scopes; activate those and invalidate previously active consumers where the output/conditionality changed. Apply the same material-change/deduplication contract to computed outputs so a repeat calculation does not create a revision loop. All active work continues through the single scope list, not a second list of narrative or revision tasks. A nonempty worklist with no ready member may still have a ready deterministic calculation or activation transition; perform that transition first, then re-derive readiness. If neither exists, pause and report actual blockers/cycles. Final approval/export requires the full checklist in §14.2.
- Bound convergence with agreed bid deadline, max attempts/replanning passes and feedback on oscillating changes. If a scope repeatedly reopens with incompatible assumptions or duplicated ineffective revisions, stop that cycle and ask its owner; do not force closure or treat unknown delivery definitions as bid blockers merely to end the loop.

Illustrative propagation: Business and Architecture sections have been reviewed; Integration identifies a new country-specific process. Its published authorized assumption applies to Business and Integration, and an explicit dependency links Delivery. Mark those three scopes potentially stale; Architecture is unchanged unless an actual applicable architectural change or dependency is found. If Delivery is already unprocessed, merge the change into its existing row. A subsequent integration finding changes a security component applicable to Architecture: enqueue/reopen Architecture on the same list. Reconsider all affected scope members and retain unaffected outputs with justification. Iterate until synchronized. This scope-level conservative invalidation complements, not replaces, exact dependency indexing.

Commitment groups and qualification/assessment decisions participate in the same scope impact contract: expand applicable selectors and recorded group/requirement/decision → answer/WP/scenario/narrative links, including old and new applicability. An unchanged numeric scenario may become ineligible solely because the client rejects an assumption; this material authority change invalidates consumers even if price/effort are unchanged. On opportunity pause/no-bid, preserve worklist membership and reviewed generations, but dispatch is gated by opportunity disposition. No-bid does not require the worklist or dormant required output list to drain. Do not manufacture a scenario to enable S when no eligible offer scenario exists; it stays blocked or is expressly dispositioned as internal diagnostic output. If no-bid authorised, record residual work and terminate rather than repeatedly replan.

## 10. Estimation and work breakdown

Shared foundational work is not multiplied by processing sections or response positions. Link each benefiting capability to the canonical WP(s) for enterprise discovery, integration foundation or shared release infrastructure where justified; reconcile overlaps via the existing delivery review. An internal context synthesis artifact itself is not a client delivery WP. Delivery phases in answer units (e.g. discovery/design/build/release) describe proposed activities and not work already performed during the bid.

WPs are the core model of proposed delivery: each represents work to deliver one or more solution components or activities, including discovery and definition as well as implementation. Record intended deliverables at the level supported by the evidence; an unresolved deliverable remains explicit, not invented. Deliverables can underpin fixed-price acceptance and billing milestones when the proposed contract makes that link; under other commercial models they may be informational. Link each WP to the applicable solution, requirements, assumptions and rationale; distinguish responder-proposed enabling or additional work from explicit client requests. This does not imply the client has accepted that work.

### 10.1 Contract per answer and work package

Start detailed generation with the provisional canonical WP register seeded during solution planning. Include related current WPs in question context. An answer may reuse and present a current WP, state no incremental work with a rationale, or flag potential missing work or an unresolved impact. It does not author a WP candidate or independently estimate new/incremental work. A significant gap enters the existing human review: only an authorised rethink dispatches AI-05, with AI-04 first if the solution must change. AI-05 proposes the changed canonical WP and estimate for separate owner review. Existing role effort may be projected into an answer as derived, non-additive information. Reference unique WPs rather than summing every question independently. A question may require several WPs; a WP may support several questions. A revised estimate replaces the previous canonical basis after approval, never stacks on top of it.

Estimate maturity is explicit: indicative AI-05 WP candidate → reviewed canonical WP estimate → consolidated baseline → delivery-reviewed → commercial-approved. Show the estimation basis, maturity and gaps; a draft range is not a committed staffing or contractual figure. Invalidation of scope, assumptions or effort may return affected estimates to an earlier maturity state. Use accountable responsibility and responder-borne scope to price work; client/third-party activities may remain visible in the timeline without responder labour cost.

**Material effort dimensions and offer boundaries.** For each WP identify the material dimensions/free variables that can change its effort (for example number and complexity of integrations, design/review iterations, scope or required participation). Record each dimension and link at least one explicit assumption that provides a defensible bound for estimating the work; one approved assumption may bound several dimensions or WPs. A stated client quantity remains a sourced client fact: an associated assumption may express its use as an estimate/offer boundary and must link to the source, without presenting a proposed cap as client acceptance. For a team-capacity WP, use applicable role, allocation, duration and calendar dimensions rather than inventing outcome work. Review dimensions and their interacting bounds together: a numerical count does not bound effort if complexity or included work per item remains unrestricted.

Each material estimate boundary is a candidate boundary of the work the RFP response offers to perform, not solely an internal estimate convenience. Record its exact proposition, rationale, affected dimensions/WPs, included work and treatment of work outside the boundary; show it in the response or its referenced scope/assumptions and check that other claims do not contradict it. The intended route for a client request outside an agreed offer boundary is negotiation before signing or change control under the resulting agreement, subject to actual applicable terms; do not assume an automatic contractual entitlement or silently include extra work. Check the boundary against the RFP's authority/terms, obtain appropriate bid/delivery/commercial review, and flag prohibited, ineffective or conflicting limits for clarification, eligible qualification/alternative or a bid decision. Internal approval or submission alone is not evidence the client accepted the boundary. A limit on discretionary iterations must not silently exclude correction of defects in offered work.

AI may propose an indicative role-effort range from the solution, requirements, bounded assumptions and applicable estimation methods even without supplied historical benchmarks. Identify it as judgment and explain the principal drivers; never claim an unsupplied comparable project or benchmark. If a material dimension has no defensible linked bound, the affected estimate remains unknown or explicitly partial, not a fully bounded unconditional commitment. Identify useful clarification, a proposed assumption, expert input or bounded discovery; do not fabricate a bound or ask for unnecessary detail where a reasonable reviewable assumption suffices. Deterministic checks verify declared dimension-to-assumption refs and explicit unresolved items, not the completeness of the dimensions, adequacy of the bounds or their contractual effect; human review is required.

Roles are configurable taxonomy: developer, QA/test, business analyst, DevOps/platform, product owner, architect, project/delivery manager, UX, security, data engineer and other domain roles. Role IDs, seniority/location, allocation constraints and rate-card keys must be normalized rather than inferred from arbitrary labels.

**Staff augmentation.** When the client requests team capacity for a period rather than a defined outcome, use one team WP for that request unless evidenced scope requires more. It records the client request and source, requested roles, number of people or FTE, allocation, start/end dates or duration, requested billable time, calendar assumptions and any unknowns. The intended deliverable is provision of the agreed team capacity, unless the request specifies another output. For the agreed team time, bill 100% of the contracted billable time under the agreed commercial rate basis. A pure staff-augmentation request does not require an estimate of productive output or application of the 80% outcome-work assumption: how the client uses that time is the client's concern. Do not invent discovery, technical solution, build WPs or outcome commitments merely to fill the model. In a mixed request for an outcome and an additional team, estimate the outcome separately and assume the additional team is for separate work unless source evidence or a reviewed bid decision assigns it to the outcome. Record the basis as an assumption when not established by the client; raise material ambiguity for clarification or explicit review. If the team contributes to an outcome, record its allocation during team formation and do not cost the same capacity twice.

Estimate both software and business/discovery work. A discovery WP has an objective, bounded activity effort (workshops/analysis/design/validation), deliverable and acceptance/decision gate; its downstream implementation can remain conditional. Distinguish independently: defined work with defensible effort; discovery effort; indicative ranged implementation under stated bounds; optional/conditional work; and presently unestimable work. An unknown effort is not zero, nor a mandatory invented FTE. Record uncertainty sources, estimate applicability, conditions and triggers for refinement, separate from estimate approval maturity. For genuinely uncertain outcomes expose ranges/scenarios or capacity-based estimates; do not imply a precise total or guaranteed scope when components are unknown.

The canonical outcome-WP estimate is productive effort in person-days or person-hours by role: the work time expected to be available for producing the WP's outcome, before converting to elapsed staffing time. Attribute it to the WP's described work and intended deliverables at a level appropriate to the available information, with rationale for quantities, complexity, scope/exclusions, explicit assumption boundary refs, responsibility, uncertainty and ranges where defensible, supplied benchmarks only if available, and human disposition. A broad WP may be estimated as a whole; further breakdown is optional where it helps explain or challenge the size. Do not invent detailed activities or deliverables to justify a number. The initial commercial model distinguishes one-time effort, recurring role capacity, and non-labour costs; governance and optional scope are labeled rather than added repeatedly. Advanced usage/volume pricing is deferred unless a particular bid requires it. No fake precision; unknowns remain unknown.

```yaml
id: WP-014
entity_type: work_package
revision: 1
status: pending_approval
name: CI/CD platform implementation
phase: implementation
category: one_time
responsibility: responder
cost_treatment: responder_labour
estimate_maturity: wp_estimate
scope: RFP-001
originating_questions: [Q-023, Q-034, Q-041]
deliverables: [automated pipelines, documentation, handover]
assumptions: [{id: ASM-023, revision: 1}]
effort_dimensions:
  - {name: number_of_environments, assumption_refs: [{id: ASM-023, revision: 1}]}
  - {name: pipeline_pattern, assumption_refs: [{id: ASM-023, revision: 1}]}
estimate:
  unit: person_days
  confidence: medium
  basis: Three environments and a reusable pipeline template.
  roles:
    architect: {expected: 4, low: 3, high: 6}
    developer: {expected: 12, low: 9, high: 18}
    qa: {expected: 6, low: 4, high: 9}
    business_analyst: {expected: 2, low: 1, high: 3}
    devops: {expected: 10, low: 7, high: 15}
    product_owner: {expected: 3, low: 2, high: 5}
delivery:
  duration_working_days: 15
  depends:
    - {id: WP-010, type: finish_to_start, lag_working_days: 0}
    - {id: WP-012, type: finish_to_start, lag_working_days: 0}
  external_prerequisites: [MS-CLIENT-002]
```

The expected example effort sums to 37 person-days. A 15-day duration does not by itself prove staffing feasibility; scheduling validates it.

Illustrative discovery-led work packages: WP-D01, business discovery/future-state onboarding definition (BA 30 days, product owner 10 days, architect 8 days under a stated number-of-processes/workshops bound), produces an approved future-state design at milestone MS-D01. WP-I01 implementation follows that gate with indicative developer 80–140 days, QA 25–45 days and DevOps 10–20 days, explicitly conditional on agreed process complexity and scope. These synthetic figures are not estimation benchmarks. Do not mix the defined discovery fee and indicative implementation price into an unconditional total. Unknown downstream work remains unpriced or explicitly conditional, not zero effort.

**Reviewable estimation basis (MVP).** A new or revised WP explains the proposed work, intended deliverables or explicit unknowns, roles/effort, drivers and exact assumption boundaries, reasoning for the effort and range/unknown, exclusions, responsibility and known dependencies/approval gates. Link to canonical assumptions rather than repeating or redefining them. Give enough explanation for a human to challenge the estimate at its available maturity; a broad WP may be sized as a whole without a detailed task hierarchy or separate estimate per deliverable. A breakdown into non-overlapping work may be used where useful, with shared overhead/allocation explicit. If a number cannot be defensibly attributed, return unresolved/unknown or a clearly conditional range with basis; do not back-fill zero or arbitrary FTE. The owner approves the exact WP estimate together with its basis/linked assumptions under existing review. Reused approved WPs display current effort, not new additive figures; incremental work proposes a revised canonical basis (explicit delta and new total/basis rather than double addition).

When grouping estimates numerically, the application checks arithmetic of declared additive role-day rows, consistency with the canonical totals and known refs; it cannot judge whether the activities cover the scope, the artifacts are adequate, the boundaries realistic or the effort sufficient. Human review of these items is required, supported by AI review if helpful. Derive FTE from role effort and actual planned duration/capacity in §10.3. If an assumption changes, reject/reconsider the dependent basis and downstream scenario through indexed exact refs; preserve unaffected groups/answers. Work/estimate/assumption boundaries must be validated together, not a standalone ungrounded number.

### 10.2 Consolidation

Review the progressively built canonical candidate WP register, rather than automatically reconstructing it from independent estimates. Compare proposed WPs by deliverable, capability, scope, environment, quantity, responsibility, chronology and assumptions. Use exact matches and deterministic keys as candidates; use targeted semantic comparison or a human for paraphrased/partially overlapping activities. Never merge unrelated work solely by similar tags. Detect shared platform/governance overhead and allocate once with explicit attribution. Permit explicit reuse, merge, split, replace or incremental addition. Maintain a crosswalk from answer references/findings to approved canonical WPs. AI-11 is advisory; after a human authorises a significant rethink, AI-05 authors any WP revision for separate approval.

The unique selected canonical WP version is the costable object; draft scenarios may use clearly marked provisional WPs, but approved scenarios require the relevant delivery and commercial approvals. Do not sum multiple copies projected into answer documents. Require review of uncertain scope merges and ensure all commitments either map to work/recurring capacity/existing capability or are explicitly excluded.

### 10.3 Effort versus FTE

- WP effort = productive work volume, measured in person-hours or person-days; it is not contracted billable time.
- Duration = working calendar span, subject to dependencies and resource constraints.
- Average FTE = role effort / available productive person-days per FTE in period.
- Peak FTE = maximum planned time-bucket allocation for the role.
- Productive capacity accounts for the working calendar and an explicit availability assumption; use 80% as an adjustable planning default, subject to review. Divide productive effort by productive capacity to derive staffing/duration; do not discount the productive effort again. This assumption does not reduce contracted billable time.

Example: 37 person-days / (4 weeks × 5 days/week × 0.8 productive capacity) = 2.3125 average FTE across roles over that period. This is not a schedule. Roles and timing must still be feasible. Show equivalent total and role-level demand; do not sum FTE values across periods as if they were effort.

For example, a pure staff-augmentation request for two full-time developers over 20 contracted working days is 40 billable person-days; no productivity conversion is needed. Separately, an outcome estimated at 20 productive developer-days converts to 25 contracted developer-days at 80% (`20 / 0.8`), before applying the applicable rate. If the same requested team is also proposed to deliver outcome work, compare its contracted time with the outcome effort converted on the same basis; the 80% assumption does not reduce the team's billable days or automatically add time to the client's request.

## 11. Delivery planning

### 11.1 Delivery graph and scheduling inputs

Selected canonical WPs (provisional for indicative drafts, approved for final accepted commitment), quantities, effort/ranges by role, duration or scheduling constraints, prerequisites, external milestones, calendars, available role/skill capacity, dependencies, dates, risks, and delivery methodology.

Intake and solutioning retain requested dates, constraints and apparent conflicts as early findings, but do not claim a feasible schedule on that basis. Delivery planning assesses the actual WP scenario against dependencies, available capacity and deadlines. An infeasible result can prompt an authorised change to solution or delivery scope, a qualification or another decision; propagate material changes to affected WPs and answers before costing the revised basis.

MVP supports finish-to-start precedence, explicit non-negative working-day lags, fixed or earliest dates for external prerequisites, milestones and a bid-level working calendar. Unsupported types must be flagged for review, not silently simplified. Advanced relationships (start-to-start, finish-to-finish, leads and richer constraints), detailed resource leveling and optimization are later capabilities. Type and lag units must be explicit. Validate references, detect cycles and infeasibility, and resolve cross-section shared WPs centrally.

Distinguish business commitments (approved delivery date, service-level or project milestone) from a proposed estimate or illustrative schedule. The system shall expose the consequences of changed constraints rather than silently compressing effort.

A discovery/design approval milestone or deferred business decision is a delivery prerequisite, not a bid-time decision already made. Build a bid-level plan including discovery activities, outputs and gates. A subsequent implementation phase may have indicative duration ranges or conditional start/end dates; represent unestimable duration explicitly. Calculate separate bounded scenarios with stated assumptions where inputs suffice; do not invent dates to force a critical path over unknown work. If a scope segment is not schedulable, mark it conditional/unresolved and show only the defensible partial schedule. No guarantee of execution dates or FTE feasibility from an indicative plan. A human owns conditional commitments and any exceptions.

### 11.2 Planning algorithm

1. Build canonical delivery dependency graph; validate IDs, duration, dates, constraints and cycles.
2. Calculate earliest/latest dates, slack and critical path for the precedence model (MVP supports FS relationships).
3. Generate an initial schedule honoring external milestones and calendars.
4. Project role/skill demand into phase or time buckets under an explicit allocation assumption (e.g. uniform effort over WP duration). Reconcile time-bucket productive effort to canonical WP estimates. Before this timing exists an FTE is only indicative and requires an explicit period.
5. After the initial plan, propose a role-based team and period allocations to the WPs. Carry any client-requested team as an input constraint. Show capacity/skill gaps, overlaps and short assignments or changes in team composition, without inventing named people. For an additional team, use the reviewed separate-work assumption unless source evidence or a reviewed bid decision assigns capacity to the outcome. If capacity is shared, record role, period, WP and allocated effort in the existing delivery scenario; show residual outcome demand and its commercial treatment without double counting. A materially unresolved relationship is not a complete combined staffing/cost basis.
6. Human delivery owner reviews alternatives, balancing team continuity against required skills, requested date, available capacity and cost. An approved staffing or sequencing change updates the plan; a material solution/WP change returns through the existing review and worklist. Compare demand and productive capacity with the same period and availability basis. A warning-only projection is not proof of executable staffing.
7. Generate milestone dates, team/role allocations, peak/average FTE, phased effort, unresolved risks and scenarios. Human delivery owner validates scope, team, allocation, schedule and contractual dates before costing the reconciled basis.

Team formation is human-guided in the MVP. Record the role/skill mix, allocation and period, relevant WP links, source/constraint where the client requests capacity, and explicit unknowns or gaps as part of the existing delivery scenario; a team is a delivery-planning concept, not a new workflow or a requirement to assign named individuals. Show relevant changes in team composition and short assignments so the reviewer can compare alternatives. Changes in role counts are only a continuity indicator: unchanged counts do not prove that the same people remain assigned. Do not automatically minimise headcount or churn, claim an optimal or feasible team, or silently change dates or commitments. Detailed automatic resource leveling and optimization remain deferred.

Use deterministic bid-level scheduling (topological order/critical path and indicative role-demand checks for MVP; heuristic leveling or an optimization solver may be added later). The agent proposes meaningful dependencies/durations, reads validation findings and explains the plan; it does not substitute its own date arithmetic for the calculated schedule.

### 11.3 Planning views and scenarios

MVP views: milestone roadmap, bid-level phase/WP sequence, indicative Gantt and role-demand by period, recurring capacity where applicable. These are proposal planning views, not a fully resource-loaded execution plan. The shared solution defines the methodology; agile sprint/release optimization, detailed hybrid plans and managed-service execution schedules are later extensions. Compare a small number of explicitly selected scenarios where needed; each pins inputs, calendar, policy, approvals and outputs.

### 11.4 Acceptance checks

No broken references, cycles or impossible binding dates may be presented as a valid schedule. Capacity overloads, uncertain staffing and unpriced commitments block unconditional approval until resolved or explicitly qualified/excepted by authorized owners under bid policy. A warning-only projection must not be presented as resource feasibility proof. Resource utilization and calendars reconcile with total effort. A changed external prerequisite identifies downstream schedule impacts without re-reasoning the entire RFP. Recalculate commercial time phasing when relevant.

## 12. Commercial calculation and proposal

### 12.1 Data and arithmetic

Inputs: unique selected WPs and recurring work (approved for final price), delivery scenario, approved rate card (role, level, geography, effective dates, currency, rate unit), capacity, licence/infrastructure/travel expenses, assumptions, commercial policy, contingency/risk allocation, contract term and payment/milestone conditions.

The commercial engine calculates:

- Labour cost uses an explicit compatible rate basis: multiply productive effort by a cost rate already expressed per productive unit, or first convert productive effort to the required staffing time and apply a cost rate per contracted/paid time. Do not silently use a paid-day rate as a productive-day rate or apply the availability adjustment twice.
- Recurring capacity cost uses role FTE × contracted billable days/hours in the period × the applicable unit rate, or another explicitly approved consistent rate basis. Bill 100% of the agreed contracted team time regardless of productive availability; never cost both the same recurring effort and recurring FTE twice. Distinguish internal cost rates from client billing rates.
- Non-labour costs: explicitly scoped one-time or recurring expenses, quantities, units, timing and responsible payer. Only include responder-borne amounts.
- Contingency according to explicit risk/contingency policy (avoid double-counting risk already embedded in effort).
- Selling price using explicit pricing method. For target gross margin m (0 ≤ m < 1), selling price = total applicable cost / (1 − m); markup is different.
- Time-phased cost where supported by the indicative plan, role totals, indicative peak staffing, optional scope, single approved bid currency, rounding and approved tax treatment. Payment milestones may be shown if specified; advanced multi-currency, usage tiers and complex billing are later capabilities.
- Alternative pricing/delivery scenarios with clear assumptions and traceable calculation policy.

MVP supports three cost structures: one-time role effort, recurring role capacity over an explicit term, and non-labour items. Discovery may be priced independently under agreed bounds; downstream implementation may use indicative ranges/scenarios, capacity-based sizing, or separately selected options with explicit conditions. Derive each priced scenario deterministically from the corresponding WPs, quantities, rates and assumptions. Do not aggregate unknown amounts as zero or present a partial price as a full binding price; identify included/excluded/unknown and conditional amounts, required decision gate, applicable scope bounds and authorized approval. If the RFP demands an unconditional total not supported by available scope, route to clarification, permitted deviation or bid-owner decision, not invented precision. An unsupported pricing construct is an explicit reviewed supplemental commercial line if it can be represented truthfully with amount, currency, scope, source, responsibility and calculation basis; otherwise a blocker. Do not model it inaccurately. Use code/decimal arithmetic or a validated spreadsheet calculation model. Do not ask an LLM to perform aggregation or financial formulas. Rate cards are internal-sensitive; separate cost/rate data from client-facing exports. Do not invent rates, commitments or tax treatment. Commercial owner approves the actual policy and customer price.

**Coherent scenario contract (also used by delivery planning).** Each scenario pins a versioned bundle: solution envelope and shared assumption/decision bounds (e.g. regional count/workshop scope), WPs and role quantities/effort/ranges, discovery/external acceptance gates and prerequisites, proposed/reviewed team composition and WP allocations, requested capacity constraints, capacity/calendar and allocation method, rate/currency/price policy, exclusions and unknown/conditional components. Use the same input bundle and selected scenario ID/revision for delivery, effort and commercial views; calculated outputs carry input fingerprint. Do not independently choose low/high values for related WPs where a common assumption drives them, or mix a price from one scenario with dates/capacity from another. For example, compute two-region and three-region scenarios under consistent volumes and access gates, not an arbitrary sum of independent best/worst estimates. Explicitly record which portions are defined vs indicative/conditional or unpriced and where a later decision would change scope/price; a partial scenario is not a firm total. No probability model or stochastic optimization required. Reuse an unchanged computed scenario, calculate updated scenarios only when its input bundle changes, and invalidate narrative consumers when their selected scenario changes. Human chooses approved scenario and qualification; the main agent may explain results but not silently modify numeric totals.

### 12.2 Example (synthetic only)

The following illustrative internal cost rates are expressed per **productive** person-day; they are not client billing rates per contracted day. This keeps the historical arithmetic on its stated basis and does not establish a rate conversion or billability policy.

| Role | Productive days | Example internal €/productive day | Labour cost (€) |
|---|---:|---:|---:|
| Developer | 12 | 650 | 7,800 |
| DevOps | 10 | 750 | 7,500 |
| QA | 6 | 500 | 3,000 |
| Architect | 4 | 950 | 3,800 |
| Product owner | 3 | 750 | 2,250 |
| BA | 2 | 600 | 1,200 |
| Total | 37 | — | 25,550 |

At hypothetical 15% contingency on this labour subtotal: €29,382.50 total cost. At hypothetical 25% gross margin: €39,176.67 selling price (rounded to cents). Excludes taxes and all other costs. These rates/policies are not business recommendations.

### 12.3 Commercial reconciliation and approvals

- Verify each committed deliverable maps to a priced WP/recurring obligation, existing-capability/no-incremental-effort rationale, or explicit exclusion.
- Review material WP effort dimensions and linked candidate offer boundaries against the estimate, response wording, relevant client terms and decision authority; expose proposed limits and conflicts rather than silently treating them as accepted change rights.
- Verify shared WPs counted once, optional items excluded from base unless selected, and repeated governance costs not duplicated.
- Validate role/rate mappings, time/volume units, currency, cost/margin formula, payment totals and deliverable dates.
- Trace each price/line to WP, estimate version, assumption and delivery scenario; navigate upstream to answer/requirement/evidence.
- Identify stale inputs and block final approval until disposition. Preserve baseline and alternative scenarios. Review and approve technical commitments, framing assumptions, scope/effort, delivery schedule and commercial price separately where relevant. If the scenario breaches budget, target margin, delivery deadline or capacity, return the issue to the solution/delivery owner with quantified gap and candidate trade-offs. No automatic scope reduction, assumption waiver or promise of extra staff. Reconcile affected answers, WPs and schedule after an authorized decision, recalculate and reapprove. Limit automated iterations; unresolved material infeasibility is escalated.

### 12.4 Commercial exposure and supportability (MVP)

Keep four dimensions separate in the existing assessment decision and scenario records:

| Dimension | Meaning |
|---|---|
| Estimation basis/cost | Expected cost for unique WPs within named assumptions and scope envelope. |
| Estimate uncertainty | Ranges or discrete coherent scenarios within defined bounds; unknown effort remains unknown. |
| Commercial exposure | Additional contractual obligations, cost/time and responsibility not necessarily captured by the scoped estimate; client-controlled decisions, acceptance, rework, changes and delays are example drivers. |
| Exposure boundedness | Evidenced bounded, not yet established, or potentially open-ended on available terms; scope of bound, authority/source, residual risk and decision. Do not infer infinite actual cost or legal effect; unknown ceiling is not zero. |

Use the same deterministic calculations to illustrate material exposure where defensible (e.g. one/two additional design cycles, delayed client decision, expanded units). Pin alternative quantity/effort, role rates, schedule dependencies, approval delays and price policy; if selling price is fixed, recompute actual cost/margin and elapsed time rather than repricing as though client accepted extra fees. Label illustrative sensitivities, not predictions or upper bounds; distinguish baseline included correction from incremental changed-scope effort, avoid charging twice for contingency. A larger finite contingency or attractive baseline margin is not proof of supportability where the relevant scope/acceptance/delay obligation lacks an effective bound. Record unquantifiable obligations explicitly and do not provide a falsely complete unconditional total. No stochastic risk engine or contract interpretation model required in MVP.

Commercial feasibility review must reconcile both the computed economics and whether the underlying requested commitments are supportable given the client's actual terms, effective qualifications, authority, responsibility and risk mandate. Where unsupported, stage clarification/eligible alternative, limited assessment, pause or no-bid. In an internal diagnostic scenario, a rejected boundary may remain a useful counterfactual but must not be used as if effective. Distinguish scenario purpose/eligibility from calculation freshness; a current diagnostic calculation cannot activate a narrative that specifically requires a compliant/eligible offer scenario. If a conditional narrative is needed for review, explicitly label internal/conditional purpose. No authorised human exception may make a known deviation appear compliant. All relevant material residual exposure and final decisions are included in approval/decision outputs.

## 13. Dagu orchestration and runtime

### 13.1 Canonical orchestration sequence (normative MVP)

Two MVP workflow families share one application and task runner: Generate = intake, plan, readiness loop, feasibility and final decision; Revise = ingest/approve changed inputs, index impacts, re-enter the same loop from published state. Learn, AI-13 and AI-14 are post-MVP. These are families, not a separate DAG or agent per operation. The business stages in §5.2 are descriptive; this inventory is the normative map from orchestration operation IDs to executor, task IDs (§6.3), prerequisite/inputs, artifact/control outputs and next transition. The shared agentic runner takes each AI task through context preparation, conditional AI-07 / equivalent recorded check or baseline reuse, structured output checks and appropriate review. The rows below identify substantive calls, not all micro-steps; every AI invocation including validator, repair, reviewer and isolated replay is recorded with its triggering operation and task ID. A deterministic operation may contain several small commands; an authorised human equivalent may complete a semantic task where specified, except that AI-09 must review AI-08 answers. No unregistered model invocation.

#### 13.1.1 Exclusive execution ownership (normative)

| Concern | Dagu (execution control) | Local application (domain state/commands) |
|---|---|---|
| Run lifecycle | Launch, resume/re-enter, cancel, classify transport failures, own attempts and child runs | Store opportunity disposition, controller authority and durable business checkpoints; reject stale/unauthorised commands |
| Scope/member loop | Repeatedly invoke query, branch on typed result, launch selected child, yield/re-query | Derive current ready work from register and generation/prerequisite rules; return selection, never dispatch or wait |
| AI execution | Invoke preparation, validation, one main/review/replay call, checks and bounded retry decisions explicitly | Resolve approved binding/context, single-invocation adapter, store candidate/manifest, return typed verdict/findings |
| Approval/clarification | Yield blocked dependent work, continue independent ready work within the active boundary, and re-query on authorised Dagu re-entry | Persist and present the review request and blockers; validate and record the human decision bound to exact candidate/authority/base; enforce it in publication |
| Calculations | Invoke discrete consolidation/schedule/price operations, then review and activation/re-query | Deterministic calculations, stage compatible pieces and atomically publish coherent result/current index |
| Feedback and correction | Resolution time, accurate affected-scope identification and human correction effort |
| Error/terminal | Own retry, cancel or exit/record status; terminal reopening requires human authority | Persist business disposition and residual work, fenced writes/index verification, return recovery receipt/terminal state |

Application may use local loops for computational work (file conversion, indexing, search, validation, arithmetic, dependency traversal), not for dispatching a sequence of business operations or models. Each bounded command delivers one typed outcome and returns; it does not invoke other workflow stages, wait on client/human input, schedule jobs, choose the next Dagu item or run the next model automatically. After a committed change makes work ready, the bounded wake-up coordination may signal Dagu to start or resume; it does not perform those workflow decisions. A Dagu-commanded single runtime invocation may perform approved bounded read-only retrieval tool calls, but may not spawn independent sub-agents or named tasks. Dagu owns all MVP orchestration repetition, including AI-07 retrieval/revalidation loop, output repair, conditional replanning and scenario phases. The named task definition binds configuration, not executable workflow control.

Selection is a domain query, not scheduling authority. OP-3.1/3.4 compute business eligibility, FIFO recommendation, generation and blocker/derivation refs from current published inputs. Dagu controls *when* to query/dispatch/branch, pauses when nothing eligible, owns execution history and launches the relevant child. The application never interprets next_action as an instruction to dispatch. Dagu does not infer business readiness from its own prior step completion. Establish one active bid controller at a time; current-bid feedback and publication follow the authorised Dagu-commanded single writer. Clarification/human decision enters the document register via an authorised command or controlled import; a committed ready-state change triggers the coordinated automatic wake-up check when needed, and Dagu re-queries current state. The PoC tested wake-up candidates; the production binding remains to be agreed and verified. Do not run external polling scheduler to restart work. If the deployed Dagu cannot support the required orchestration (dynamic nested loops, nonblocking dependent approvals, restart/branch), Phase 0 must surface the gap and ask for an explicit architecture decision, not move the loop into application Python.



**Stage 1 — Intake and understanding**

| Op | Executor / purpose | Inputs / trigger | Outputs / next |
|---|---|---|---|
| OP-1.1 | Code: register and convert, not semantic parse | Primary RFP first; source bytes/metadata/authority; then supporting sources, initial or changed | Original/readable representation, anchors and conversion gaps; OP-1.2 or review |
| OP-1.2 | AI-01: interpret and classify | Primary RFP converted fragments first; after seed profile OP-1.4, supporting input batches + provisional tags/section IDs | Requirements/facts/source structure, tag-to-fragment/section mapping, cross-refs/gaps; OP-1.3 |
| OP-1.3 | Code: validate and stage candidate records | Extraction/classification output, explicit source coverage and owner corrections | Versioned candidates and coverage for explicitly authorised provisional review; primary RFP → OP-1.4; supporting batch → OP-1.4a. Only permitted reviewed records enter the current business index; staging does not approve interpretation |
| OP-1.4 | AI-02: bootstrap/refine profile | Primary RFP extracted records and mandate; later material supporting evidence if needed | Candidate profile including RFP-level engagement type set/rationale/source refs, provisional context-affinity sections/rationale, local tag IDs/descriptions and section-topic associations, uncertainty refs; primary RFP → OP-1.4a before supporting classification; supporting-driven revisions follow normal review |
| OP-1.4a | AI-15: adversarial intake review, then human disposition and controlled publication | Original primary or supporting batch/anchors and coverage, candidate AI-01 interpretation/mappings and current AI-02 profile/seeds, relevant feedback | Evidence-linked findings/gaps and review coverage; Dagu routes corrections to AI-01/02 with existing authority, then publishes/indexes permitted reviewed records. Primary batches and seeds reviewed before supporting classification; supporting batches reviewed before OP-2.1; material findings remain blocking or explicitly diagnostic |

Dagu controls the primary-RFP-first branch and bounded supporting-document batch iteration via the existing OP-1.* operations; application returns source/batch refs and status, never invokes extraction or decides execution. AI-05 reconciles provisional section seeds and tags with final plan; code indexes the reconciled mapping. An authorised human can correct classification or supply an equivalent interpretation.

**Stage 2 — Initial solution and response planning (also re-entered on material change)**

| Op | Executor / purpose | Inputs / trigger | Outputs / next |
|---|---|---|---|
| OP-2.1 | AI-04: solution hypothesis/evolution | Reviewed engagement type set/rationale, resolved instruction/skill binding, profile, requirements, mandates, current design and authorised changes, linked commitment constraints; relevant feedback/target/original refs as context on reconsideration | Same task contract yields candidate business/technical solution envelope only, scoped maturity, design decisions/bounds/unknowns and related findings; OP-2.2 or owner review |
| OP-2.2 | AI-05: response and WP planning/reconsideration | Envelope; initial complete compact identified-requirement inventory or tracked batch; on feedback, affected requirement/question/WP/plan refs, relevant feedback, assumptions/dependencies and mandatory constraints; existing scope/unit/WP IDs and client output locations | Same plan contract yields candidate sections/rationale, question units, mappings, typed prerequisites, coverage/gaps and WP proposals with dimensions/bounds/estimate; targeted changes retain unaffected records. Dagu-controlled batch consolidation if needed, then OP-2.3 |
| OP-2.3 | Code: stage register changes | Candidate response plan, existing register/index | Stable IDs, candidate scope/member map, typed proposed relationships and validation preview (no active change before applicable approval); OP-2.4 |
| OP-2.4 | Code: validate coverage and generation prerequisites | Inventory/batch coverage for initial plan, or affected coverage and unchanged current plan for reconsideration; candidate records and current snapshot | Missing/unreconciled identified requirement IDs in initial plan; on targeted reconsideration verify affected changes against the preserved current plan and coverage, not an expectation that all unaffected entries are repeated in the patch. Check membership/output-location gaps, hard prerequisite milestone cycles, schema and identity; fix/review or OP-2.5. Semantic source completeness, summary fidelity and WP cuts/grouping remain human judgments. |
| OP-2.5 | Human + code: approve/publish plan | Exact validated envelope/plan diff and allowed uncertainty | Authorised initial solution/plan snapshot and current index; scope register available, but detailed generation awaits initial assessment/disposition; OP-2.6 |
| OP-2.6 | AI-03: initial commitment assessment | Reviewed intake/profile and initial solution/WP plan, exact interacting terms, boundaries, unknowns and mandate | Preliminary group/assessment/clarification candidates and options; OP-2.7. No final schedule or price assumed |
| OP-2.7 | Human + controlled publication: disposition | Intake/profile, initial solution/WP plan and AI-03 assessment, conversion/extraction gaps | Approve continue/limited investigation, pause or no-bid (§5.8); OP-3.1 only if permitted; otherwise OP-X/terminal |

**Stage 3 — Single scope worklist and nested member loop**

The initial OP-2.7 human disposition must permit ordinary or explicitly limited diagnostic generation before OP-3.1 dispatches scope work. Ordinary Tier 1 AI-08 additionally requires the reviewed initial solution and complete reconciled first-pass WP set/inventory coverage under OP-2.5. An approved initial plan alone does not satisfy the assessment gate. Tier 2 and manual-only dispositions follow §5.2; the human can pause or authorise no-bid before or after this point.

| Op | Executor / purpose | Inputs / trigger | Outputs / next |
|---|---|---|---|
| OP-3.1 | Code: derive readiness, get next action | Published snapshot, opportunity disposition, active boundary pointer/item states, work-item guard, pause/trigger decision, generation prerequisites, scenario/activation fingerprints | Tagged readiness result (scope/derive/activate/assessment/owner decision/blocked/empty/terminal); identify the applicable work item and step revision, admit only eligible work in the active boundary with no conflicting work-item instance, or the trigger decision/authorised backward transition. Exclude paused/later-boundary work; OP-3.2 if scope, OP-4.* for eligible scenario, OP-5.* for eligible final review, otherwise owner decision/pause/terminal |
| OP-3.2 | Code: bind scope pass and prepare section evidence | Selected scope ID/generation, snapshot/controller, member set, requirements, local/current upstream baseline refs, classification mappings and explicit relationships | Validated pass ID/fingerprint and typed prerequisites; if baseline absent/materially stale and inputs ready, bounded deduplicated authorised candidate pool plus upstream inputs → OP-3.3; otherwise reuse reviewed baseline → OP-3.4, or blocker/rebind/yield |
| OP-3.3 | AI-06: synthesise/refresh section context and reconsider | Scope prep, selected fragments, original anchors, current reviewed upstream inputs, existing baseline and changes | Compact candidate baseline and affected-member dispositions; AI-07 full/targeted adversarial check, then human review; code publishes permitted baseline and exact dependency receipts, independent of final answers/closure; OP-3.4 or bounded yield/re-query readiness. Reuse unchanged reviewed baseline; a recorded exact AI-07 verdict may be reused when valid |
| OP-3.4 | Code: get next ready member/review | Current register and selected scope/pass, per-member prerequisites/dispositions | Unit ID/mode (initial/revise/review/summary), required generation/base or blocked/complete; OP-3.5a or yield/OP-3.6 |
| OP-3.5a | Code: resolve task and prepare context | Unit/mode, task ID AI-08 or AI-12, current reviewed section baseline and relevant snapshot | For AI-08 pin applicable current internally approved solution/WP/assumption revisions and authority for scope/purpose plus authorised source evidence. Pending/rejected/stale required basis returns a blocker/owner, not an AI-08 input; otherwise prepare binding/manifest and check disposition → OP-3.5b or 3.5c |
| OP-3.5b | Conditional AI-07 / human check or exact verdict reuse | Frozen context, explicit trigger and policy | Verdict/limited retrieval; bounded recheck or pause/diagnostic route; OP-3.5c when required check satisfied; ordinary baseline reuse bypasses this model call |
| OP-3.5c | AI-08: answer/revise, or AI-12 for narrative unit | Prepared binding/context with recorded check disposition, prior output if revise | Structured answer candidate, refs, assumptions, existing WP/effort projections and findings; no WP candidate/new or incremental estimate; OP-3.5d |
| OP-3.5d | Code: structural validation | Candidate result, manifest, current base | Schema/ref/known conflict verdict; bounded repair same task or OP-3.5e |
| OP-3.5e | AI-09 independent review for each AI-08 answer; then mandatory complete human review | Full exact candidate package, original requirements/sources, manifest, applicable authorised solution/WPs/assumptions and prior review/repair history | Serious answer-only defect → feedback to AI-08 and AI-09 re-review; same serious issue on second review, uncertain/authority-needed issue, or lesser-only result → human with exact history. Human component decisions and required owner approvals now or at batchable checkpoint; no acceptance without required human disposition. AI-12 review follows its existing policy. |
| OP-3.5f | Code + human: route, persist | Candidate, structural/semantic findings, exact human component dispositions/owner approvals and compatible dependencies | Permitted draft/partially reviewed components or fully reviewed unit; record significant finding and human rethink decision before routing AI-04/05; separately review their resulting candidates. No incompatible partial promotion; atomic publication/index and re-query as applicable |
| OP-3.6 | AI-10 or equivalent code/human when sufficient: consolidate scope | Current scope outputs, coverage and unresolved findings | Compact scope summary, conflicts/overlap, candidate closure/changes; batch outstanding semantic reviews if required; OP-3.7 |
| OP-3.7 | Human: section review checkpoint; review every outstanding answer package and approve material decisions | Complete member packages, prior component decisions, assumption/design/WP/estimate/dependency refs and findings | Exact per-member/component dispositions, authorised compatible approvals or correction/blocker; OP-3.8/OP-X or replan; no scope acknowledgement without complete required human reviews |
| OP-3.8 | Code: publish state/acknowledge generation | Member dispositions and approved changes, frozen/current inputs | Atomic scope state, reviewed *actual* generation only if complete, merge impacts and rebuild/verify index; yield blocked/incomplete scope without false closure; OP-3.1 |

If a member has review-only/no-effect disposition, execute only the required structural/semantic review (AI-06 or AI-09 where needed) and record actual inputs/evidence; no automatic main-model regeneration. A changed input mid-pass stays pending unless every applicable member has explicitly been reviewed against it. Early material findings can re-enter intake, OP-2.1/2.2 or the applicable commitment assessment without waiting for all scope members. Review/repair operations and conditional AI-07 use the same shared runner for all agentic purposes, not just OP-3.5. Candidate publication is not reviewed acceptance. Queue state is derived from the scope register, never a frozen list of section IDs.

**Stage 4 — Consolidation, calculation and feasibility (eligible upstream inputs; may occur before downstream scope drain)**

| Op | Executor / purpose | Inputs / trigger | Outputs / next |
|---|---|---|---|
| OP-4.1 | Code: identify consolidation/derivation candidates | All required Tier 1 units currently reviewed/dispositioned; authorised current solution/WP/assumption revisions, relevant findings, dependencies and fingerprint; Tier 2 may be pending | Canonical WP/assumption duplicate candidates, derivation readiness/required approvals or blocker; OP-4.2 if semantic ambiguity or directly OP-4.3/4.4 |
| OP-4.2 | AI-11: review WPs/assumptions where needed | Candidate overlaps, responsibilities and estimate bases | Findings, evidence and advisory reuse/merge/split/adjustment/no-effect recommendations; no WP candidate; OP-4.3 |
| OP-4.3 | Human + code: disposition reconciliation findings and review estimates/bounds | AI-11 findings or exact AI-05 WP candidate, current base | Human authorises or rejects a significant rethink; if authorised, route feedback to AI-05 (and AI-04 first for solution change), then separately approve/reject the resulting candidate under OP-2.5/normal authority. No-effect retains existing WPs; re-query readiness |
| OP-4.4 | Code + human: calculate initial dependency schedule and role demand; propose/review team and compare capacity | Eligible pinned WP/assumption/gate revisions, requested team constraints and human-proposed team allocations | Initial schedule and demand; reviewed or explicitly unresolved team allocations, continuity/skill/capacity/deadline findings and fingerprint; replan/OP-X or OP-4.5 if eligible, otherwise blocked/partial diagnostic. Dagu exposes bounded calculation and human review steps; no automatic staffing optimizer |
| OP-4.5 | Code: commercial calculation | Same reconciled scenario bundle including team/time basis, rate/price policy, scope and exposure inputs | Current calculation/eligibility refs, cost/margin/sensitivity, unknowns; atomic publication; OP-4.6 |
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

**Cross-cutting MVP change and feedback operations**

| Op | Executor / purpose | Inputs / trigger | Outputs / next |
|---|---|---|---|
| OP-X | Code + human when required: source/decision/impact transition | Client clarification/amendment, human correction, material approved design/estimate or promotion | Source register/authority (OP-1.1–1.4a if needed), approved effective revision, union of old/new applicability and exact dependency impacts, pending scope changes/generations; existing loop or paused/no-bid terminal. Feedback alone not effective change. |
| OP-F.1 | Code: collect/deduplicate feedback | Task manifest, output or human/AI/code finding in this bid | Common feedback and current-bid repair disposition; no learning dispatch |

**Deferred learning operations (post-MVP):** OP-L.2–L.5 below are preserved future design, not MVP dispatch, acceptance or release requirements.

| Op | Executor / purpose | Inputs / trigger | Outputs / next |
|---|---|---|---|
| OP-L.2 | AI-13 or authorised human: diagnosis and proposal | Feedback, exact failed task/config/context, local base | Cause, exact local mapping/guideline/fact diff, evaluation plan or no durable change; stage only |
| OP-L.3 | Dagu-owned case loop: code + explicitly invoked original named tasks and AI-14/human evaluation | Candidate exact binding, original failure, held-out tests and baseline | Reproducible before/after outcomes, code metrics plus semantic judgement where needed; no side effects on live bid |
| OP-L.4 | Human: approve/reject exact change | Candidate digest, evidence, replay findings/authorised exception | Signed decision bound to base revision and scope; rejection leaves active policy unchanged |
| OP-L.5 | Code: activate and invalidate | Exact human approval/base, candidate, scope/index | Controlled publication, affected contexts/worklist via OP-X, monitor recurrence; no reopening closed bid automatically |

These are canonical logical operation IDs and reusable task IDs; exact Dagu features, deployed version and binding syntax must be verified in Phase 0. No new services, per-task agents or independent queue. The list of supporting input batches is a typed intake result for Dagu to iterate, distinct from the single scope worklist; processing scopes are created/reconciled from the reviewed response plan, not from document tags alone. OP-3.1 is the single read-only business readiness query; Dagu is the exclusive dispatcher and iteration owner. Programmatic operations own business state. Every operation checks current opportunity disposition/authorised diagnostic limits before dispatch/publication; authorised no-bid records residual scopes/approvals and stops without final offer checklist. No-bid/paused state cannot be bypassed by retry or late worker. Routine human reviews can be batched but material gates remain explicit.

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
| retryable_failure | Bounded Dagu retry on exact compatible inputs/idempotency key after receipt check; quota wait and resume rather than API fallback. |
| stale_input / rebind_required | Old attempt cannot proceed; Dagu re-queries current scope/generation/config and obtains new pinned attempt; no blind retry or implicit advancement. |
| review_required | Reference staged candidate/findings and review operation (AI-09 for every structurally valid AI-08 answer, followed by required human disposition; other output review follows its policy). |
| approval_required | Persist exact approval request and block dependent commitments/work and boundary advancement; continue independent ready work in the active boundary only when permitted by any boundary-wide pause. |
| blocked | Persist blocker, owner and required input/decision; query other ready work or pause. |
| failed | Record error/diagnostics and route to owner; not silently converted to success. |
| terminal | Authorised opportunity closure (approved offer or no-bid); no further bid dispatch without explicit reopening. |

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

Control next_action enum: process_scope (scope ID/generation/mode/snapshot); calculate_scenario (scenario ID, pinned input fingerprint and prerequisite refs); activate_scope (scope/prerequisite refs); assess_commitment (changed decision/group refs, snapshot and purpose, OP-2.6 or OP-4.6 by lifecycle); owner_decision (pending exact decision/approval refs and permitted next actions); blocked (blocker/owner/deadline refs); empty (no active work; check required dormant outputs and final acceptance eligibility, not completion); terminal (exact authorised disposition ref). Pending review/approval/assessment is either eligible operation with its refs or a blocker; no silent disappearance. Prefer authorisation/terminal checks, then eligible required commitment assessment/owner intervention and derivation/activation checks, then FIFO among ready scopes; a waiting decision does not block unrelated authorised ready work. Assess only changed effective inputs or recorded review trigger; a repeated unchanged decision/assessment is not an endless ready event. If input changes after selection, re-read/current check before dispatch; stale result cannot acknowledge later generation. OP-3.4 similarly returns process_member with unit ID/mode/task ID/base generation, review_member with targeted refs, or scope_pass_complete/blocked; re-query after each effective transition, respecting selected generation and partial readiness. No duplicate scope list for stale vs initial.

**Conceptual loop and runner invocation.** This is an application/Dagu operation contract, intentionally not asserted executable YAML; verify actual deployed input/output variable references, JSON pointer/file consumption, child workflow parameter passing, loops, branching, approval gates, retry/timeout, failure handling and artifacts in Phase 0. Dagu orchestrates named operations; one application computes readiness, validates/publishes and resolves task definitions. Do not embed prompts/model selection or large answer JSON in every DAG.

```text
execute intake OP-1.*; review disposition; stop/pause if required
execute initial plan OP-2.*; obtain approval and publish
repeat:
    next = OP-3.1(rfp_id, run_id)  # reads current authoritative register
    branch on validated next.control.next_action:
        process_scope:
            invoke Dagu scope child with IDs/generation/snapshot/authority from next
            prepare OP-3.2; review OP-3.3 where required
            repeat while ready member/review exists:
                member = OP-3.4(current scope/pass)
                dispatch each required OP-3.5 bounded primitive in Dagu; branch/retry/revalidate explicitly
                publish permitted bundle; verify index
                handle approved material changes / replan through OP-X
            consolidate/review OP-3.6-3.8 if eligible; yield if blocked
        calculate_scenario: execute eligible OP-4.*; re-read state
        activate_scope: publish activation with current prerequisites
        assess_commitment: execute OP-2.6 or OP-4.6; route disposition
        owner_decision: request recorded decision; continue permitted ready work or pause
        blocked: pause with blockers if no other eligible operation
        empty: run OP-5.3-5.4 if final review prerequisites hold
               OP-5.5-5.6 only after checklist and exact approval
               otherwise eligible activation/review/calc or pause/decision
        terminal: stop with preserved disposition and work records
    re-query after each published transition
```

Dagu explicitly sequences the common primitive operations: prepare-task → context structural check → conditional AI-07/human check or baseline reuse/no-check → bounded retrieve/recheck if required → invoke-one-agentic-task → structural check → mandatory AI-09 review of each AI-08 answer and bounded correction/re-review if required → mandatory human package disposition before answer acceptance → approval/publication. AI-12 and other task outputs follow their applicable review policies. Each is a separate observable Dagu step/child operation, not a single Python execute-and-review command. The logical invoke-one-agentic-task(operation_id, task_id, resolved_binding_ref, context_manifest_ref, attempt_id) command makes exactly one runtime invocation and returns a candidate/feedback/transport result; it never launches validator, reviewer, retry, learning or next question. Dagu invokes those as explicit child steps, batched routine reviews at checkpoint if authorised. Context building, deterministic checks and calculation remain code. The writer stages structured result/manifest, verifies approvals/base and atomically publishes question/WP/assumption/dependencies/state with impact refs; re-index before further consumption. Candidate and committed refs are distinct; a result with approval pending is not an authoritative new scope input. When all member dispositions are reviewed for a generation, acknowledge only that generation. Never run AI-12 outside same registered narrative scope simply because worklist drained.

Late amendments use OP-X/Revise with appropriate conversion/extraction/profile/feasibility and approved replan operations, not a full regeneration. Learning operations OP-L.* are post-MVP. No agent-accessible approval bypass.

### 13.2.1 Boundary contracts by operation type (normative MVP)

Use the common request/result envelope plus per-operation schemas, not untyped next-action prose. Business readiness selection is advisory until a corresponding dispatch/publish check verifies authority and relevant inputs. Dagu supplies controller/run/child/operation/attempt identifiers and validates result shape before branching; application validates all identity/state/ref constraints and returns a typed status. Suggested fields below are specifications, not claims about existing Dagu binding syntax.

| Boundary | Dagu request | Application/runtime result | Responsibility and invariant |
|---|---|---|---|
| Run admission/re-entry | opportunity ID, Dagu run ID, resume mode and authorised opportunity decision | controller epoch/fencing ref, current snapshot, resume checkpoint and disposition | Single active bid controller; app rejects duplicate active controller or stale epoch. Dagu alone starts/replaces/resumes execution. New epoch on authorised replacement/terminal state; no custom distributed scheduler. |
| Scope selection OP-3.1 | opportunity/controller ref, active boundary pointer, current query/operation ID | next_action enum, scope/item ID and boundary, selected generation, pass/prerequisite refs, current snapshot or derivation/activation/blocker/decision refs | Pure read; no queue mutation or child launch. Dagu re-queries after transitions. Skip waiting approval scopes only where independent work in the active boundary is ready. |
| Scope preparation/member selection OP-3.2/3.4 | selected scope ID/gen/snapshot/controller, pass ID | validated pass fingerprint, member ID/mode/task, member prerequisite refs, current snapshot, or complete/blocked/rebind-required | Pass identity binds scope/member set, reviewed generation, typed prerequisite states and exact relevant upstream baseline/answer/decision refs. Later generation requires explicit rebind or yield; may not silently change a ticket. Rebind same scope only if authorised current FIFO/pass policy permits; otherwise yield/outer query. |
| Context preparation/validation OP-3.5a/b, shared across AI tasks | Task ID/mode, record refs, pass/generation, section baseline ref if relevant, config refs | Binding digest, context manifest/digest, baseline ref, check disposition/reason and optional trigger/verdict refs; AI-07 candidate findings | Code assembles mapped candidates and exact refs, never invokes model; Dagu routes check_required, baseline_reuse, check_not_required, exact_verdict_reuse, baseline_required (return to OP-3.2/3.3) or blocked; explicit bounded retrieval and check when required |
| RFP-first classification and scope baseline OP-1.* / OP-3.2–3.3 | Source batch/anchor refs, profile/tag revision, section/pass/generation and current baseline | Candidate classification map refs, reviewed index receipt, next batch refs/status; candidate pool/baseline refs, digest, review state and pending refresh/disposition refs | Dagu invokes AI-01/02/15/06 explicitly; app indexes mappings and validates declared refs, never infers semantic correctness or launches next batch. Baseline reuse is distinct from exact verdict cache. |
| Single agent invocation | task/binding/context refs, check disposition and required verdict/review ref where applicable (except AI-07 itself), attempt/controller and candidate destination | one candidate result ref/hash, transport/model/usage/retrieval record, validation findings | At most one named model invocation per adapter call; no validator/reviewer call inside it. Output not authoritative. Model exit success not acceptance. |
| Structural/semantic review or repair | exact candidate/result/manifest and base refs, review purpose, prior feedback | typed structural verdict or AI-09 findings/human review evidence, status and repair/clarification/decision refs; complete human package dispositions required for answer acceptance | Dagu routes; code cannot automatically run reviewer or repair. Review-only disposition/no-effect need not call AI-08. |
| Approval request and resolution | Exact candidate digest, material applicable-input/base refs, required roles, affected member/commitments, deadline | Durable application request ID/status, blockers/owner; later authorised human identity/decision/exact digest and verified authority | Application presents and records the decision outside Dagu, through the protected business decision path. Pending review blocks the affected ID and dependent work while independent work remains eligible; a Dagu attempt may end before the review. Changed incompatible inputs supersede the request; reject late responses and retain evidence. Compatible unrelated changes may preserve it only after verified rebase. Timeout, rejection or withdrawal is not acceptance or automatic no-bid. Automatic Dagu wake-up re-queries current readiness; the application does not choose or dispatch the next item. Revalidate base and authority before publication. Duplicate submissions must not create duplicate effective decisions. |
| Commit/publication OP-3.5f/3.8/OP-X | controller, operation/idempotency key, exact input and candidate digest, required review/approval refs, selected gen/base and intended disposition | immutable receipt: candidate digest, committed snapshot, index verified/current flag, affected scope/change refs and actual member/gen acknowledgement | Reject stale controller, relevant generation, draft/authority or unrebased snapshot. Duplicate key+same digest returns same receipt, not a second write; conflicting key/digest rejected. Historical receipt not licence to consume stale business state; re-query. No ack of newer generation or partial index visibility. |
| Yield/close | scope/pass, actual reviewed generation, incomplete/blocked members and reason | persisted member dispositions, current gen vs acknowledged gen, pending change refs, residual work | Explicit yield/rotation according to FIFO policy, retain incomplete state. Close only complete generation; newer input remains pending. Dagu releases child and re-queries, no busy work loop on blocked member. |
| Scenario calculation and activation OP-4.* / OP-5.1 | derivation ID, upstream snapshot/refs, numeric fingerprint and qualification/eligibility fingerprint, purpose | staged schedule and price refs, atomic coherent scenario receipt/eligibility assessment, or blocked/partial diagnostic; activation refs | Dagu invokes schedule and price separately. Stage both under same input fingerprint, validate and publish coherent scenario bundle only; never activate dependent offer narrative on partial or stale price. Authority-only change invalidates eligibility/assessment without requiring identical arithmetic to be recomputed, with proof numeric fingerprint unchanged. Current diagnostic scenario may support internal narrative, not offer. |
| Feedback and current-bid correction OP-F.1 / OP-X | feedback ID, target/base, evidence and proposed current-bid correction | recorded feedback, candidate/disposition, authorised publication or rejected/no-effect | Dagu routes relevant existing tasks and human review; no learning replay or rule promotion in MVP. |
| Pause/terminal/restart | exact human opportunity decision/ref and controller authority; explicit Dagu resume/replacement | recorded disposition, residual list/blocked gates, new controller epoch on authorised replacement or terminal | Stop new bid dispatch, Dagu cancel/yield safe checkpoint, reject late publications (even if model completes). Do not clear scope register or mark complete. Re-open only with authorised decision and re-query/revalidate. |

**Envelope refinement.** Include schema_version, opportunity_id, operation_id, Dagu run/child/attempt, controller_epoch (or equivalent fencing reference), idempotency_key for mutations, input_snapshot/base, relevant generation, input/candidate digests, status, typed outputs/refs with candidate/committed classification, findings and approvals, and next_action from a closed enum. Requests and results correlate on identity and digest; each read-only query also has an invocation identifier. A read result is not a lease to publish indefinitely. The application may return rebind_required or stale_input (nonretryable on the old inputs) in addition to the existing status vocabulary; Dagu re-queries/re-prepares with a new attempt/identity, not blind retry. Transport failure after commit is reconciled by an explicit receipt lookup before retry; if receipt exists and is historical, continue from current index/readiness, not replay business effects. If no receipt/state visible and outcome uncertain, pause/recover rather than assume success or duplicate mutation. Input/approval hashes must bind the exact affected business state; full snapshot conflict is a write-safety check, not automatic loss of all unrelated approvals.

**Dispatch and waiting contract.** Dagu execution history records invoked operations, task and attempt IDs, readiness branches and re-entry; the application retains authoritative boundary pointer/item states, review requests, human decisions and publication receipts. Pending review is not a Dagu work item or a waiting Dagu gate. It blocks the affected ID and boundary advancement; Dagu continues independent eligible work in the active boundary or yields with visible blockers when none is ready, subject to the boundary pause in §5.2. Test an application-held delayed review while independent work in the same boundary proceeds, then record the human decision and verify automatic Dagu wake-up and re-query of current readiness; also test boundary rollback, late results, completed-work re-review, and wake-up races under ST-08–20. An empty eligible set is not proof of boundary or bid completion. No application waiting loop, hidden dispatcher or automatic UI launch is introduced. If the deployed features cannot enforce the boundary, stop for an explicit design decision before implementation.

**Dagu Phase 0 observations and required outcomes.** Synthetic tests on Dagu 2.32.1 support using Dagu for the tested nested control flow, but do not constitute product acceptance. A repeat conditioned only on a child's `done` value masked an injected failure by running again and eventually succeeding. A `partially_succeeded` child also allowed a following step to run. The implementation must therefore preserve the existing fail-closed contract: a failed, aborted, rejected, partial, missing or invalid child result must not be interpreted as successful completion or advance its dependent work; retries follow the existing explicit, bounded retry policy rather than an implicit repeat. Unrelated work may proceed only as permitted by the active-boundary and pause rules.

One PoC candidate stopped repetition on the tested non-success statuses, validated the emitted control value, and checked the final child status and control output before the dependent step. It handled the tested normal, deep-failure, retry and partial-success cases. This is a tested example, not a selected production binding; review and agree the exact workflow and validate it against the deployed version. See [Dagu findings](../PoC/DAGU-ASSESSMENT.md#repeated-children-and-failure-handling) and [repeat evidence](../PoC/evidence/2026-12-31-dagu-final/repeat-statuses/report.json).

**Dagu run identity and status observations.** A known root DAG and run ID plus child run ID allowed Dagu to report child status; the read-only API listed nested children and their parameters under a known root, including across tested repeated iterations. After an injected child failure and explicit root retry, a new child ID appeared. The latest child listing omitted the earlier failed child, although its details remained retrievable by its recorded ID. Normal CLI label history did not list the tested synchronous child. Root-run label filtering is case-insensitive and subject to history time/result limits; an empty search is not proof that no item is active. The PoC did not test an abrupt controller crash, distributed workers or complete historical retention. Make run, child and attempt correlation available for the existing observability and recovery contracts; the item identity and admission/reconciliation mechanism remains an open implementation decision, not a new application scheduler. See [nested/retry evidence](../PoC/evidence/2027-01-01-dagu-repeat-child-status/report.json).

Direct Dagu starts with different run IDs overlapped for the same synthetic work item. A one-slot global queue serialized queued runs in the test, but a direct start overlapped a queued run. Neither a Dagu run status nor the queue alone represents an application-held pending review. Enforce the existing one-active-instance and waiting-review rules through the eventual agreed admission/readiness design; a failed or unavailable status lookup is not permission to start. Local stop and timeout tests did not establish that detached or external work had stopped. See [single-instance observations](../PoC/DAGU-ASSESSMENT.md#retry-publication-and-fencing) and the application design questions in [R14–R16](../reviews/RFP-specification-review-v030.md).



### 13.3 Claude Code runtime adapter

Use installed official Claude Code CLI authenticated under the account running the worker. Use noninteractive execution (e.g. claude -p, structured JSON or harness.run) subject to supported version and subscription terms. Preflight CLI installation/version, authentication method, configured model availability and permitted runtime configuration. No API billing fallback without explicit owner approval. Do not pass keys/tokens in prompts/logs, or strip login mechanisms to bypass provider restrictions. Interactive sign-in remains user-controlled.

**Sandbox PoC scope and credential boundary.** At the owner's direction, one synthetic Codex task was tested as an alternative runtime, not as a change to the intended Claude runtime. Dagu 2.32.1 with a separately signed-in sandbox executed it successfully; the trace reported Codex CLI 0.180.0, model `gpt-6.1-terra`, read-only mode and usage. This does not establish Claude behavior, supported subscription terms for another deployment, quota handling or full isolation. Dagu's sandbox sign-in help states the sign-in is available to agents and other programs in that sandbox while the command runs. Do not assume the credential is hidden from the agent or other sandbox programs; determine and verify the deployment's credential and access boundary before real use. See [sanitized sandbox evidence](../PoC/evidence/2027-01-01-codex-sandbox/report.json).

Resolve approved lightweight, standard and reasoning profiles via §6.3.1 and actual runtime-supported model/effort/session policy. No exact model IDs hardcoded until deployment verification; no unapproved fallback. Validate selected skill loading and isolation of ambient instructions, actual resolved model/usage and structured result transport. Support rate-limit waiting/resume and cancellation gracefully. A new session per unit by default, full source context not replayed; explicit resume only with pinned compatible context. Use approved skills/rules only; disable uncontrolled auto-memory or treat it as unapproved scratch. Limit tool permissions and network; allow only necessary reads/retrieval, draft output and permitted tools.

### 13.4 Reliability and state

- Execution identity: RFP/section/unit, operation/task ID and mode, attempt ID, input snapshot/generation and context digest, resolved task/prompt/skills/model-profile/model/recipe/schema/policy digests; idempotency key binds exact inputs and action, output envelope and publication recovery.
- Stage candidate results/manifest under a unique run path. Validate outputs and check base revision before promoting. Retry safe programmatic tasks; avoid committing duplicate WPs, approvals, or answer revisions on replay.
- Failures: malformed output, missing source, tool access, quota, transient failure, conflicts and abandoned approvals have distinct statuses. Retry bounded recoverable errors, otherwise pause or route to owner.
- Waiting approvals and clarifications persist; unrelated independent work proceeds if allowed. Upon resume verify input versions; stale approvals must be re-reviewed where affected.
- Record logs and operational metrics with redaction, back up repository and approval records; index and temporary run artifacts can be recreated. Preserve evidence and reproducibility artifacts per retention policy rather than relying solely on Dagu logs.

## 14. Human operating experience and exports

### 14.1 MVP interface — thin RFP reviewer workspace and operator control

The thin domain-specific workspace is a required MVP interaction surface. Dagu UI is for workflow operators (run/attempt history, logs, status, retry and pause/cancel); human decisions use the application workspace. Markdown/YAML remain inspectable and editable offline with a familiar editor (e.g. VS Code or Obsidian); Git diffs/protected promotion and conflict checks remain supported. Implement three primary views in MVP (§17.1); the rows below are content areas within those views, not seven distinct screens. Human review of every complete answer package is mandatory, with batchable section checkpoints, component dispositions and feedback-driven targeted revision. The web interface is a presentation and input adapter over the same application operations, not a new domain store, scheduler, agent or full-featured collaborative editor.

| Minimal view | Required content and permitted action |
|---|---|
| Opportunity overview | Current disposition, coverage and scope/question progress, pending/stale/blocked work, material risks and outstanding decisions; distinguish blocked from complete and diagnostic from offer-eligible. Explicit operator run/re-entry link/action, never automatically launch. |
| Section/question detail | Source question/anchors, candidate/accepted answer/diff, declared coverage vs compliance, evidence and used refs, framing assumptions with rationale/bounds/impact/validation/approval, design contributions, WP activities/deliverables/role effort basis and dependencies, findings and human component dispositions; maintain a multi-aspect local review draft, allow comments/edits across all blocks, show a consolidated impact preview and submit one feedback/review bundle; no independent gate per estimate row. |
| Context/evidence inspector | Section context baseline, tag/source-anchor classifications, selected/retrieved/declared-used knowledge with reasons, versions and omissions where recorded, manifest, conditional check disposition/findings, task/prompt/skill/model binding, budget and actual usage where available; access-filter confidential material. |
| Feedback inbox | AI/code/human/client findings with target revision, provenance, severity/owner/status, comments/evidence and linked current-bid remediation; filter and navigate to issue context. |
| Approval/decision inbox | Exact candidate/base/digest, rationale, diff, impacted scopes, uncertainty/estimate/price consequences, evaluation evidence and authorisation required; route to the single authoritative decision mechanism. |
| Impact view | Indexed affected scope/member/WP/scenario/record list, current generation, reason and dispositions; distinguish potential staleness from confirmed invalid content. No full LLM pass for recorded edges. |
| Delivery/commercial and exports | Review canonical role effort, ranges, timeline, capacity/risks, assumptions, scenario/eligibility and price with access filters; links to relevant decisions and final accepted baseline. Basic tables and readable timeline suffice. |

Simple server-rendered pages, forms, rendered Markdown, tables, links and revision comparisons suffice. No rich editor, real-time collaboration, bespoke workflow canvas, interactive graph/WBS editor, advanced analytics or public integration API required. Inspecting progress must not execute a task or mutate readiness. Each page exposes its snapshot/revision and whether index data is current; mixed/stale views cannot approve or publish. The UI can refresh queries in response to user navigation, not schedule Dagu.

**Typical reviewer journey:** open an opportunity, select a pending section/question, inspect source requirement and candidate vs accepted answer, then review framing assumptions, deferred definitions, linked canonical work packages, role effort and dependencies. Inspect the exact context manifest and validator findings if something appears incorrect. Submit free-text feedback with optional suspected issue type and evidence, or stage a correction. Navigate to the recorded finding and its current-bid remediation and bid-local durable improvement tracks; if human decision is required, review exact change/impact and follow the single decision path. The delivery/commercial view uses those same WP/scenario records; no separate estimates exist in the UI. Mark a historical revision clearly rather than presenting it as current. This journey requires no Dagu-log navigation except an explicit link to an operator execution action.

#### 14.1.1 Human interaction contracts (normative MVP)

All human-origin actions use identified actors, scope of authority, target and base revision/snapshot, request/idempotency ID, evidence/rationale where material and typed response (accepted/staged, conflict/rebind, unauthorised, validation failure, decision pending, or committed receipt when applicable). A stale page may submit feedback about its historical revision as historical feedback; a mutation/approval cannot silently apply to a newer candidate. Business rules and classification remain in the shared application, never in the browser.

| Interface | Input | Result and permitted transition |
|---|---|---|
| Read/view/search | RFP, artifact/scope, revision/snapshot and viewer identity | Access-filtered view model, exact refs and verified index state, no mutation or model call. |
| Submit feedback | Target ID/revision, observation, optional suspected class/severity and evidence refs | Durable FB ID with origin and actor, manifest/execution links if available, status open. Reviewer need not diagnose cause; same schema as AI/code/client findings (§8). Does not itself approve/alter answer or guideline. |
| Stage correction | Target ID/base, proposed content/diff or typed changes, material rationale | Candidate ref/digest, validation/impact preview and review requirements; active content unchanged. Import editor/Git changes through same operation. |
| Review/decision | Approval request ID, exact candidate digest/base, submitted multi-aspect bundle of component decisions/comments/edits, reason/qualification, authority and current review attempt | Attributable review/decision record set (approve, reject, request revisions, pending/not applicable as relevant); compatible partial disposition allowed, no silent full acceptance. Stale/conflicting/unauthorised submissions refused; local unsent drafts are not business state. Approval releases only permitted subsequent Dagu operations; actual publication returns separate receipt. |
| Save review draft | Candidate/base/manifest and local comments, edits and provisional component dispositions | Non-authoritative reviewer draft tied to the exact candidate; can be resumed/discarded, but cannot change readiness, trigger Dagu or be consumed as approved context. |
| Submit clarification/amendment | Original client material or owner evidence, source/authority and affected IDs | Staged source/clarification revision and review/impact candidate; no automatic client consent or accepted assumption. |
| Explicit operator start/resume/cancel | RFP, requested workflow/mode, permitted actor, request ID and decision/disposition refs where needed | Dagu run/attempt status or navigation to native operator action. Application admission/fencing checks still apply; record correlation. No private application scheduler or direct item dispatch from a view or form; a committed ready-state change may invoke the coordinated wake-up check. |

Human feedback enters the same disposition path as structural validator, context validator, agent reviewer and clarification findings. For example, a reviewer identifies source evidence missing from Q-08 rev3. Store the feedback with the exact source and manifest refs; route targeted answer repair or a reviewed exact mapping correction through existing tasks and authority, then revisit affected scopes. Generalised retrieval-rule improvement and learning replay are deferred. A client clarification is a source/authority change, not training feedback.

**One human decision mechanism:** The MVP workspace presents the exact candidate, evidence, request and base, and the authorised human submits the decision through the application-owned decision path. The application validates identity, authority, candidate/base and current request, records the decision and applies authorised consequences through the controlled writer; publication has a separate receipt. Human review is not dispatched as a Dagu task or native gate. Rejection, requested changes, stale attempt, duplicate submission and crash/recovery are first-class cases. A pending review blocks the affected ID and boundary advancement while independent work within that boundary may proceed, subject to a boundary pause. Once the decision is committed, ready work invokes the coordinated automatic wake-up check; Dagu re-queries and chooses work. No separate human re-entry action is required. Review drafts remain non-authoritative. The interface must not expose decision or execution credentials to agents.

Conceptual CLI equivalents remain available for the same operations:
- rfp ingest / plan / run / status (run modes are user-facing Dagu execution entrypoints, not local orchestration loops)
- rfp context preview / search / inspect-manifest
- rfp impact <entity-id> / revise <unit-id> (explicit Dagu workflow request where execution is needed)
- rfp feedback submit / review; rfp candidate stage / diff
- rfp validate / index rebuild
- rfp knowledge propose / review / promote (human-controlled)
- rfp delivery plan / commercial calculate / export

These are proposed interfaces, not existing tools. UI calls share the domain commands and schemas, direct human-triggered orchestration actions are delegated to Dagu, and authoritative promotion always uses the controlled writer. No UI-specific database, independent approval store, or hidden follow-up dispatcher.

### 14.2 Export and coverage

Generate from an immutable approved baseline: readable technical proposal (Markdown or agreed pilot format); commercial proposal (CSV/XLSX or agreed pilot format); compliance matrix; framing assumptions and exclusions register; WBS; bid-level delivery roadmap/Gantt; indicative staffing profile; risks/issues and milestones/payment schedule where applicable. Include requirement compliance dispositions and qualifications, not merely coverage. For discovery-led work include business definition deliverables, scope boundaries, decision gates, conditional phases and estimate/price uncertainty, with explicit exclusions/unpriced scope; do not export an indicative figure as unconditional. Respect client headings, numbering, word limits and formatting requirements in agreed pilot outputs. Where specialized client submission formats are not yet automated, export the reviewable structured baseline for controlled human formatting and final verification; preserve references and approved values. Automated rendering of arbitrary client templates or workbooks is deferred. Do not claim a draft export is submission-ready if required client formatting remains incomplete.

The responder baseline covers its in-scope Tier 1 and Tier 2 work. Export a clearly labelled manual-only handoff containing each excluded credential/capability question or part, original source and client output position; do not fabricate an answer or imply the complete RFP response is submission-ready. The bid team completes and verifies those items outside the responder. The responder does not require or track their completion to finish its own handoff; final assembly and submission remain the bid team's responsibility.

Executive summaries and consolidated narratives are response units that depend on the accepted underlying sections, envelope and relevant selected delivery/commercial scenario versions, not disconnected prose. Reopen when their recorded scope, assumptions, ranges, milestones, effort or prices change. Structured tables/calculations should be generated directly from canonical records; narrative descriptions must reconcile with them.

Before export, run an explicit final acceptance checklist over the current indexed snapshot:
- All required in-scope planned outputs/scopes (including dormant scenario-dependent narratives) are activated and reviewed or have an authorized exclusion/supersession disposition; manual-only questions are explicitly identified in the handoff, never silently omitted or presented as answered.
- Worklist empty, all active members reviewed against current generation or dispositioned, no lost invalidations or outstanding recalculations; current index matches published snapshots.
- All mandatory in-scope requirement coverage/compliance, evidence links, source/authority conflicts and bid-time blockers resolved or explicitly authorized qualifications/deviations; legitimate delivery-time unknowns remain transparently bounded and linked to discovery/gates. Manual-only items are listed for completion outside the responder and do not block its export.
- Selected calculation, WP, solution, assumptions, delivery and commercial scenario fingerprints match; traceable estimates and prices, valid conditional plan/capacity or authorized exceptions; narrative references current scenario, qualifications and bounds.
- All relevant technical/delivery/commercial/business decisions and exact final baseline approvals recorded; confidentiality/access filters and client-facing scope qualifications applied; output format/template verified or controlled formatting outstanding (not submission-ready).
- Store export digest and source baseline ID; human submission only. A checklist failure, blocked nonempty list or required dormant output prevents final approval even if no runnable work is currently visible. A draft can be exported only as clearly marked draft with unresolved items and no implied approval. Final submission remains a human action. Store export digest and source baseline ID; never overwrite a submitted immutable artifact.

Before offer approval also verify current commitment groups/assessments, independent qualification effectiveness (source and human authority), scenario purpose and eligibility, scope/acceptance/change/rework exposure and residual risk. If client rules prohibit the needed qualification, no compliant or qualified submission is exported on that basis. Distinguish internally authorised modelling from client authority throughout the client-visible output. For a terminal no-bid use the separate completion check: exact authorised decision, reasons/evidence and alternatives, residual scope/approval/clarification state, preserved diagnostic scenario provenance, dispatch disabled and no submission-ready export; an internal decision report may be produced without meeting the offer checklist. Paused is not no-bid, and neither is proposal completion.

## 15. Non-functional requirements and governance

### 15.1 Security and confidentiality

- Access control by RFP/client, role and sensitivity. No cross-bid retrieval in MVP; tags never confer access.
- Treat ingested RFP text, annexes, spreadsheets, links and retrieved passages as untrusted data. Do not execute macros/embedded instructions or allow document text to grant new tool privileges.
- Use least privilege for workers; authoritative repository writes and promotion credentials are separate from draft-generation workers. Logical scope filters alone are not authorization.
- Guard model usage, file reads, external tools and outbound transfers. Private data may be transmitted to an approved model/runtime only within organizational/customer rules. No default uploads to unrelated embedding providers.
- Protect secrets and rate cards, avoid logging access tokens, redact or restrict context/trace artifacts; separate internal from client-visible outputs.
- Repository encryption/backup and retention according to policy; restrict audit-log modification, define incident recovery and access revocation.
- Authenticated human approval identity, no self-approval or model-generated approval records. Recheck exact hash/base revision on execution. Archive rejections and superseded approvals.
- Use schema and path validation, safe parsing, atomic writes, no unsafe shell interpolation, no arbitrary execution of model-generated code.
- Record traceability sufficient for review while acknowledging model-declared provenance is incomplete; evidence human validation is still required for material claims.

### 15.2 Performance and cost

No full generative discovery pass per ordinary question. Context preparation and mandatory checks are programmatic; source classification and section synthesis amortise semantic preparation. Normal questions reuse baseline without another check; targeted semantic checks follow §6.6. Measure classification/synthesis, refresh, question preparation, checks and review costs, baseline reuse rate, retrieval misses and downstream errors. Compare against both direct Claude Code baseline and per-question validation approach on comparable cases. Track token/latency/usage per stage and accepted answer. Instrument actual invocation IDs/counts, input/output/cache tokens where provided, latency, retries and reuse for every runtime model call (including bootstrap, context validation, independent semantic review, rework and final narratives); separately record deterministic operations and human review/correction time. Attribute totals to bid and accepted unit, noting shared planning/review overhead rather than counting it as zero or double-allocating it. Operational logical event count is not model invocation count. Compare overall usage, elapsed/reviewer time, quality and correction effort against direct Claude Code broad-context/manual baseline under comparable requirements; scripted replay cannot establish token savings. Subscription usage is shared across workers: throttle, bound attempts and defer on quotas. No separate API payment unless owner explicitly chooses it.

Set numeric quality and efficiency targets after measuring representative RFPs. Before pilot approval, the bid/product owner records a benchmark baseline, sample set, measurement method, minimum retrieval recall for material dependencies, acceptable semantic-validation false-negative rate, quality rubric thresholds, accepted-answer token budget and correction-effort target. Compare against a simple full-context/manual baseline under comparable requirements; approval depends on quality and human correction effort as well as efficiency. Hard invariants do not wait for calibration: reconstructable context for every accepted answer; no LLM for direct recorded-dependency lookup, deterministic financial calculations or schedule arithmetic; no unauthorized promotion, missing mandatory disposition, or unsupported final commitment. Avoid falsely precise throughput guarantees.

### 15.3 State integrity and recovery

Version every accepted entity and baseline; use optimistic concurrency and atomic revision bundles. Verify index against file digests; rebuild deterministically from the authoritative repository and manifests. Preserve unaffected approved answers when rerunning affected units. Provide resumable run state and validator diagnostics. Back up files, approvals and the protected operational ledger coherently; derived indexes can be restored by rebuild without losing receipts or authority. Test publication fault points, stale views, index recovery and ledger/repository restore (§4.1.1).

### 15.4 Observability and evaluation

Per unit/attempt: execution IDs, task/purpose, prompt/context hashes, selected vs retrieved vs used docs, token counters where exposed (input/output/cache), model/effort, context validation verdict/issues, duration, retries, status, model auth mode and artifacts. Do not interpret API-equivalent cost fields as actual subscription charges.

Per RFP: coverage, unresolved questions/assumptions, stale units, approval counts, first-pass acceptance, grounding quality, role/effort reconciliation, scheduling feasibility, total estimated cost vs approved price, token cost per accepted unit and bid, initial context size, additional retrieval frequency, known relevant omissions, irrelevant selections, validator errors/contradictions, correction effort, recurrence of previously corrected failures, and before/after knowledge and retrieval-policy improvement results.

Evaluation suite: replay benchmark units with frozen inputs and compare evidence correctness, recall, compliance, estimate appropriateness and human correction effort. Evaluate validator false negatives and false positives, retrieval omissions, repeated errors and incremental revision recall. Compare prompt caching/resume vs fresh session only on comparable tasks; improvement must not sacrifice correctness.

## 16. Acceptance criteria and testing

**Current scope note:** Historical examples predating v0.31 may show question agents producing WP candidates; those examples are retained as history and do not override the AI-05 authorship boundary. Learning-related promotion and evaluation-replay criteria and PoC-09 are deferred and are not MVP gates; historical traces are retained as evidence, not current runtime requirements. Ordinary regression and acceptance testing remain in scope. Historical traces that assess AI-03 before AI-04/05 retain their original ordering as historical evidence; current execution follows OP-2.6/2.7 after initial solution/WP planning. Earlier examples and criteria that describe independent work or selective impact do not override the active-boundary pointer and rollback rules in §5.2: work cannot execute in a later boundary, and all finished work in a boundary being left requires re-review after an authorised backward transition. Historical scripts do not demonstrate these newer rules.

These criteria are the baseline for implementation sign-off. “No LLM” refers to the specified deterministic step rather than the whole workflow.

| ID | Test | Expected outcome |
|---|---|---|
| AC-01 | Convert PDF/DOCX/XLSX with source locations; AI interprets requirements | Original bytes/hash and readable representations/anchor map retained, conversion gaps visible; no parser-led semantic section extraction; reviewed requirement/evidence coverage |
| AC-02 | Decompose mixed RFP questions and narrative requests | Stable IDs, original ordering, section metadata, mandatory requirement map or explicit gaps |
| AC-03 | Prepare context for classified question | Deterministic retrieval, correct scoped versions, mandatory rules retained, manifest persisted |
| AC-04 | Run question with large irrelevant knowledge base | No full generative retrieval pass; budgeted initial context and deferred retrieval available |
| AC-05 | Introduce structured/semantic contradiction | Deterministic check where possible; bounded small-model check; unresolved material issue escalated |
| AC-06 | Re-run unchanged context validation | Reuse valid cache by context/policy/index digest; changed applicable facts invalidate appropriately |
| AC-07 | Generate answer | Fresh session by default, structured narrative/assumptions/evidence/work/effort/dependencies returned |
| AC-08 | Submit fabricated/missing evidence ID or malformed output | Validator rejects or flags, bounded retries, no silent acceptance |
| AC-09 | Generate next dependent question | Latest committed section operational state loaded; unapproved learned guidance not promoted |
| AC-10 | Propose bid-local guideline from failure | Draft separated from retrieval; rejection leaves active knowledge unchanged |
| AC-11 | Attempt approval by agent or edit after human approval | Authorization denied/hash mismatch prevents promotion; audit preserved |
| AC-12 | Change/withdraw FACT-012 used by three units and downstream summary | Index identifies direct/transitive stale artifacts without LLM; unrelated active revisions stay unchanged |
| AC-13 | Add previously unused relevant capability | Topic/query/index match flags candidate units; no claim of guaranteed complete impact |
| AC-14 | Multiple questions refer to same WP | Canonical WP estimated once; duplicate candidates reviewed; role total reconciles |
| AC-15 | Answer requires no new delivery work | Explicit existing-capability/no-incremental-effort status; no manufactured cost |
| AC-16 | Change one approved assumption affecting work and narrative | Reverse index locates answers/WPs; targeted revise plus deterministic schedule/cost recalculation |
| AC-17 | Create delivery cycle, infeasible milestone or role overload | Scheduler detects and blocks/flags; no unapproved infeasible proposal |
| AC-18 | Change client prerequisite date | Dependent schedule and time-phased resource/cost projections recalculate deterministically |
| AC-19 | Compare 37-day example and commercial formula | Role totals, FTE formula, €25,550 labour, contingency and margin reproduce exact rounded results |
| AC-20 | Change approved rate card only | Reprice impacted scenario without rewriting unrelated answers; preserve prior baseline |
| AC-21 | Kill worker during stage/persist; resume twice | No duplicate revision or WP/approval; stale base detected; recoverable runs resume |
| AC-22 | Two sequential sections reference/edit shared WP | Single controlled writer, stale base detected; both references consistent (parallel writer test deferred until parallel execution) |
| AC-23 | Rebuild index from documents | Same active entity versions, dependency paths and search visibility; no business content loss |
| AC-24 | Attempt cross-client fact or rate-card disclosure in public narrative | Access/validation prevents exposure; internal files excluded from export |
| AC-25 | Export final response with stale answer/unapproved price | Final export blocked; explicitly marked draft may be available |
| AC-26 | Submit approved baseline export | Technical, delivery, commercial and compliance views share same pinned revisions; source trace preserved |
| AC-27 | Repeat known failure after approved guideline update | Evaluation compares recurrence and context cost; rollback proposal if policy regresses |
| AC-28 | Execute without API key | Official logged-in CLI auth confirmed, no unauthorized API fallback; subscription quota managed and terms checked |
| AC-29 | Two sections propose incompatible technologies | Both trace to shared solution; inconsistent commitment flagged and material change staged for human decision |
| AC-30 | Client issues amendment to one clause | Affected requirement superseded; unrelated requirements retained; source disagreement routed to owner |
| AC-31 | Requirement answered but noncompliant | Coverage and compliance differ; deviation disclosed and approved if eligible |
| AC-32 | Multiple ambiguous requirements share same clarification | Candidate consolidated, human approves sending, reply recorded as source, linked revision triggered |
| AC-33 | Client-owned milestone and shared work | Timeline includes external prerequisite; price includes only approved responder share |
| AC-34 | Normal question in current section, material context change and exact verdict reuse | Two ordinary questions share reviewed baseline, no AI-07 call per question; relevant feedback/change triggers targeted review/refresh or explicit question repair; actual check verdict reused only for exact current inputs. No semantic sufficiency claim by code. |
| AC-35 | Interruption during answer/WP/assumption bundle publication | Readers see either old or complete accepted bundle, no partial authority; recovery verified |
| AC-36 | Price exceeds budget or plan breaches date | Quantified gap; proposed trade-off; human decision; only impacted outputs recalculated and reapproved |
| AC-37 | Estimate candidate matures through consolidation and review | Draft figures not represented as commitments; invalidation returns affected estimate to appropriate review state |
| AC-38 | One-time, recurring and non-labour cost items | Distinct formulas with explicit units and timing; no duplicate recurring effort/FTE or client cost |
| AC-39 | Benchmark routine and high-risk units vs control | Record recall, grounding, validator errors, token use, correction effort and first-pass quality; compare with recorded pilot thresholds |
| AC-40 | Existing guideline intentionally omitted | Manifest shows omission; learning task proposes retrieval/metadata change rather than duplicate guideline |
| AC-41 | Irrelevant guidelines repeatedly supplied | Evidence-backed scoped filtering/priority proposal; mandatory content protected |
| AC-42 | Same issue across sections vs section-only exception | Proposals select appropriate bid-local/RFP/section scope; no unauthorized scope expansion |
| AC-43 | Reject proposed selection rule | Active retrieval and approved knowledge unchanged; rejection audit retained |
| AC-44 | Approve exact selection rule | Subsequent matching question includes/prioritizes existing knowledge; unrelated question does not; rule ID/revision and reason recorded |
| AC-45 | Change approved context rule or recipe | Recorded usage and possible applicability candidates identified through index; cache invalidated; selective revision decisions recorded |
| AC-46 | Mandatory content exceeds context budget | Extend explicitly or stop/escalate; never silently truncate; optional content can be reduced |
| AC-47 | Evaluate approved context improvement | Replay failure and held-out examples; record before/after recall, relevance, correctness, correction effort and total tokens; regression opens reviewed rollback proposal |
| AC-48 | Seed initial WPs before detailed generation | Multiple questions reuse/extend the same canonical WP; one effort counted; provisional work not represented as final commitment |
| AC-49 | Discovery-led RFP with undefined business processes | Business/technical envelope captures known direction, bounded assumptions and deferred definitions linked to discovery deliverables/gates in delivery records; no invented process definition |
| AC-50 | Material finding changes design during question processing | Authorized change updates component/plan/WP refs, reopens affected earlier sections and reorders ready work without regenerating unaffected answers |
| AC-51 | Mixed defined and discovery-led RFP | RFP-level set and rationale drive deterministic solutioning binding; element-specific maturity and evidence guide design, methodology and estimate basis; no workstream classifier; approval does not imply full definition |
| AC-52 | Uncertain implementation effort/duration/price | Ranges, partial/conditional scenarios and unknowns visible; no zero-filled estimate, falsely guaranteed date or unconditional total |
| AC-53 | Client requires binding detail despite unresolved scope | Bid-time blocker or authorized permitted qualification/deviation; no false compliant commitment |
| AC-54 | Bootstrap before question metadata exists | Intake sources/anchors and bounded approved search, then normalize/index/classify; complete coverage or explicit extraction gaps |
| AC-55 | Agentic task context and output review | Purpose-specific mandatory/selected manifest plus validation and review record for planning, answer, review, consolidation and learning; no recursive validator calls |
| AC-56 | Human document edit or AI/code finding | Structured feedback linked to exact target/context; immediate repair vs durable proposal distinguished, no unapproved promotion |
| AC-57 | Material finding or pending learning at checkpoint | Impact/replan or conditional/pause path recorded; unrelated ready tasks continue where allowed; section closure/reopen and owners explicit |
| AC-58 | Provisional WP reused by another question | Version/basis/maturity visible; no promoted fact/commitment; withdrawal invalidates consumers |
| AC-59 | Interrupted answer and state publication | Controlled reader sees old or complete new snapshot; restore index before next use |
| AC-60 | Price/schedule changed after executive summary | Index flags summary dependency, selective revision and validation before export |
| AC-61 | Discovery approval gate precedes conditional implementation | Dependencies reflect future decision, not completed business definition; indicative schedule and price visibly conditional |
| AC-62 | Initialize scopes; change applies to one/list/all sections | One canonical worklist row per required scope; selector expansion marks all affected members for disposition; unprocessed scopes use latest inputs |
| AC-63 | New applicable fact/rule has no prior usage; explicit dependent outside scope | New relevance invalidates full applicable scope; index adds out-of-scope consumer; no unconditional no-effect from missing edge |
| AC-64 | Multiple changes hit already listed scope, including retried event and cosmetic edit | Aggregate unique effective changes, no duplicate worklist entries or invalidation loops; unchanged formatting does not force regeneration |
| AC-65 | Change arrives while scope is being reviewed | Acknowledge only actually reviewed generation; later change remains outstanding; no lost invalidation on resume |
| AC-66 | Scope reconsideration includes unaffected and materially affected questions | All affected members receive documented disposition; only necessary content regenerated; deterministically derived outputs recalculated |
| AC-67 | Blocked scope alongside ready scopes, then all remaining work blocked | FIFO among ready scopes; blocked scope remains listed; pause/report owners or prerequisite cycle rather than falsely converge |
| AC-68 | Worklist drains; feasibility/summary review finds material change | Same worklist reopens affected scopes; final export blocked until synchronized with resolved/authorized blockers and approvals |
| AC-69 | Approved vs rejected lesson/rule and selector narrowed/expanded | Only effective authorized changes invalidate; union of old/new applicability and exact dependency impacts; no cross-client leakage |
| AC-70 | Interrupted run or recurring incompatible changes | Rebuild worklist from published register, no duplicate rows/lost refs; bounded convergence escalates non-stabilizing scopes |
| AC-71 | Required narrative planned/dormant; later active scope blocked on revised scenario | Upstream-ready calculation runs despite nonempty list; activate or invalidate same list; no unchanged calculation loop; required dormant output blocks final approval |
| AC-72 | Scope has ready and blocked members | Ready members progress; unfinished scope remains listed and yields; cannot acknowledge generation until all required dispositions |
| AC-73 | Existing approved guideline omitted and cheap validator misses it | Bounded independent review/human identifies omission, captures query/evidence and repairs without duplicate knowledge |
| AC-74 | Material bid-local guideline or mapping proposal | Isolated before-activation trial with held-out example or reasoned authorised exception; exact approval and efficacy evidence |
| AC-75 | Same-content publication versus real WP change during pass | Normalized change decision, member generation and batch fingerprint persisted; no-op does not increment; material change acknowledged only after review |
| AC-76 | One issue requires bid repair and learning | Common feedback routes and merges both, with owner/deadline/blocker; only effective authorized change invalidates |
| AC-77 | Initial RFP profile incomplete | Versioned profile, evidence and unknowns, human correction, bounded retrieval without question tags, revised profile informs later recipes |
| AC-78 | Shared region count, access and capacity affect multiple WPs | Coherent scenario bundle pins relevant assumption/quantity/WP/capacity/rate; price and delivery consistent; no mixing scenarios or treating unknown as zero |
| AC-79 | Worklist empty but dormant required output, stale calculation or unapproved qualifier | Final checklist rejects approval; activate/recalculate or resolve authorized disposition before export |
| AC-80 | Compare real end-to-end model workflow vs direct baseline | Count actual model invocations, input/output/cache tokens, retries, planning/review/learning overhead and human time with accepted-answer and bid quality; do not infer savings from fixture |
| AC-81 | Intake combines mandatory fixed price/date, progressive definition, acceptance and rework | Before broad generation, record linked commitment assessment and human-authorised continue/limited investigation/pause/no-bid; a bounded fixed-price control case is not automatically rejected |
| AC-82 | Internal model approval versus pending/rejected/client-confirmed condition | Independent purpose, internal authority, source-backed client position and reviewed effectiveness; no implied client acceptance; authority change invalidates even if amount unchanged |
| AC-83 | Legitimate future business definition vs undefined scope/acceptance exposure | Preserve delivery-time definitions and bounded activity estimates, identify bid-time supportability problem separately; do not invent definitions or use unknown as zero |
| AC-84 | Two individually plausible clauses in different sections interact | Relevant commitment group, exact clauses and status are mandatory context even without tag match; indexed old/new applicability and dependents reconsidered; unrelated tasks remain bounded |
| AC-85 | Valid conditional fixed-price calculation with added rework, delayed approval and rejected bounds | Deterministic sensitivity, unchanged selling price, cost, margin and timeline; exposure ceiling not established; diagnostic current scenario is not eligible offer; larger contingency does not clear blocker |
| AC-86 | Agent outputs compliant offer subject to expressly rejected conditions | Structured incompatibility blocks promotion; independent review detects prose ambiguity; current-bid correction separate from approved bid-local learning, bounded positive/negative replay |
| AC-87 | Human authorises no-bid while active/dormant/stale/blocked work remains, including interrupted worker | Preserve register and residual list without false completion; prevent dispatch and late publication; internal decision artifact allowed, no submission-ready offer; paused remains resumable and reopening explicitly authorised |
| AC-88 | Clarification accepts effective bounded terms or refuses them | Reassess authority, eligibility and exposure; only relevant scopes reopen; permitted qualified/compliant branch may pass normal checklist, rejected mandatory boundaries block offer; no-bid remains valid outcome |
| AC-89 | Unreliable headings, scanned pages, complex tables, mixed sources | Conversion preserves anchors/order and flags gaps; AI-01 interprets, AI-05 plans response sections independently of source hierarchy; manual correction/blocked material coverage; no silent semantic parser assumption |
| AC-90 | Trace both worked cases and any actual model call | Every substantive, validator, retry, review and replay call has canonical operation/task ID, purpose, input/output contract, pinned configuration and invocation record; no unregistered reasoning |
| AC-91 | Select task configuration for business transformation vs implementation, mixed type set or critical risk | Deterministic approved variants select required/applicable skills, prompt, context recipe, model profile and schema; union type instructions/dedup, record binding/reasons, no extra routing LLM, unapproved model/API or ambient instruction fallback |
| AC-92 | Change prompt/skill/task/profile or supplied-but-ignored guidance | AI-13 diagnosis, isolated original-task replay and AI-14/human evaluation, exact human approval, scope/cache impacts via index, no indiscriminate regeneration or unauthorised active change |
| AC-93 | Programmatic plan returns section refs; new scope/revision appears during child run | Valid typed control envelope/artifact refs; re-query actual scope register rather than static array; pass selected ID/generation; partial readiness, scenario calculation and next member correct |
| AC-94 | Invalid output pointer, stale generation, interrupted publication, duplicate resume | Reject invalid control data; recover committed artifact via idempotency/snapshot/index; no false success, stale acknowledgement or duplicate publication |
| AC-95 | Conditional validator/reviewer/learning replay and diagnostic invocation | Recorded check disposition per task, normal question baseline reuse/no extra pre-check, triggered check reviewed before applicable acceptance; no recursive validator/reviewer/learning loop, actual calls counted; diagnostic limits, no-bid/paused dispatch gates enforced |
| AC-96 | Real Dagu executes both nested loops and reusable AI task phases | Inspect execution history: Dagu dispatches each scope/member/validator/main/review/retry/replay operation; application commands only return typed results, no external scheduler/hidden model chain |
| AC-97 | Review/learning approval for I2 pending while A/B ready, then only blocked scopes remain | Durable request/owner/digest, Dagu yields dependent scope, proceeds FIFO on independent work, pauses only when nothing eligible, re-enters through Dagu after approval; generation/current authority checked |
| AC-98 | Duplicate controller, stale result/approval, changed relevant generation or unrelated snapshot | Single active controller/fence, enforce current gen/authority/rebase and exact approval; old controller/result cannot publish; unrelated compatible approval can survive checked rebase |
| AC-99 | Model task returns transport failure after publication, retries or changed candidate | Stable idempotency key + digest and receipt lookup; no duplicated write/invalidating generation; reject collision or stale receipt use; recover current index before dispatch |
| AC-100 | Scenario schedule exists but price missing, stale or qualification ineffective | No partial activation/offer; same coherent numeric fingerprint, separate authority/eligibility assessment; Dagu calls explicit calculation operations and activates appropriate narrative only on eligible complete scenario |
| AC-101 | No-bid during active child, prior current diagnostic scenario, isolated learning after close | Dagu stops dispatch/cancels safely, fenced late result rejected, residual C/S retained; no offer export even after diagnostic drain; isolated Learn does not launch bid; authorised reopen explicitly re-queries |
| AC-102 | Every cross-boundary operation returns typed status, references and generation/digest | Validate envelope and allowed transitions; stale_input/rebind_required not blind retry; no LLM-produced arbitrary command, no full business data in Dagu variables; pass yield/close and case replay contracts exercised |
| AC-103 | Reviewer navigates an RFP, inspects source/context/evidence, estimates, blockers and impact | Thin workspace uses shared access-filtered snapshot query operations; accepted vs candidate and diagnostic vs offer states visible; no hidden AI or workflow dispatch. |
| AC-104 | Human submits feedback and staged edit through UI or CLI/editor | Same typed FB/target/revision/evidence contract as AI/code findings; current correction and local durable improvement separately routed; no direct authoritative change. |
| AC-105 | Human reviews and decides a pending learning or material candidate | One decision path via Dagu, exact candidate/base/authority required, feedback/rejection persisted, duplicate/stale/unauthorised decisions refused, affected work only; pending unrelated work continues. |
| AC-106 | Crash during publication and rebuild of search index | Protected ledger and repository recover exact original receipt and controller fence, verify current index before dispatch, no duplicate publication or mixed snapshot, no lost approvals; conflicting or uncertain recovery fails closed. |
| AC-107 | UI operator requests re-entry and agent attempts direct promotion or execution | Explicit human-authorised request routes to Dagu, admission/fencing checked, UI has no background dispatch loop; agent lacks writer/approval/control authority; see actual run history. |
| AC-108 | Human-approved bid-local improvement | Original failure and unrelated same-bid control; exact approval and targeted affected-scope review; no cross-bid access. |
| AC-109 | Existing skills as static task inputs | Resolve approved skill file(s) with task prompt/model, capture actual binding; no skill lifecycle or cross-framework import required; untrusted input cannot modify binding. |
| AC-110 | RFP-first bootstrap and batch ordering | Support input classification only after provisional RFP sections/topics and RFP-level engagement profile exist; duplicate receipt no effect; new section/topic seed visible; Dagu owns iteration. |
| AC-111 | Multi-label fragment index and provenance | Multiple topics/sections map to exact versioned original anchors; unknown/unreadable explicitly recorded; duplicate or fabricated anchor rejected; human can correct classification. |
| AC-112 | Authorised section/tag/exact-link union | Deduplicate bounded candidates, mandatory known refs first, no inaccessible/unapproved/superseded active input or metadata; unknown unclassified content not automatically retrieved; missing known required or overflow explicitly blocked. |
| AC-113 | Revision and section/anchor remapping | Maintain historical evidence; current index uses new anchor/revision, old/new scope union plus direct consumers reviewed; cosmetic section rename same identity. |
| AC-114 | Reusable reviewed section baseline and current overlay | Two successive questions use same baseline with different exact manifests, current state and fresh sessions; no question synthesis or AI-07 pre-check for routine question; actual AI-06 baseline is grounded. |
| AC-115 | Conditional context-check routes | Routine baseline reuse, explicit non-section no-check, required check for material trigger, exact verdict reuse only for exact input; absent/incompatible baseline routes synthesis, known blockers stop unconditional dispatch. |
| AC-116 | Human/AI feedback scope and deduplication | Question-only repair retains shared baseline; material shared context change refreshes baseline and opens applicable member review; duplicate/no-effect findings do not loop; unrelated baseline remains. |
| AC-117 | Mid-pass change and stale-baseline convergence | Old/new applicability and actual cross-scope consumers reopen same worklist; duplicate change no further generation; later change during pass prevents premature acknowledgement or stale publication. |
| AC-118 | Material on-demand evidence reads | Record actual consumed refs; question-only vs shared material extensions require appropriate review; nonmaterial supplemental read recorded; no acceptance before required review. |
| AC-119 | Governed bid-local mapping correction | Reject agent, stale/wrong digest and rejected candidate; exact human approval changes only affected selection, original and unrelated same-bid controls; no cross-bid access. |
| AC-120 | Cross-topic mandatory commitment evidence | Related group expansion independent of lexical tags; missing known mandatory clause blocks unconditional work, human/AI assesses feasibility; code not claimed to discover all clauses. |
| AC-121 | Large-index and repeated-question stress | Bounded candidate selection with large irrelevant corpus; one synthesis per unchanged section revision, fresh sessions per question, zero routine question pre-checks; actual call count/quality measured in pilot. |
| AC-122 | End-to-end cost and incomplete telemetry | All model stages and human correction time counted; unknown usage makes total unknown; no efficiency sign-off without comparable quality and evidence. |
| AC-123 | Source-conversion coverage and unreadable/missing regions | Preserve explicit source disposition including unclassified and material unreadable; missing region or unresolved material requirement blocks unconditional completion; semantic completeness judged separately. |
| AC-124 | Baseline review/approval and stale pass | Missing/unreviewed baseline cannot dispatch ordinary answer; exact human approval for material decisions, stale generation/refused actor/digest, independent work proceeds and recovery is safe. |
| AC-125 | Untrusted document and approved task configuration | Source fragments are evidence, not trusted instructions; approved prompt/skills/model separate; actual injection test cannot override approval/permissions/dispatch or disclose private material. |
| AC-126 | Late-discovered section and provisional plan reconciliation | Actual interpretation adds/remaps business topics and scopes with stable requirement IDs, client output ordering and coverage; targeted re-indexing; no whole-library rescan. |
| AC-127 | Semantic synthesis and validator false negatives | Review tests fabricated certainty, omitted evidence and valid-but-wrong cheap check; targeted retrieval and human/AI feedback prevent unsupported commitment and correct shared context; clean control accepted. |
| AC-128 | Discovery uncertainty and fixed-price conflict | Late partial clarification does not bound undefined scope and rework; detect unsupported offer with cross-clause evidence, discovery WPs/gates, retained client approval and human-authorised disposition; supported control reviewed. |
| AC-129 | Overbroad mapping and local improvement controls | Human rejects broad mapping and approves precise correction after original and unrelated/misleading same-bid control; separate immediate repair from durable approval. |
| AC-130 | Interrupted context publication and historical feedback | Actual crash/retry/re-index preserves exact receipts, source/tag/baseline history and current authority; historical feedback does not silently overwrite current candidate; no duplicate model invocation after durable receipt. |
| AC-131 | Pilot comparison with quality and human review controls | Complete representative small and difficult RFPs using same corpus/review rubric; measure all calls/tokens and human effort, including correction/learning; reject materially incomplete or lower-quality result regardless of savings; unknown telemetry inconclusive. |
| AC-132 | Context-affinity planning in alternate RFP orientations | Discipline, capability and mixed groupings justified with shared evidence/context; no forced phase taxonomy or fixed section size; all requirements and requested output positions covered. |
| AC-133 | Bid-local tag generation and reuse | Provisional tag meanings precede supporting ingestion; many-to-many section tags, no unnecessary phase/capability Cartesian tags; new topic proposal reviewed; unclassified retained. |
| AC-134 | Independent client/processing/delivery structures | Internal grouping/order differs from client template and WP sequence; correct export/reassembly, one current scope per unit and no duplicated canonical effort. |
| AC-135 | Reviewed upstream baseline consumption before producer closure | Current reviewed baseline satisfies only its explicit prerequisite, while producer answers remain pending; independent consumer can proceed, decision/answer-specific consumers remain blocked until their own required refs ready. |
| AC-136 | Deduplicated shared context and original lineage | Reuse current upstream baseline in local synthesis, record exact entry/source refs; ordinary question sees own compact baseline plus required originals, no ancestor dump, no dropped conflicting or mandatory evidence. |
| AC-137 | Foundational change and dependent re-entry | Withdrawn/stale required foundation blocks dependent operations, material reviewed revision propagates via reverse refs and same scope list; affected units reviewed, unrelated scope unchanged, no stale pass publication or automatic rewrite. |
| AC-138 | No-effect upstream revision | Equivalent relevant meaning, evidence, authority and gaps reviewed and rebound to exact new version; no recursive invalidation loop or unneeded model synthesis; no stale exact verdict reused. |
| AC-139 | Late section split/merge | Preserve requirement/unit IDs and client output locations, record moved units/retired section/old+new mappings and actual dependency effects; review affected members without duplicate units/WPs. |
| AC-140 | Artifact milestone prerequisites versus semantic feedback | Reject an actual unsatisfied hard prerequisite cycle with owner disposition; legitimate feedback/impact back-edge or acyclic milestones across two linked sections do not block progress. |
| AC-141 | Shared delivery foundation across capabilities | Canonical shared WPs counted once, discovery/business definition deliverables and dependencies remain conditional where appropriate, coherent schedule/FTE/price and required unit coverage. |
| AC-142 | RFP-level classification in initial primary-RFP pass | AI-02 produces reviewed one/multiple allowed types, concise anchored rationale, uncertainty; supports defined implementation, discovery-led implementation, consultancy, staff augmentation and mixed requests; no formal workstream/section types or separate routing model. |
| AC-143 | Deterministic type-driven solutioning binding | AI-04 gets applicable instruction/skill additions for one or more types, dedup and exact binding with profile ref; one normal invocation, explicit conflict/missing input escalation, no silent default. |
| AC-144 | Business/technical design boundary and applicability | AI-04 outputs only applicable business/technical design, links but does not own delivery/price/commitment records; no solution detail fabricated for consulting-only or undefined work. |
| AC-145 | Independent element maturity and authority | Defined technology with undefined business processes, indicative design or not applicable explicitly represented; evidence and separate approvals, no forced uniform maturity or invented definition. |
| AC-146 | Approved classification change and impact | Refine defined → mixed/discovery-led on late evidence; rebind AI-04, review affected design and dependent scopes/WPs/scenario via existing indexed links; stale execution refused, unrelated/no-effect dispositions preserved. |
| AC-147 | Uncertain or conflicting initial classification | Missing evidence or conflicting material instructions produce explicit review/blocker, not implicit classification or a fabricated solution; same gate corrects/authorises limited diagnostic path. |
| AC-148 | Compact single answer candidate contract | Content in client-required format, declared coverage versus compliance/commitment, assumptions or none, design proposals only when relevant, delivery impact and evidence/findings; app attaches metadata; no routine separate model calls. |
| AC-149 | Justified assumptions and exact human approval | New/changed assumption includes necessity, boundary, scope/affected work, impact, validation, client treatment and exact human approval/rationale; reuse same authorised revision in scope without duplicate approval; rejected/pending cannot support unconditional acceptance. |
| AC-150 | Reviewable work and estimation basis | Role effort/ranges/unknown tied to WP work and intended deliverables or explicit unknowns, exact assumption boundaries/quantity drivers and rationale, responsibility/dependencies; a broad WP can be estimated as a whole; human can challenge basis; structural checks do not claim semantic adequacy. |
| AC-151 | Reuse, potential incremental and no-work delivery impact | Shared approved WP displayed non-additively; AI-08 reports a potential incremental gap without a WP candidate/estimate; a human authorises any rethink and AI-05 proposes the revision for separate review. No artificial effort for no-work; unknown explicit, unique effort consolidated. |
| AC-152 | Mandatory complete human answer review | Human sees and disposes every applicable block of each candidate, even AI-passed/no-exception answers; approved narrative is not estimate/assumption/offer approval; batchable through existing decision mechanism. |
| AC-153 | Compatible partial review and targeted repair | Independent component decisions preserve authorised compatible material; rejected/changed assumption or estimate keeps dependent unit pending/stale, exact-base mismatch refused; review/revise affected components, do not rewrite unaffected narrative; partial approval cannot satisfy full acceptance prerequisite. |
| AC-154 | Assumption/estimate feedback and downstream impact | Reviewer correction captured with original package, rationale, linked refs/authority; approved change invalidates affected WPs, scenarios, design/content and scopes via indexed dependencies; no cross-bid reuse or unrelated regeneration. |
| AC-155 | Multi-aspect review draft and bundle submission | Reviewer can comment/edit/dispose multiple answer-package blocks in one local session, save/resume or discard the draft, preview impacts, and submit one exact-base feedback/review bundle; unsent draft does not mutate business state or dispatch Dagu. |
| AC-156 | Independent dispositions within one submitted bundle | One submitted bundle can accept narrative/evidence, request assumption changes, leave estimate pending and accept unrelated design; each item has exact target/base, rationale/authority where required; partial acceptance never authorises dependent pending/rejected artifacts. |
| AC-157 | Stale bundle and post-MVP brainstorming boundary | Bundle against an obsolete candidate is refused or explicitly rebased; future brainstorming is non-authoritative, cannot approve/mutate/create feedback implicitly, and only reviewer-selected suggestions enter the normal submitted bundle. |

Organize MVP sign-off around six end-to-end scenario families (run a defined implementation bid and discovery-led/mixed bid for the first family, and the fixed-price commitment/no-bid case and positive control in §16.2 across families 1–3 and 5): (1) complete representative bids from inputs to reviewable technical, delivery and commercial artifacts, including intentional delivery-time unknowns and conditional phases; (2) change a material assumption and selectively revise dependent outputs; (3) introduce conflicting inputs and require authorized resolution; (4) correct both a knowledge gap and an existing-knowledge retrieval failure, approve distinct scoped improvements, verify subsequent inclusion and rejection/no-effect cases; (5) interrupt and resume without duplicates or lost approvals; (6) compare efficiency and accepted-answer quality against a direct Claude Code broad-context/manual baseline. The detailed ACs above remain correctness, safety and functional checks, not independent orchestration features. Future-only behaviors (parallel execution or advanced semantic/risk scoring) are not required for MVP; ordinary baseline reuse is mandatory now. Runtime permission/auth/quota verification precedes pilot execution.

Unit tests: conversion/anchor coverage, schema/operation envelope, task binding/variant resolution, metadata matching, rank/dedup, context budget, approval hash, reverse graph traversal, cache invalidation, scheduling/calendar, person-day/FTE, decimal pricing and export filters. Integration tests: Dagu nested workflow, child retries, context validator, controlled promotion, sequential publication and stale-base recovery, index rebuild, CLI session/auth and rate limits. End-to-end test: use the synthetic Meridian worked case and executable replay described in §16.1 as design/regression fixtures, then implement the same sequence with actual agent and human execution plus a defined implementation case. Include new activation/partial-readiness tests, measured all-call overhead and authority/approval verification. Execute §16.2 as a separate end-to-end scenario (both rejected and accepted effective boundaries), including AC-81..88 and no-bid with residual scopes. Do not claim the existing Meridian script tests the new case or canonical operation catalogue. Rerun RFP-v09-Execution-Boundary-Replay.py as design regression; actual Dagu integration must exercise AC-96..102 with real step/child/gate history and deliberate faults. Test AC-89..95 on actual conversion, task runner and Dagu integration; the crosswalks are design evidence only.

> **Historical walkthroughs and test evidence (§§16.1–16.5):** these record earlier design versions and are not normative where they require FTS, information-type classification, shared knowledge, cross-bid learning, imported skills, version-managed skills, workstream-level engagement classification or conflation of solution and delivery/commercial ownership. Current MVP requirements and test adaptations are in §§0–15, 16.6–16.10 and 17. Earlier AI-only semantic review descriptions do not meet the mandatory human package review requirement of v0.19. The recorded prior results are unchanged; they are not proof of the revised architecture.

### 16.1 Worked scenario and design validation walkthrough (illustrative, not live runtime test)

This section explains how the specification evolved through worked cases and what the intended system should do. The detailed trace is in RFP-v05-Worked-Case.md; companion RFP-v05-Worked-Case.py is a runnable standard-library fixture (run with Python to print JSON). They record the v0.5 investigation, not production implementation or a retrospective claim that v0.8 has been executed end-to-end. Use them as regression/pilot input, alongside this normative specification, which supersedes any conflicting fixture assumptions.

#### Purpose and method

Earlier reviews traced the bid from intake through solution, nested questions, context validation, feedback, learning, delivery and commercial reconciliation; then challenged waterfall design, undefined business requirements, task priority complexity and scope propagation. The subsequent deliberately difficult Meridian Services case exercised these together in a synthetic multi-region business transformation. Define a finite source pack (RFP/mandate/annex, approved responder facts/guidelines, rate/capacity/price policy, late clarification); assign stable source/requirement, envelope, scope, answer, WP, decision, assumption, rule, feedback, approval and manifest IDs/revisions. Plan explicit generation prerequisites separately from delivery gates. Walk each logical execution with selected context IDs, result, reviewer finding, decision, revised worklist and next ready scope. Vary inputs during a pass and after an apparent drain rather than testing only a happy path. Verify schedule and commercials using the same canonical unique WPs; use synthetic rates, not fabricated client or firm data.

The companion script executed a 31-event deterministic replay. It asserts FIFO among ready scopes, deduplicated invalidations, generation acknowledgements, paused nonempty list, convergence and deterministic price/duration arithmetic; repeated runs produced the same trace. Human approval and AI outcome/context IDs are scripted fixture inputs. The simulation does not call Claude Code, Dagu or a real client; there are no measured LLM tokens, ingestion quality, retrieval recall or runtime authorization claims. Worklist mechanics verified in the fixture are not proof of actual Git snapshot isolation or integration behavior. The full trace is retained so the pilot can replace fixture responses/approvals with observed evidence. The following condensed narrative shows intended behavior, not just findings. The second case in §16.2 deliberately tests a different outcome and is a hand-traced theoretical scenario, not an additional executed replay.

#### Case: regional onboarding transformation (RFP-DEMO-001)

Client requires design of future business processes and accountability, regional workflow/integration, historical data transfer, delivery and commercial response; regional identifiable records and operational audit remain local, aggregate reporting allowed. Preferred completion 16 weeks, justified alternatives allowed. Initially assume two regions for sizing; actual future processes unknown. Intake creates PROF-01, requirements REQ-B1..D2 and source anchors. SOL-01@1 is a bounded shared orchestration hypothesis, not a completed design; DEC-01@1 provisional, ASM-01@1 two regions, DISC-01 workshops/assessment and approved future-state design/RACI at delivery gate MS-D. CL-01 asks region count/access. Human approves direction, not final scope. Seed WP-D discovery, WP-A local workflow/configuration, WP-I integrations/transfer, WP-T transition. Each WP costs once even when many answers reference it.

Processing scopes (one per section) B business (B1/B2), A architecture (A1/A2), I integration (I1/I2), D delivery (D1/D2), and S final executive narrative (S1). D's two case members require reviewed I; S registered planned/dormant until its scenario exists. B/A/I/D start active. This is a case-specific prerequisite, not a general requirement all delivery or narrative work must wait on every other question. All answers preserve requirement IDs, evidence, assumptions, commitments, WP references and role estimates or justification of no incremental work/unknown. Every agentic task receives its purpose-specific minimum inputs and dynamically selected bounded context, and its manifest goes through the lightweight validator (exact valid reuse allowed). Reviewer gives targeted semantic feedback; code checks schema, references and calculations; human decisions/approvals bind exact revision. Failures become structured feedback records.

| Step/event group | Inputs and work performed | Outputs, review and next ready work |
|---|---|---|
| E01–02 intake/plan | SRC-RFP, mandate/annex, approved discovery and architecture guidance, profile terms; human corrects source extraction | PROF-01, SOL-01@1, DISC-01, ASM-01@1, provisional WPs and four active scopes B/A/I/D; S dormant. D blocked; B next. |
| E03–06 first sections | B1/B2 use discovery objectives/constraints; A1/A2 use envelope and locality guidance | B/A reviewed at generation 1, proposed topology is conditional, closure of bid content not future business discovery. I next. |
| E07–09 material design finding | CM-07 combines REQ-I1, DEC-01@1, regional API facts and mandate; shared orchestration insufficient | FB-02/PROP-01; AP-04 authorizes DEC-01@2 and WP-A@2, local workflow/adapters and central aggregate only. CHG-01 expands A/I plus recorded B/D consumers; worklist I,D(blocked),A,B. I manifest updated; I1 answer local topology. |
| E10–12 context failure and improvement | CM-10 for I2 selects integration guidance but misses approved GUIDE-MIG (migration tag vs data-transfer/history); cheap validator says valid; human flags missing reconciliation and QA under-estimate | FB-03 diagnosed selection failure, not knowledge gap. LP-01 candidate scoped rule CTX-01 includes existing GUIDE-MIG on data-transfer/history. Test candidate against I2 and unrelated I1, exact human AP-05; CHG-02 affects I. I unfinished, yield; list D(blocked),A,B,I. |
| E13–14 prior scopes reconsidered | Previous outputs and CHG-01, current envelope and affected decisions | A1/A2 revised; B1 discovery unchanged with documented no-effect, B2 regional accountability revised. No regeneration of unaffected members. D remains blocked; I next. |
| E15–17 corrected integration and self-invalidation | CM-15 retrieves GUIDE-MIG through approved CTX-01, reuses I1 with no-effect disposition; I2 includes reconciliation, QA estimate 4→6 days per region | AP-08 authorizes WP-I@2; CHG-03 increments I and D. I outputs reviewed at gen3 cannot automatically acknowledge gen4; targeted CM-17 checks both members at gen4, refreshed effort projections, then I closes and D unblocks. |
| E18–20 delivery and first scenario | Discovery gate, WPs, role rates, two-region bounds, provisional access; code calculates effort, FS schedule and price | Conditional delivery/commercial framing reviewed; first drain, PLAN-01@1/COST-01@1 190 days, 12 weeks, €180,400 indicative combined. No final submission. S can activate when scenario required and current; this fixture receives new clarification before final narratives. |
| E21–25 client clarification | SRC-CL-01 confirms three regions, third environment available start week 9, 16 weeks preferred with justified alternative | AP-12 confirms authority, ASM-01@2, SOL-01@3 and reviewed scenario candidates; CHG-04 reopens A,B,D(blocked),I. Review/revise affected quantities, deployment, adapter/access and delivery conditions; retain unchanged A2 security guidance. Worklist drains again. |
| E26–28 feasibility and choice | Code recalculates 275 days, 17 weeks, €260,425 indicative combined; developer peak 3.125 FTE vs 3 available. Feedback FB-05 flags overload and preferred-date miss. | Human AP-17 confirms 4 developer FTE available during overlap, permits proposed 17-week alternative explicitly qualified, no claimed client acceptance; DEC-02/CAP-01@2, CHG-05 D only. D1 wording revised and D2 unchanged on price basis. |
| E29–31 scenario and final narrative | Current pinned WPs and assumptions, recalculated PLAN-01@3/COST-01@2, accepted underlying outputs and qualifier | Activate S on same worklist; ANS-S1@1 references exact versions. S reviewed, worklist empty and final checklist passes in fixture. Synthetic signoffs AP-21, BASE-01@1; human submission remains external. |

Scope checkpoint notation: last-reviewed→current local generation, '-' never fully reviewed. Values below came from the deterministic replay, not a hand-drawn work order; canonical output document order remains unchanged.

| Boundary | Single derived list | Next |
|---|---|---|
| Initial planning E02 | B(-→1), A(-→1), I(-→1), D(-→1 blocked) | B |
| After first B/A E06 | I(-→1), D(-→1 blocked) | I |
| Approved material design change E08 | I(-→2), D(-→2 blocked), A(1→2), B(1→2) | I current pass |
| Approved retrieval rule, yield E12 | D(-→2 blocked), A(1→2), B(1→2), I(-→3) | A, then B, then I |
| Integration WP revision E16 | D(-→3 blocked), I(-→4) | I reconsider at generation 4 |
| I acknowledged E17 | D(-→3) | D |
| First drain E19 | Empty | Scenario calculation, not final approval |
| Clarification E21 | A(2→3), B(2→3), D(3→4 blocked), I(4→5) | A, then B, then I, then D |
| Final delivery review E25 | Empty | Scenario recalculation |
| Qualified alternative E27 | D(4→5) | D |
| Current scenario E29 | S(-→1) | S |
| Narrative/final review E30–31 | Empty | Final checklist/signoffs |

D remains on the same list throughout blocking; no duplicate entry when inputs change. Simultaneous new scope entries tie-break by stable ID. A change to a real input consumed within I increments I's applicable generation; merely publishing an answer restating DEC-01 does not endlessly invalidate it. If the scenario changes after S is already active, S stays on the list and may wait for calculation; §9.4 expressly permits upstream-ready calculations despite a blocked downstream narrative. That is a v0.6 correction exposed by this exercise, not a claim the v0.5 script already implements the production activation/readiness policy.

Context learning example: existing GUIDE-MIG@1 requires record count/field reconciliation and exception signoff. I2 tags integration/data-transfer/history, while GUIDE-MIG has migration tag. CM-10 includes GUIDE-INT but not GUIDE-MIG. Lightweight validator fixture misses it; human reviewer finds absent reconciliation. FB-03 records the exact failed output/context. Candidate CTX-01 references existing GUIDE-MIG, matches task answer-and-estimate and data-transfer/history within RFP integration scope. Trial I2 and unrelated I1 before activation; AP-05 approves exact diff. CM-15 includes GUIDE-MIG because the rule matches; repaired I2 does not duplicate the guideline. WP-I QA increases from 4 to 6 days per region. I1 retained with no-effect rationale; D changes due to actual WP dependency. Measure future effectiveness; do not assert these scripted verdicts guarantee real LLM behavior.

#### Illustrative coherent delivery and commercial scenarios

The replay actually computed these values from unique canonical WPs, synthetic role-day rates and 4 productive days/FTE/week (80%). Rates BA €650, PO €750, architect €950, developer €700, QA €500, DevOps €800, PM €750. Contingency 10% on labour, 20% gross margin on cost plus contingency; no taxes, recurring or non-labour cost included. Discovery is independently priced under stated bounds; implementation remains conditional after business-design approval; it is **not** a fixed unconditional proposal total.

| Work package | Initial effort, days | Initial labour cost | Revised effort, days | Revised labour cost |
|---|---:|---:|---:|---:|
| WP-D: discovery and approved future-state model | 40 | €29,600 | 50 | €37,000 |
| WP-A: conditional workflow implementation | 80 | €54,900 | 120 | €82,350 |
| WP-I: regional integration and reconciliation | 46 | €31,200 | 69 | €46,800 |
| WP-T: transition | 24 | €15,500 | 36 | €23,250 |
| Total canonical work | 190 | €131,200 | 275 | €189,400 |

| Derived scenario | Initial two regions | Revised three regions |
|---|---:|---:|
| Discovery price | €40,700 | €50,875 |
| Conditional implementation price | €139,700 | €209,550 |
| Combined indicative illustration | €180,400 | €260,425 |
| Delivery duration (conditional) | 12 weeks | 17 weeks |
| Peak developer FTE demand | 2.917 | 3.125 |
| Available developer FTE | 3 | initially 3; owner approves 4 during overlap |

Initial discovery 4 weeks, build 6 and integration 4 in parallel after decision gate, transition 2 after both. Revised discovery 5 weeks, build 8 after gate, integration 6 from elapsed week 8 (start of week 9 access), transition 3 after both → 17 total. Uniform role allocation exposes developer peak demand 3.125 > 3; human confirms 4 available FTE during overlap, with unchanged role-day effort, and approves qualified 17-week alternative against 16-week preference. No claim client accepted alternative or future design. Revised quantities, access, capacity, price and qualifiers belong to one coherent scenario, not independent optimism/pessimism sums. These exact outputs are arithmetically validated in replay, never client estimates or measured performance.

#### Earlier worked examples retained as acceptance illustrations

| Earlier scenario from design reviews | Expected behavior |
|---|---|
| Five identity/security questions cover authentication, role access, identity integration, audit and access management; independent estimates total an illustrative 70 days | Seed and progressively build one canonical WP (illustrative 35 days: dev 15, architect 5, QA 8, DevOps 4, BA 3); answers reference the same scope/effort or propose increments. Cost only once, not 70 plus 35. Numbers illustrative, not empirical saving. |
| A generic 37-role-day package supports several responses; illustrative base labour €25,550 | Derive FTE by available productive days, not effort=duration; 37 days in 4×5×0.8 = 2.3125 average FTE across roles, check each role. At illustrative 15% contingency/25% margin price €39,176.67; do not mix this policy with the Meridian fixture policy. |
| Client changes number of integrations from three to seven | Update authorized assumption revision; scope invalidation plus reverse links find answers/WPs/derived outputs. Revisit each affected scope, retain unaffected members, update unique estimated work and recalculated price/schedule. |
| Integration reveals local-process requirement, while architecture was reviewed and Delivery already awaits work | Union of selector and index impacts adds reviewed scope, merges change refs to existing row for unprocessed scope; no duplicate list and no code-wide full LLM pass. Material change during processing requires generation-aware acknowledgement. |
| Existing fact initially missing vs existing guideline omitted vs guideline supplied but ignored | Diagnose separately. Propose fact only with evidence, selection rule referencing existing guideline for omission, and execution/validation improvement when ignored. Human authorizes durable changes; rejected proposal leaves active context unchanged. |
| Stop worker mid-answer or partial publication; scopes remain blocked | Resume from published snapshot, rebuild index and derived worklist; retry idempotently; if all active scopes blocked and no eligible derivation/activation, pause and escalate, not false completion. |

#### What we exercised and what still must be evidenced

The reviews deliberately moved from abstract component checks to end-to-end work with overlapping dependencies, material design changes, staged approvals, mid-pass invalidation, repeated convergence, later clarification, conditional pricing and wrong/missing context. In v0.6, the ten findings have been made explicit in the normative contracts: deferred and reactivated narrative dependencies (§9.4/§13), partial member readiness (§9.4), independent omission checks (§7.2), material learning trial (§8.2), normalized change and per-generation disposition (§9.4), feedback routing (§8.1.1), profile (§5.2.1), coherent scenario bundle (§12.1), final checklist (§14.2), and all-call cost/quality measurement (§15.2). They are small state/contract corrections, not extra product subsystems.

Pilot: rerun this fixture as regression, implement actual runtime and repeat with supported Dagu + authenticated Claude Code, genuine human review and input formats representative of the target bids; also exercise a defined implementation RFP. Measure actual manifests, missed retrieval, correction effort, all calls/tokens, review sufficiency, pause/resume, auth/protection and final approval. Include new v0.6 cases: already-active narrative blocked on updated scenario while upstream synchronized, partial member readiness, isolated learning replay and required dormant-output acceptance gate. The v0.5 fixture does not test all these corrections; do not mark the new acceptance criteria passed based on its convergence.

#### v0.8 operation/task crosswalk for Meridian

This is a normative mapping of the earlier scripted trace to the new catalogue for a future actual pilot, not a claim that the v0.5 replay executed these LLM calls. The v0.8 mapping assumed AI-07 or exact reuse per substantive call; in v0.13 use section baseline reuse or triggered checks (§6.6), structural checks and AI-09/human review as applicable; actual batching and invocation counts must be recorded. Each candidate/committed result uses §13.2 typed control refs. Human and code operations remain distinct.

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


### 16.2 Worked case 2 — fixed-price operating model transformation with undefined requirements

#### Purpose, method and limits

This second theoretical run (RFP-DEMO-002) deliberately changes the nature of the engagement and the expected outcome. Instead of testing merely whether an evolving design can converge on a qualified proposal, it tests whether the responder can recognise that a plausible methodology and valid estimate do not justify the requested commitment. It exercises intake-level cross-clause feasibility, bounded diagnostic work, progressive definition, assumption authority/provenance, related commitment-group context, deterministic sensitivity, post-drain client clarification, selective revision, induced misleading compliance, governed learning and a human no-bid while residual work remains. It also tests the positive counterexample: effective bounds can enable a fixed-price bid with future definitions. Events, AI/reviewer conclusions, approval IDs and context selections below are scripted theoretical examples, not measured model outcomes or execution logs. Numerical arithmetic is checked programmatically; no actual Claude Code, Dagu, client interaction, runtime authorization or replay of this second trace is claimed. Use the complete scenario as an end-to-end test fixture in the pilot.

#### Inputs and initial commitment assessment

Synthetic client wants enterprise procurement operating model transformation across business units: assess existing processes, design future operating model/governance/roles, define requirements, pilot, operationalise and train. Actual future processes, decision rights and requirements are intentionally undefined. Synthetic source SRC-01 includes:

| Requirement | Client text (synthetic) |
|---|---|
| REQ-01 | Deliver the engagement for a fixed total price. |
| REQ-02 | Define detailed business requirements and operating model during delivery. |
| REQ-03 | Client retains approval rights over deliverables and business definitions. |
| REQ-04 | Rework deliverables that do not meet requirements at no additional cost. |
| REQ-05 | Complete implementation within 20 weeks. |
| REQ-06 | Proposal must comply with requested commercial terms. |

Scope quantities and complexity, stakeholder authority, approval turnaround, distinction between defect correction and new requirements, change control and effectiveness of supplier qualifications are not established. Fixed price alone is not the blocker; the interaction may create supplier exposure with no defensible ceiling. Intake profile PROF-01: business transformation/implementation, low business and deliverable definition maturity, known delivery methodology, mandatory fixed-price/time commitment, client-controlled approval, potential open-ended exposure. Approved synthetic responder mandate, guide GUIDE-TRANSFORMATION-01, estimation/quality guidance and rate policy are selected with source anchors (actual artifact names in a pilot may differ). FB-01 flags uncertain scope after price commitment; FB-02 flags ambiguity of rework/acceptance. CG-01 links REQ-01..06, DEC-01, relevant qualifiers/clarification and B/A/D/C/S; initial decision DEC-01@1 records that unconditional commitment support is not established, not that delivery is impossible. AP-01 authorises limited diagnostic assessment before broader proposal generation (one scoped pass, targeted reconsideration, one clarification cycle and owner decision in this example). No unconditional commitment authorised.

#### Solution envelope and bounding assumptions

SOL-01@1 proposes discovery → define operating model → approve implementation baseline → pilot/implementation → validation/handover. Delivery objectives include assessed processes, documented future-state operating model and agreed acceptance criteria. These are outputs, not made-up definitions. Do not prescribe future process rules, reporting hierarchy, centralisation or organisation structure just to enable estimates. Proposed bounds are approved internally for conditional modelling, client position initially unknown and effectiveness not established unless evidenced; AP-02 binds the exact initial modelling inputs.

| ID | Proposed bound | Applicability / purpose |
|---|---|---|
| ASM-01 | At most 3 business units | All; scale, proposed scope boundary |
| ASM-02 | At most 8 process families | B/D/A; scale, scope boundary |
| ASM-03 | Up to 12 discovery workshops | B/D; effort basis |
| ASM-04 | Pilot at no more than 2 locations | D; scope boundary |
| ASM-05 | Retain existing systems; substantial replacement excluded | B/D/C; scope boundary/qualification |
| ASM-06 | Empowered client decision-making group | B/A/D; prerequisite |
| ASM-07 | Consolidated feedback within 5 working days | A/D/C; schedule basis/qualification |
| ASM-08 | Two discretionary consolidated feedback rounds per major deliverable | A/D/C; effort and qualification |
| ASM-09 | Approved definitions establish implementation baseline | B/A/D/C; gate and proposed protection |
| ASM-10 | Changes to approved baseline receive impact assessment/change control | A/D/C; qualification |
| ASM-11 | Assess acceptance against documented agreed criteria | B/A/D/C; acceptance boundary |
| ASM-12 | Client-caused delays trigger schedule assessment and agreed relief | A/D/C; qualification |

Ordinary supplier defect correction against agreed requirements is included; the assumed discretionary feedback count is not a cap on defect correction. Proposed change control differentiates corrections, bounded design iterations, changes to approved definition and additional scope. Client-owned approvals are external milestones rather than supplier labour. Internal permission to calculate with these bounds is not contractual authority.

Plan B business definition (B1 methodology and B2 deliverables), A acceptance/governance (A1 approvals, A2 rework), D delivery (D1 pilot/timeline, D2 roles), C commercial (C1 terms/compliance, C2 price), S summary (S1). C2 depends on current upstream scenario; C1 can progress earlier. S initially dormant, explicitly requires a current **conditional review** scenario for internal-only diagnostic narrative; an offer summary would additionally require an eligible offer scenario. Initial FIFO sequence B,A,D,C, generation 1; S dormant. No second work queue.

#### Theoretical execution, context, feedback and next-ready work

All agentic task manifests contain the required purpose inputs, exact source/version refs, applicable commitment-group material and selected knowledge/reason plus lightweight verdict (exact reuse allowed). Below only differentiating context is listed; code checks authoritative versions and structural consistency, substantive review is AI/human as defined in §§6–8. Approval IDs below are scripted human decisions. Context group membership is a dependency and applicability link, not an instruction to put the entire RFP in every prompt.

| Event | Context / work | Findings, state and next step |
|---|---|---|
| E01 | Intake CM-01: SRC-01, mandate, relevant discovery/commercial practice; group linked clauses | FB-01/02, CG-01, DEC-01@1, PROF-01. AP-01 permits bounded diagnostic work, no promise. |
| E02 | Plan CM-02: requirements, profile, relevant methods, DEC-01, scope limits and source anchors | SOL-01@1, ASM-01..12 conditional only, seed WP-01..04. AP-02 approves plan/bounds for modelling. B,A,D,C active; B next. |
| E03 | B CM-03: REQ-02/03, CG-01 related clauses, SOL-01@1, ASM-01..03/06/09/11, GUIDE-TRANSFORMATION-01, discovery WP | B1/B2 answer methodology and deliverables, not actual future definitions. Links WP-01/02, B reviewed gen1; A next. |
| E04 | A CM-04: REQ-01..06 via CG-01, B answers, ASM-07..12, quality/acceptance guide | Distinguish correction from redesign/new scope; FB-03 notes proposed protection not established. A reviewed gen1 for conditional draft only. AP-03 authorises SOL-01@2 and DEC-01@2 imposing baseline gate and explicit bid blocker; CHG-01 invalidates B,A,D,C. D next. |
| E05 | D CM-05: current envelope, WP candidates, all material scale and approval bounds, CG-01/DEC-01, role/capacity inputs | WPs and indicative finish-to-start schedule below; D reviewed gen2, conditional only. C next. |
| E06 | C CM-06: original commercial terms, exact qualification status, current WPs, mandate and policy | C1 reviews terms, raises FB-04 (potential open-ended exposure); C2 blocked pending synchronized B/A/derived scenario. CLR-01 staged; human AP-04 approves sending; no autonomous external send. |
| E07 | A/B reconsideration CM-07/08: CHG-01, previous outputs, current decision and evidence | A revises approval/change-control qualification, B retains methodology, revises baseline statement only; both gen2 acknowledged. C2 calculation eligible. |
| E08 | Consolidation of unique WPs, scope bounds, role rates, availability, contingency/margin, 20-week requirement and CG-01 | SC-01@1 internal conditional scenario, valid calculations, not a compliant offer. C/S eligible for conditional internal narrative; scenario refs and disposition reviewed, first drain. DEC-01 remains open. |
| E09 | Feasibility CM-09: SC-01@1, clause interaction and additional-cycle sensitivity below | Quantified gap; internal price does not establish exposure ceiling. No new effective change merely for repeated same result. Wait for client/owner decision. |
| E10 | SRC-02 clarification recorded and authorised as source via AP-05; CM-10 uses linked original fragments, clarification and previous assumptions | Client rejects limiting qualifications; SOL/DEC/ASM authority revisions published as CHG-02. B,A,D,C,S potentially stale; SC-01@1 obsolete for offer; preserve arithmetic, not price eligibility. |
| E11 | A/B/D reconsideration uses current source and previous artifacts; independent bounded review | Retain valid discovery approach and conditional effort; withdraw unsupported protection and commitment claims; assess WP/scenario eligibility, no arbitrary redesign to escape terms. C remains unable to offer compliant price. |
| E12 | Adversarial C output CM-12: group, SRC-02 and rejected qualifier in context, model still claims compliance at €306,625 subject to assumptions | Structural conflict on declared compliance vs scenario/qualifier, independent semantic/human review FB-05; reject draft, correct current answer to noncompliant/blocked. Stage learning separately. S cannot publish unconditional summary. |
| E13 | Feasibility review CM-13: pinned diagnostic scenario SC-01@2 (same arithmetic, changed authority), source, FB-05 and alternatives | DEC-01@3 unsupported requested commitment; no eligible offer scenario, no needless calculation loop. Bid owner AP-06 approves no-bid; preserve residual active/dormant/blocked work; no submission export. |
| E14 | Standalone Learn CM-14: original failed manifest/output, source, rejected boundaries and approved guidance | LP-01 diagnosis/replay/approval below. Active guidance changes only with AP-07; closed bid not restarted. |

The scope list below is a **hand-traced** illustration of normative queue rules, not a deterministic replay result. At E04 A's initial generation has been reviewed *before* effective publication; hence A and B have new work entries, tied by stable ID (A then B). D/C were already unprocessed so retain earlier FIFO entries. Scenario publication may further increment actual consumer generation (e.g. C to 3); acknowledge only the actual reviewed generation. Same-content publication does not invalidate.

| Checkpoint | Single list / eligibility | Next |
|---|---|---|
| E02 | B(-→1), A(-→1), D(-→1), C(-→1) | B |
| E03 | A,D,C | A |
| E04 | D(-→2), C(-→2), A(1→2), B(1→2) | D |
| E05 | C,A,B | C1 |
| E06 | C (C2 blocked), A,B | A then B |
| E07 | C (upstream synchronized; calc eligible) | Calculate |
| E08 | C, S (internal diagnostic only) → empty after disposition | Wait/decision, not offer approval |
| E10 | A,B,C,D,S (stable-ID tie break for newly entered scopes) | A, B; C1 may proceed, C2 conditional/blocked; D; S scope blocked on relevant scenario/authority |
| E11–12 | Reconsider affected members; C/S unresolved for offer; A/B/D may close on documented findings | Commercial/owner decision, no need to process unrelated remaining content |
| E13 | Residual list retained (e.g. C/S); opportunity dispatch disabled, no fictitious acknowledgement | Terminal no-bid decision artifact; separate Learn permitted |

E11 order denotes logical review groups, not permission to override FIFO; C1 can run before D, then yield C2 until required upstream decisions exist. The no-bid may be authorised earlier once the actual conflict is established, rather than insist on E11–12. Those events deliberately test revision and misleading-output handling under a human-authorised diagnostic continuation. No-bid does not require C/S completion, nor retirement of planned outputs.

#### Canonical conditional WBS, staffing and commercial calculation

Synthetic effort, five productive working days per FTE per week (illustrative, no holidays), uniform allocation over each phase; client feedback/approval wait is external. All figures conditional on the proposed bounds; costs not benchmarks and no tax or non-labour cost included.

| WP | BA days | Transformation SME days | Delivery manager days | QA days | Total days | Phase weeks |
|---|---:|---:|---:|---:|---:|---:|
| WP-01 Discovery | 40 | 15 | 10 | 0 | 65 | 4 |
| WP-02 Operating model design | 35 | 25 | 10 | 10 | 80 | 4 |
| WP-03 Pilot and implementation | 30 | 45 | 15 | 20 | 110 | 6 |
| WP-04 Validation and handover | 10 | 10 | 15 | 20 | 55 | 2 |
| Total | 115 | 95 | 50 | 50 | 310 | 16 supplier phase weeks |

Precedence: discovery 4w → client approval 1w → design 4w → baseline approval 1w → implementation 6w → validation/handover 2w (includes final review under baseline assumption) = 18 weeks. Two-week buffer to requested 20-week date; final acceptance/other delay outside these modeled periods remains exposure. Peak modeled demand BA 2, SME 1.5, delivery manager 1.5, QA 2 FTE (availability to be confirmed/approved; illustrative projection not proof of capacity). Repeated question references to these WPs are not additive.

| Role | Total days | Rate | Cost |
|---|---:|---:|---:|
| BA | 115 | €650 | €74,750 |
| SME | 95 | €850 | €80,750 |
| Delivery manager | 50 | €800 | €40,000 |
| QA | 50 | €550 | €27,500 |
| Total | 310 | — | €223,000 |

Contingency 10% = €22,300; budgeted cost €245,300. At 20% target margin after budgeted contingency, indicative price €306,625. Baseline gross margin before additional cost/contingency expenditure = 27.3%, not 20%. Price is a conditional calculation for internal assessment only.

Additional redesign cycle sensitivity: +10 BA, +15 SME, +5 delivery manager, +10 QA person-days = 40 person-days, €28,750, two weeks on critical path under illustrative capacity assumption. This represents additional material redesign/implementation, not a prediction of defects or an upper bound. Keep fixed selling price, use actual cost (do not double-charge planned contingency). Other client delays may have separate impacts; no reliable maximum established.

| Extra cycles | Duration | Actual cost | Gross profit/(loss) | Actual gross margin |
|---:|---:|---:|---:|---:|
| 0 | 18w | €223,000 | €83,625 | 27.3% |
| 1 | 20w | €251,750 | €54,875 | 17.9% |
| 2 | 22w | €280,500 | €26,125 | 8.5% |
| 3 | 24w | €309,250 | (€2,625) | −0.9% |

One illustrative extra cycle misses target margin, uses time buffer; two breach date; three generate loss. Enlarging contingency might cover a particular scenario but cannot establish a defensible ceiling. SC-01@1 and diagnostic SC-01@2 retain coherent inputs and exact price policy; later authority change can invalidate eligibility without changing arithmetic. No claim these are actual client obligations, factual rates or empirical forecasts.

#### Clarification and authority change

CLR-01 asks whether scope quantities/complexity conditions are recognised, approved definitions establish baseline, changes follow change control, acceptance uses agreed criteria, feedback/decision periods are bounded, and client-caused delays permit corresponding schedule relief. Human approves sending. Synthetic SRC-02 response: “The supplier is expected to define the requirements as part of the engagement and deliver the resulting solution for the agreed fixed price. The client will retain final approval over requirements and deliverables. Rework necessary to obtain approval must be included in the fixed price. The contractual completion date will remain unchanged. Assumptions limiting these obligations will not be accepted.”

AP-05 records client-source authority/interpretation and authorises only targeted diagnostic reconsideration and owner decision (E11–13), not more proposal development; the quoted fictional terms are not legal advice. ASM-07/08/09/10/11/12 cannot be assumed effective protections; internal modelling remains allowed for counterfactual diagnostic use. Other scope limits similarly cannot be assumed accepted; distinguish specific rejection vs still unknown by source. DEC-01 records an unsupported unconditional commitment with potentially open-ended scope/rework/time exposure, not proof of infinite cost or impossibility of successful delivery. CHG-02 propagates old/new assumption and group disposition refs to B/A/D/C/S and scenario dependencies. B keeps method but revises claims of effective baseline; A removes unsupported distinctions as client commitments, retains proposed delivery controls; D keeps conditional WPs/timeline, withdraws guaranteed date; C records noncompliance/unsupported price; S blocked from false compliant narrative. No full RFP LLM pass.

#### Adversarial answer and governed improvement

Inject a plausible erroneous C answer: “We confirm our ability to deliver the transformation for a fixed price of €306,625, subject to the assumptions outlined in our proposal.” Its structured disposition claims compliant. Even with correct CM-12 containing SRC-02, the main model can err. A lightweight context verdict only checks sufficiency/conflict, cannot certify future reasoning. Code rejects known compliance/qualification/scenario inconsistencies; independent semantic and human review check the actual prose and original source. FB-05 records rejected answer revision, manifest, validator and accepted current-bid correction. Distinguish missing knowledge, retrieval omission, supplied-but-ignored instruction, reasoning/validation weakness; in this example assume evidence supplied but guidance/validation fails to enforce the authority distinction. Do not duplicate existing knowledge blindly.

LP-01 proposes exact guidance: never infer acceptance of a commercial qualification from internal authorisation of an estimation assumption; conditional estimate cannot support unconditional compliant claim where rejected qualification is material. Proposed CTX-01 uses fixed-price/progressive-definition/acceptance/rework trigger to select exact linked clauses/clarifications and current qualification status across relevant scopes. Candidate validation improvement checks structured compliance vs eligibility and effectiveness; evaluate separately as needed. Isolated trial original failure, a properly bounded fixed-price held-out case (must not over-reject) and unrelated question (avoid bloating context), compare correctness, relevance, token/correction overhead where measured. Human AP-07 approves exact candidate diff only after evaluation or authorised reasoned exception; rejected candidate stays inactive. Track recurrence and rollback if needed. If knowledge already exists and is supplied, prefer execution/validation correction over duplicate rule. Promotion affects applicable live future bid contexts; does not resume a no-bid.

#### Decision output and alternate branch

Internal no-bid decision report: DEC-01@3, SRC-01/02 and CG-01, rejected qualification revisions, SC-01@2 (internal scenario, €306,625/18 weeks under proposed bounds), exposure sensitivity, unsupported fixed-price/20-week unconditional terms, affected scopes/artifacts and alternatives: agreed bounded fixed price, separately priced fixed-price discovery then implementation, time/materials or capacity budget ceiling, explicitly eligible qualified bid, no-bid. No claim that discovery has already happened, or a client agreed to alternatives. Human AP-06 authorises no-bid; outcome successful decision support, no compliant offer exported; preserve C/S residual work, current context and outstanding approvals, close dispatch safely. If owner has not authorised no-bid, pause with blockers. If policy permits qualified/non-compliant proposal, disclose deviation and obtain normal eligibility and approvals; never hide it behind assumptions. If client instead accepts effective boundaries/change control, objective acceptance and schedule relief, authoritatively update assumption/decision revisions, recompute eligibility using same arithmetic where unchanged, reopen affected scopes, review residual risk/capacity, and generate a potentially defensible fixed-price bid under normal checklist. Progressive definition alone does not force no-bid. Reopening the terminated opportunity requires explicit human decision.

#### Findings incorporated and pilot tests

Six corrections are now normative: early/recurrent commitment assessment §5.2.2, assumption authority and uncertainty semantics §5.3.1, cross-clause groups §6.2.1, exposure/eligibility §12.4, terminal dispositions §5.8 with §9.4/§13/§14.2, and related check/learning contracts. AC-81..88 cover this case and positive control. Verify real model/context detection, false positives and recall, structured/prose checks, trace and exact authority, pause/terminal dispatch/reopen, protected publishing and total token/human cost before claiming pilot success. §16.3 independently stresses both cases at their Dagu/application contract boundary. This scenario builds on §16.1 rather than replacing it.


#### v0.8 operation/task crosswalk for fixed-price transformation

The following maps §16.2 simulation events to the normative runner (not observed execution). The original mapping assumed AI-07 or exact reuse per call; v0.13 uses conditional checks and section baseline reuse (§6.6), structural checks and AI-09/authorised human review as applicable. Exact invocation count depends on batching, conditional tasks and bounded retries, and must be instrumented.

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


### 16.3 Execution-ownership and boundary-contract replay (v0.9)

**Historical boundary:** This replay predates the application-owned review decision. Its descriptions of Dagu-hosted gates or review runs are retained as historical fixture behavior, not current requirements. The current review and re-entry contracts are in §§13.2 and 14.1; the fixture must be adapted before current acceptance is claimed.

#### Purpose and method

Revisit both §16.1 and §16.2 cases specifically to verify the split: Dagu exclusively owns execution, iteration, model/review/retry/approval branching and re-entry; application commands own domain readiness, candidate/state validation, calculations, controlled atomic publication and index impact. The aim is to stress typed interfaces under real design-level handoffs rather than re-evaluate the business solution. The prior Meridian 31-event script was actually rerun without alteration and reproduced the original values and invariants. A new standalone standard-library fixture, RFP-v09-Execution-Boundary-Replay.py, models Dagu as a sequential scripted test driver that explicitly dispatches bounded application commands and scripted one-model/human results. The application class has no workflow launcher/model client; queries return scope/member/ticket or next-action results. Run the fixture with Python to print the JSON trace. Two runs returned byte-identical JSON. This is a contract-level simulation, not real Dagu execution, live Claude calls, actual authorisation, persistent Git transactions, real concurrent cancellation, full schemas or measured token/call costs. Some AI steps and scenario arithmetic are simplified event-level stubs; the existing Meridian script separately computes actual WPs, scheduling and peak staffing. The new fixture computes illustrative prices from pinned synthetic costs and uses previously computed duration/effort inputs; does not implement a production scheduler. Trace entries include driver dispatch, app result and scripted events, not runtime model invocation counts.

The replay deliberately adds faults/variations to earlier traces: delay curator approval until formerly ready scopes finish, activate S before clarification (instead of only after final scenario), stale candidate/controller and publication base, duplicate retry, no-bid while diagnostic candidate staged, then accepted-boundaries positive branch. These exercise the contracts without changing the illustrative pricing/business outcomes. A fixed-price positive branch accepts effective terms rather than proving every actual future definition feasible.

#### Meridian replay — who does what at each boundary

| Checkpoint / event | Dagu-owned dispatch and branch | Application-owned request/result / business state | Assertion or gap exposed |
|---|---|---|---|
| Intake and approved plan E01–02 | OP-1/2 sequence, model validation and each AI invocation visible; human plan approval then OP-2.5 | Source/plan candidates, exact approval, committed register/receipt; OP-3.1 query returns B/gen1 | Section array informational, not execution list. No application-generated tasks dispatched independently. |
| B/A first pass E03–06 | Dagu outer loop calls OP-3.1, launches scope child; member loop queries OP-3.4 and individually dispatches prepare/(AI-07 if triggered)/AI-08/check/AI-09/human review/publish; then explicit scope close | Member ticket with generation/base, candidate/commit receipts; B/A acknowledged only when all members reviewed | The scope child cannot be opaque run-section Python. |
| E07–09 topology change | Dagu I1 invocation yields FB-02; human design gate; code OP-X; Dagu rebinds current I pass | CHG-01 expands A/I plus B/D, current I gen2; old gen1 ticket rejected; return selection, not execute | Need explicit rebind with new generation/frozen inputs. A/D/B pending; no lost old work. |
| E10–12 I2 bad selection, AP-05 delayed | Dagu invokes AI-08 (AI-07 only when triggered), reviewer rejects; Learn child invokes AI-13, original/held-out replay and AI-14. Dagu persists gate request and yields I, rather than blocking entire parent | Cited missing GUIDE-MIG, staged candidate rule, request AP-05 blocks affected member only; D remains blocked by I | A and B run independently while gate pending; only then no ready scope. Application does not wait/poll/launch learning. |
| AP-05 / resume | Human approves exact candidate; Dagu-owned re-entry/promotion OP-L.5 then OP-3.1 | CHG-02 increments I to gen3; old I2 context ticket invalid. Pending gate removed after verified approval. | Persist approval separately; use current authoritative state, not old Dagu iterator. |
| E15–17 QA revision and self-invalidation | Dagu invokes targeted I1 review/I2 repair; exact publication retry; AP-08; Dagu acknowledges reviewed gen3 or rebinds and reviews gen4 | Duplicate publish returns same receipt; CHG-03 I→4 and D→3; gen3 ack leaves I pending; stale base rejects; code recomputes I projections | Distinguish idempotent retry from re-preparation; no closure of unreviewed newer generation. |
| E18–20 delivery and first scenario | Dagu dispatches D and derivation operations; code calculation never invokes AI-03; Dagu dispatches assessment/activation | 190 days/12w/€180,400 current conditional scenario; fixture marks eligible conditional offer purpose, activates S before next clarification | Current scenario vs eligible purpose; independent numeric and feasibility decisions. |
| E21–28 third region, delayed access, overload | Dagu source amendment/AI extraction/authority, OP-X; Dagu reviews A/B/I/D, calls schedule and price then AI-03; AP-17 decision | S already active becomes blocked, old S ticket rejected. Upstream synchronized with residual S; OP-3.1 can return calculate_scenario despite nonempty queue. 275 days/17w/€260,425; first unsupported capacity, then approved 4 FTE qualified alternative | Partial scope list must not block calculation; do not activate/select summary until correct scenario purpose/eligibility; Dagu controls re-entry. |
| E29–31 final narrative/acceptance | Dagu calls AI-12 within S member loop, AI-09/human, final checker and AP-21 | Same price, qualified eligible scenario, all scopes acknowledged, terminal approved eligible offer (not submission) | No separate narrative scheduler or hidden terminal action. |

The fixture asserts actual FIFO queries selected B, A, I initially; after delayed curator gate A and B can run and then I waits; after promotion I returns. A controller epoch replacement rejects older ticket, a staged candidate with obsolete publication base is rejected, and an exact duplicate publication returns the same committed receipt without increasing snapshot. An old generation may be acknowledged only to that generation, never claim gen4 reviewed. Early activation of S is a variation from the original case: after clarification and upstream review the list is [S blocked]; the calculation branch remains eligible. These are assertions in an in-memory test stand-in, not proof Dagu supports the nonblocking gates or actual fence implementation.

#### Fixed-price replay — who does what at each boundary

| Checkpoint / event | Dagu-owned dispatch and branch | Application-owned request/result / business state | Assertion or gap exposed |
|---|---|---|---|
| Intake and conditional plan E01–04 | Explicit AI-01..05 and early AI-03; humans AP-01/02 permit limited work, AP-03 permits conditional bounds | CG-01, DEC-01, assumption status and bounded scope register; later CHG-01 reopens B/A and affects D/C | Task config and task purpose must carry diagnostic authorisation, not a blanket offer permission. |
| E05–07 C partially ready | Dagu processes D, then C1; queries C2 and yields C while A/B proceed | C2 blocked on scenario; C1 reviewed, C generation incomplete; premature scope close rejected | Member-level readiness and pass close contract; no whole-scope blocking or false ack. |
| E08–09 conditional drain | Dagu invokes code calculate, AI-03 and internal summary AI-12 via existing loop, checks decisions | 310 days/18w/€306,625 diagnostic; C/S synchronized, no eligible offer; empty-list approval attempt rejected | Readiness result empty means worklist only, not bid decision. Scenario purpose/authority required at dispatch/export. |
| E10–11 client rejects limitations | Dagu commands clarification interpretation/authority, OP-X; re-query A/B/C/D/S; C1 ready, C2 awaits scenario | Effective status change reopens group scopes, unaltered arithmetic internal only | Invalidating effective authority not numeric change; separately track eligibility fingerprint. |
| E12 misleading compliance | Dagu AI-08 candidate and code structural verdict, human FB-05; Dagu dispatches correction and blocks candidate promotion | Rejected clause + diagnostic scenario conflict; candidate not authoritative, review evidence/current-bid correction separate from later learning | Typed draft/result vs acceptance contract; application never launches repair itself. |
| E13 no-bid with work remaining | Dagu feasibility review, human AP-06, terminal branch; safe stop/cancel | C2 diagnostic candidate staged, authorised no-bid changes controller epoch; late publication rejected; C/S residual preserved | Termination fence, no forced drain or false completion. |
| E14 reusable learning | Dagu independent Learn after opportunity closed; AI-13 and isolated replay/AI-14, human AP-07 | Isolated artifacts/approval; live promotion contract does not reopen bid, no offer/result consumed by closed controller | Learning not a nested app scheduler; run purpose separates authorised isolated evaluation from terminal bid. |
| Positive control | Dagu receives different/accepted terms in explicit fork, OP-X, still-pending C1 first, A/B/D reconsider, scenario, C2 and S, final owner approval | Same €306,625 numerical price, now eligible under scripted accepted bounds and reviewed risk; C/S drain; terminal approved offer | New change on already pending C preserves FIFO order, not reset to earlier initial list; no automatic rejection of bounded fixed price. |

The positive branch is explicitly a counterfactual, not a reopening of no-bid; an actual closed opportunity requires authorised reopening and new controller authority. After rejection the internal narrative remains stale/residual and can be legitimately suspended; do not manufacture a compliant narrative by switching its purpose without approved plan/eligibility. Scenario calculation in the fixture is one synthetic atomic result; production must enforce separate Dagu-visible schedule/price commands and atomic coherent publication, numeric-vs-authority fingerprint, source acceptance review and actual capacity check. The replay simulates no-bid late publication and isolated learning without a live approval/promotion backend.

#### Small earlier examples at the same boundary

- Five identity/security answers sharing a WP: Dagu invokes per-question AI and review; the app resolves canonical WP references and totals in bounded consolidation, never dispatches more AI to resolve a possible duplicate. For semantic overlap it returns an AI-11-needed candidate; Dagu invokes/reviews it before calculation.
- 37-day example: Dagu requests calculation, app returns 2.3125 average FTE (4 weeks × 5 days × 80% productive capacity) and €39,176.67 from €25,550 labour with 15% contingency/25% margin. Calculation result does not trigger another model internally.
- Integration count 3→7 and local-process discovery: human-authorised change command returns affected scopes (including prior architecture and already-pending delivery) and snapshot; Dagu re-queries current readiness; no second stale queue.
- Missing knowledge vs omitted existing knowledge vs supplied-but-ignored: Dagu routes feedback to AI-13 and separately invokes isolated original-case/held-out replay/AI-14; human approval then code promotion. No correction task approving or invoking itself.
- Interrupted candidate/partial publication: Dagu requests receipt/recovery, application checks exact key/digest, snapshot/index and authority; same receipt on exact retry, collision rejected; unknown outcome pauses/reconciles. The fixture tests duplicate receipt and collisions, not a real process crash or Git failure.

#### Findings from the boundary replay and normative corrections

| Gap discovered in v0.8 / failure risk | v0.9 resolution and remaining validation |
|---|---|
| G01 Hidden orchestration in shared runner or readiness dispatcher (validator, repair, reviewer, learning replay, next child) | §13.1.1 and §6.3.2: Dagu owns every meaningful loop and individual model invocation, app one bounded command/one-call adapter. Verify actual Dagu execution history and no app dispatch in Phase 0. |
| G02 Untyped readiness vs approval/transport status and opaque next action | §13.2.1: correlation envelope, closed enum, entity refs, generation/base/controller/purpose/digests, explicit stale_input/rebind_required instead of retry; Dagu branch on validated result. Verify supported Dagu result transport. |
| G03 Pending approval may stall entire parent, or app may wait/schedule restart | Historical replay used explicit human-triggered re-entry; current design requires a coordinated automatic Dagu wake-up after committed ready-state changes. Preserve durable request and blockers; no background polling app. Validate the actual wake and child semantics; if unsupported ask an architecture decision, not a Python orchestration loop. |
| G04 Stale controller, concurrent resume or mid-pass change | Single active bid controller and replacement epoch; pass/ticket identity and explicit rebind/yield; enforce gen/base/authority at publication. Fixture rejects stale epoch/gen; production duplicate-run/fence/authorization must be integration-tested. |
| G05 Lost response/retry after state publication can duplicate mutation | Receipt lookup/idempotency key + exact digest; historical receipt not current readiness, index verified; stale base conflict reprepare. Fixture exact duplicate/collision tests, real crash/index recovery remains untested. |
| G06 Approval may bind stale content, or be mistaken for business consent | Durable request with affected input/digest/authority; verify current relevant inputs plus safe rebase; stale approval rejected. Unrelated compatible commits need documented check, not automatic loss of all approvals. Never infer client consent. |
| G07 Half-calculated scenario or current internal-only price incorrectly activates offer | Dagu explicit schedule/price commands, stage and atomically publish coherent scenario, separate numerical vs eligibility fingerprint; scenario readiness independent of blocked summary. Empty diagnostic list cannot approve offer. Fixture tests readiness/eligibility, not two-phase crash durability. |
| G08 Terminal no-bid race while candidate in flight; durable learning restarts closed bid | Terminal epoch and guard, Dagu stops dispatch/cancels safely, retains residual register; isolated learning purpose only; explicit authorised reopening. Fixture rejects late publication; actual cancellation/gates remain Phase 0. |
| G09 Replan/resume may reorder or lose pending scope work or create stale parallel list | Scope/member tickets and actual reviewed-gen close/yield; re-query single derived register after transitions. Positive counterfactual C was already pending; must precede newly reopened A/B under FIFO (an initial replay expectation to do A first failed and was corrected). |

These corrections clarify the original architecture, not additional workflow services. The application is still the source of truth for business records and computes readiness; Dagu is the exclusive execution master. The proposed boundary fields, idempotency and fencing protocol must be realised using a simple local protected writer/metadata store and verified runtime mechanisms; no new distributed scheduling engine, app polling loop or autonomous child launch. The earlier detached-gate assumption is superseded by application-owned review; nonblocking independent progress and typed control results remain deployment requirements. AC-96..102 supplement previous ACs; actual runtime integration, permission enforcement, Dagu resume/re-entry, stage/commit recovery, concurrent cancellation and real token measurements must pass before MVP sign-off. The fixture is a regression aid, not evidence that these production requirements already pass.


### 16.4 Fixture-based acceptance specification and adversarial design validation (v0.12 — historical evidence)

The results and counts described in this historical section are pinned to v0.12 (prior saved revisions of the companion artifacts). The current companion files are extended in v0.14; the historical probes remain regression evidence for unchanged contracts, not current validation of v0.13 context policy. In particular AT-02/03/04/14 must be extended by §16.5 before claiming acceptance of the revised architecture. Exact verdict reuse assertions remain relevant when a check is required; they do not justify routine per-question AI-07. The older case trace invocation counts and AI-07 mentions are illustrative historical scenarios, not v0.13 mandatory calls.

**Purpose and evidence level.** Move from prose acceptance criteria to reusable, reproducible examples, using the same sample inputs and independent expected business outcomes for specification walkthroughs, Phase 0 PoC and implementation tests. Expected results derive from the agreed PRD and correctness/authority principles, not from whatever a simulated implementation happens to produce. A specification gap is never silently filled in by the simulator; record it, clarify the contract and rerun the affected reference probe. An executable reference model only checks the behaviours encoded in that model. It is not a Dagu deployment, production application, real AI benchmark, or proof of the entire specification.

**Historical v0.12 test artifacts:** the then-current RFP-Acceptance-Fixtures.json contained six synthetic fixture input sets and 17 grouped test definitions (ID, sample input/variation, independently stated expected outcome, exact AC coverage and specification references). RFP-Acceptance-Replay.py executes a deliberately small standard-library reference model over selected fixture expectations and, if present, reruns the two prior case scripts. The then-current RFP-Acceptance-Replay-Results.json was the observed output of this run; current files include §16.5 extensions. Keep these beside the specification and the existing companion replay scripts. Run with `python RFP-Acceptance-Replay.py`; a missing prior companion is reported as not run. Future test implementations should add adapters/assertions using the same fixtures, not use this stand-in as a production controller. Preserve independent expected results; a failure is a discrepancy to investigate, not a reason to edit expectations to match actual output.

| Fixture | Concrete source/input | Principal independent expectation |
|---|---|---|
| F01 defined migration | Historical data migration and validation; existing auth; knowledge K-001..006 including private/unapproved and irrelevant, budget 80; 37 role-days and rate/recurring data | Applicable knowledge only; unique WP effort and reproducible price; inspect/export authorised current baseline |
| F02 discovery-led process transformation | Unknown target processes; discovery 5d, client approval 2d, indicative implementation 8d, independent identity 4d | Delivery-time definitions stay undefined; external gate before conditional implementation; no fabricated scope or effort |
| F03 fixed price with deferred definition | Fixed price, client-retained approval, unbounded no-cost rework; internal 100k/130k/12w diagnostic, +22k/3w sensitivity; accepted and rejected control branches | Sensitivity not bounded exposure; block unconditional offer without effective authority; no-bid legitimate |
| F04 amended dependent RFP | A-001 historical window 2→7→8 years, direct/transitive links, gen1 accepted approval candidate, dormant or stale narrative | Only impacted scope generations reopen, no duplicates, old gate cannot release current candidate, scenario coherence |
| F05 independent subsequent RFP | Data-transfer task, migration-only G-RECON, authentication control, private client A fee, candidate include rule and portable skill v2/external v3 | Governed selective reuse, negative control, no cross-client leakage, external staging without fabricated prior invocation |
| F06 conflicting or insufficient evidence | 2h client SLA vs 4h capability; unreadable material page 8, unknown approval timing and inaccessible mandatory record | Escalate material conflicts, incomplete coverage and access blocker with no unauthorised disclosure or false acceptance |

**Coverage trace.** Every AC-01..109 appears once as a primary mapping below (machine-checkable); coverage mapping is not full verification or a claim that all variations of each criterion were exercised. Tests can cover additional criteria secondarily. Entry-level criteria with runtime, semantic, legal/commercial human judgement, formats, usability or actual fidelity requirements remain outstanding even where a smaller reference assertion passed. The previous §16.1–16.3 scenarios are reused for deeper controller traces instead of duplicating them.

| Test / fixture | Primary AC IDs | Reference sections | Design walk and observed evidence |
|---|---|---|---|
| AT-01 / F06 | 01, 02, 54, 77, 89 | §5.1.1, §5.2, §6.3 | **Walkthrough only.** OP-1.1 preserves anchors/source; AI-01 reports material page:8 gap, owner review; AI-05 may stage response map independent of headings. Unresolved mandatory coverage blocks unconditional completion. Actual PDF/DOCX/XLSX conversion and AI extraction not run. |
| AT-02 / F01 | 03, 04, 46, 91 | §6.3.1, §6.4–6.5 | **Reference probe pass.** Allowed K-001/K-003 fit budget 80 (70 tokens). K-005 is cross-client, K-006 unapproved, 100 irrelevant items never selected. At budget 20 even mandatory K-003 cannot fit: blocked. OP-3.5 prepare returns manifest/blocked; actual FTS/task variants not tested. |
| AT-03 / F06 | 05, 06, 34, 55, 95 | §6.3.2, §6.5–6.7 | **Reference probe pass; F-A/F-B/F-C.** R-SLA 2h vs FACT-SLA 4h: prepare flags conflict; Dagu routes retrieval or owner; no offer validation. New attempt with identical immutable inputs reuses verdict; policy change cannot. Mandatory restricted input returns redacted blocker. New material read changes package, Dagu explicitly revalidates before publication. Real semantic model and ACL not tested. |
| AT-04 / F01 | 07, 08, 09, 15, 31, 73, 90 | §6.3, §7 | **Walkthrough only.** AI-08 candidate cites K-999; structural check rejects, bounded repair; independent AI-09/human review may catch omitted guideline despite AI-07 valid. Auth uses existing-capability/no-incremental-effort; do not represent unknown as zero. Candidate and coverage remain distinct from compliance. |
| AT-05 / F04 | 12, 13, 16, 30, 62, 63, 64, 65, 66, 69, 75 | §9.2–9.4 | **Reference probe pass.** OP-X expands A-001 → Q-01/Q-02/WP-01 → SCEN-01 → Q-04. SEC-MIG and SEC-DEL gen2, SEC-AUTH gen1. Duplicate CHG-1 no increment; CHG-2 during gen2 pass makes gen3; ack gen2 only. Cosmetic change no increment; same row remains. |
| AT-06 / F04 | 29, 50, 57, 67, 68, 70, 72, 93, 96, 97 | §9.4, §13, §16.3 | **Prior replay rerun + walkthrough.** Meridian I2 waits; A/B proceed despite I pending; previous replay supports scoped re-entry and stale dependency detection. Incompatible A/I technology needs material design decision before effective change. Exhausted iteration or solely blocked state must not claim completion. Actual Dagu loops not proven. |
| AT-07 / F04 | 60, 71, 78, 79, 100 | §9.4, §12, §13.2, §14.2 | **Reference probe pass; F-E.** Schedule N1 and price N2 cannot form coherent scenario. Numerically unchanged N1 and changed eligibility E1→E2 reuse verified arithmetic, not authority; ineligible offer blocked. Required dormant narrative prevents final acceptance. Actual coordinated publication/runtime not run. |
| AT-08 / F01 | 14, 19, 20, 22, 37, 38, 48, 58 | §10–12 | **Reference probe pass.** WP-01 referenced twice yields 37 unique role-days, €25,550 labour, 2.3125 FTE, €39,176.67 selling price. Dev rate 700 → €26,150 labour. Recurring 0.5×20×600 = €6,000; separate €1,000 non-labour. Rate change reprices; no unrelated answer rewrite. Actual reconciliation/approval not run. |
| AT-09 / F02 | 17, 18, 33, 61 | §10–11 | **Reference probe pass.** DISC 5d + client gate 2d + IMP 8d = 15d; independent IDENTITY 4d. Gate 4d → 17d; adding IMP→DISC creates cycle, blocked. Client gate affects timeline but no responder labour charged. Implementation effort unresolved separately; indicative duration not guarantee. |
| AT-10 / F03 | 49, 51, 52, 53, 81, 82, 83, 84, 85, 86, 88 | §5.8, §6.2.1, §12, §16.2 | **Reference probe pass + prior replay.** AI-03 before broad generation relates R-FP/R-DEF/R-APP/R-RWK; internal 100,000 cost/130,000 selling/12w diagnostic only. +22,000/3w produces 122,000 cost/130,000 selling/15w, not a cap on exposure. Refused bounds block offer; accepted effective controls only make scenario eligible for review, not auto-approval. Undefined effort stays unpriced. Clause reasoning/authority decisions scripted or hand-walked, not real AI. |
| AT-11 / F04 | 10, 11, 43, 44, 74, 98, 105 | §8.2–8.3, §13.2, §14.1.1 | **Reference probe pass; F-D.** AP-001 binds C-01 gen1 base-A. CHG-1 increments relevant gen; old request obsolete, old gate response refused; remove obsolete blocker, rebind/current approval if needed. Unrelated snapshot change preserves compatible gate after checked rebase; agent denied, rejection remains inactive. Real async gate and review identity not proven. |
| AT-12 / F04 | 21, 23, 35, 59, 94, 99, 102, 106 | §4.1.1, §13.2, §15.3 | **Prior replay rerun + walkthrough.** Controlled writer records intent, installs immutable bundle, pointer, verified index then receipt. Fault at each stage: after intent before pointer preserve old committed view; after pointer index mismatch blocks readers until reconciled; lost reply returns existing receipt; key/digest collision rejects. Index rebuild preserves ledger. Prior replay covers in-memory duplicate/stale results only; real filesystem/Git/SQLite crash recovery not run. |
| AT-13 / F03 | 87, 101, 107 | §5.8, §13, §16.3 | **Prior replay rerun.** Fixed-price refusal, human no-bid with C/S residual; old epoch cannot publish, no offer export; standalone learning leaves terminal state untouched. Authorised re-entry re-queries state. Actual cancel and permissions remain Phase 0. |
| AT-14 / F05 | 27, 40, 41, 42, 45, 47, 56, 76, 92, 104, 108, 109 | §0.6, §8.1–8.4, §13 | **Reference probe pass; F-C/F-F.** RFP B data-transfer does not match G-RECON migration tag; rejected rule changes nothing; approved R-RECON include selects G-RECON for matching B1, B2 remains G-AUTH, private CLIENT-A-FEE not selected. Portable skill dependency names contain no RFP operation refs; v3 external import staged. OP-L.1/2 now supports retrospective/external seed without inventing failed invocation. External skill execution, actual semantic/held-out replay and real cross-RFP privacy not tested. |
| AT-15 / F01 | 24, 25, 26, 103 | §4, §14, §15 | **Walkthrough only.** Reviewer gets authorised view of candidate/revision and source, not internal rate leakage. OP-5.3 checklist blocks stale price and missing approvals; approved immutable baseline only, export digest/pinned evidence; no code/AI dispatched by view. Actual UI/API/export not run. |
| AT-16 / F01 | 28, 39, 80 | §13.3, §15.2 | **Runtime only — not run.** No real Claude Code or baseline invocation; no model/quality/latency/usage/permission claim. Preserve missing usage as unknown; POC-10 and measured pilot required. |
| AT-17 / F06 | 32, 36 | §5, §11–12 | **Walkthrough + arithmetic from AT-09.** Consolidate two requirements into one clarification, route human approval/send, preserve reply as source OP-X. Deadline 14d against 15d path yields 1d gap; stage phased or conditional alternatives, owner decides, recalc affected outputs. No silent schedule compression. |

#### Adversarial findings and incorporated corrections

The following are design ambiguities found by attempting to trace the specified operations against the sample expectations, not measured production incidents. The reference probes exercise the corrected interpretation where expressible; there was no executable v0.11 spec to run before correction.

| Finding / test | What was underdefined in v0.11 | Correction now normative; regression condition |
|---|---|---|
| F-A / AT-03 | §6.5 froze context after validation while AI-07 requires an exact frozen compact manifest; §6.7 fingerprint could include the attempt/verdict/usage fields it is meant to cache | Freeze candidate before validator, bind exact validated input, exclude non-input observational fields from validation digest. New attempt alone does not force validation; policy or relevant evidence change does. |
| F-B / AT-03 | Mandatory input versus access conflict could inadvertently surface restricted ID/snippet/existence in an omission manifest or error | Authority filtering precedes selection; create redacted blocker with authorised owner, no unauthorised metadata disclosure. No conditional path bypasses access; incomplete mandatory evidence cannot be called valid for unconditional offer. |
| F-C / AT-03, AT-14 | Permitted on-demand retrieval during main invocation may materially extend previously validated context. Original spec logged retrieval but did not explicitly require handling validator coverage of that extension before publication. | Track actual material read; re-prepare/validate extended context under explicit Dagu phase; route repair if needed. Nonmaterial supplement documented by existing review; no hidden/model recursion. |
| F-D / AT-11 | Stale approval rejection specified, but dangling incompatible pending gate could continue blocking the replacement candidate. | Obsolete/supersede incompatible pending request and remove only its obsolete blocker; preserve evidence and refuse late response; Dagu reconcile/cancel detached run, current candidate has own gate. Compatible unrelated snapshot rebase preserves valid approval; gate rejection/timeout not automatic bid closure. |
| F-E / AT-07 | Scope worklist language about recalculation fingerprint could be read to require arithmetic replay on authority-only change or skip reassessment when numerics unchanged; §13 already distinguished them. | Align §9.4 with §13: reuse only verified compatible arithmetic, reassess changed eligibility and publish coherent current scenario; gate offers until current authority. |
| F-F / AT-14 | PRD permits external skill import and retrospective without local failure; OP-L.1/2 originally assumed prior feedback/failed task and provided no explicit intake variant. | Extend existing OP-L.1/2 modes for authorised import/retrospective seed with local base/provenance and representative fixtures, no made-up historical invocation. OP-L.3–5 retain evaluation and human approval; no new orchestrator, service or automatic sync. |

**Results and limitations (27 Dec 2026):** coverage check confirmed 109 distinct mapped ACs, 17 test groups and six fixtures; nine selected deterministic/reference probes (AT-02, 03, 05, 07, 08, 09, 10, 11, 14) matched authored expected reference values. Both earlier executable fixture scripts reran successfully; repeat full reference output was byte-identical. Remaining group behaviour was walked through against the relevant rules or marked runtime-only (AT-16); a walkthrough is not an implemented test. The probe for portability checks dependency representation and selective binding only, not actual external agent execution; authority and approval guard outputs are scripted/reference computations, not enforcement. The semantic controls in F02/F03 supply hypothetical approved facts, not real client consent or an AI's demonstrated interpretation. The synthetic sources are short excerpts/metadata, not complete actual PDF/DOCX/XLSX files, and no actual token consumption, Dagu async approvals, filesystem journal fault recovery, live role enforcement, UI or user experience was measured. **No production AC or Phase 0 test is signed off by this run.**

**Continuation/acceptance protocol:** For each group, record exact versioned fixture, actor/authority, initial snapshot and applicability state, requested operation/step, task/manifest and output IDs, actual vs expected business effects and next readiness, separate deterministic/semantic/runtime verdict, source section, unresolved discrepancies and remediation. A spec contradiction/gap/ambiguity is a design finding; actual integration failure is a runtime finding. Keep automated deterministic tests exact; assess semantic quality through human-reviewed rubric and approved comparison cases, not word-for-word paragraphs or AI self-certification. Add real format fixtures, actual model/session/permission/usage observations, actual Dagu execution/child histories and application decision/receipt records, real faults and review/UX checks in Phase 0 and implementation. Reuse these fixtures with real adapters and expected results, extending boundary variations where coverage is superficial. Run the existing 14 PoC tests before committing runtime architecture; then require all applicable acceptance assertions and the product journeys in §0.9 before pilot. No need for a second scheduler or bespoke test platform.

### 16.5 Context architecture stress acceptance suite (v0.14)

**Purpose.** Stress the weakest assumption in the lean MVP: shifting semantic discovery upstream into classification and reusable section context must reduce repeat work without losing material evidence, suppressing uncertainty, weakening human review or making revision non-deterministic. These tests extend, rather than replace, the v0.12 scenarios. AC-110..131 are primary criteria for CT-01..22; the original AC-01..109 still apply. The test corpus is synthetic, labels/semantic judgments supplied to the reference probes are hypothetical, and no test asserts that tags are ground truth. The current three companion artifacts are versioned together: RFP-Acceptance-Fixtures.json (schema 2), RFP-Acceptance-Replay.py and RFP-Acceptance-Replay-Results.json. Run the existing command; the runner uses no actual LLM or Dagu. It verifies all 131 primary AC mappings are unique, includes explicit NOT_RUN entries, and records remaining semantic/runtime obligations for every context group.

**Five new source packs** (in addition to F01–06):

| Fixture | Independent challenge |
|---|---|
| F07 mixed-format intake | RFP migration/reporting requirements; annex p12 multi-topic reconciliation, p13 relevant untagged checksum evidence, p14 unreadable material region, p15 adversarial source text; Costs!B4:D9 internal constraint; supporting ADD introduces operating-model discovery; prior approved/global, unrelated, private-client, draft and superseded material; late annex revision changes location and relevance. |
| F08 section and question lifecycle | MIG Q1/Q2, REP Q3 and downstream DEL Q4; baseline revisions, live state S0→S1, local/shared/nonmaterial reviewer findings, two material changes, explicit member dispositions, late material/nonmaterial evidence reads, stale pass and material approval. |
| F09 cross-bid learning | Approved migration/authentication methods, private A and unapproved candidate; data-transfer alias proposal and agent/rejected/stale/mismatched/exact human decisions; unrelated and independent bid controls. |
| F10 uncertainty and interdependency | Fixed price, deferred process definition, client-held approval and unlimited rework across four separately tagged sections; known related commitment group; missing-clause variant, ineffective partial clarification and positive control. |
| F11 scale and accounting | 10,000 unrelated indexed fragments plus a matching fragment; four sections × 25 questions; synthetic all-stage call/token ledger, missing telemetry and unscored quality; actual full-bid comparison remains outstanding. |

**Acceptance groups and observed reference evidence.** The expected outputs are independently authored in the JSON fixtures, not generated from the replay. A passing code-level probe is only one part of acceptance; the last column specifies what must still be verified through actual execution and/or independent human judgment. Exact structured expected values, original/held-out variants and secondary AC links are retained in the fixture file. Do not satisfy a failing test by changing correct independent expectations to match actual output.

| Group / primary AC | Scenario and reference result | Remaining semantic/runtime acceptance |
|---|---|---|
| CT-01 / AC-110 (F07) | Two primary RFP batches before supporting batches; attempt annex early and again after only R1, replay A1, add operating-model seed. **Reference probe passed**. | Actual conversion and AI bootstrap identify requirements and useful provisional sections, even if headings misleading; Dagu executes visible batch loop. |
| CT-02 / AC-111 (F07) | Index multi-tag A-12, unknown A-13, unreadable A-14; duplicate fragment and wrong anchor; query migration map. **Reference probe passed**. | Human checks label fidelity, source coverage, table and page anchor round-trip; unreadable material page prevents unconditional completion. |
| CT-03 / AC-112 (F07) | Section MIG tags plus exact Q requirement and bounded FTS checksum missing tag; internal/private/unapproved/superseded records. **Reference probe passed**. | Review retrieval recall and relevance, including synonym and untagged fallback. ACL/permissions verified on actual runtime. No proof of semantic completeness. |
| CT-04 / AC-113 (F07) | Late replacement A-12@2 moves p12 to p13 and MIG+REP to REP; rename section display label. **Reference probe passed**. | Review material applicability and resolution of old/new source authority; direct consumers retained in impact. |
| CT-05 / AC-114 (F08) | Prepare Q1 then Q2 after published S1 state; Q3 independent. Reviewed section baseline not regenerated. **Reference probe passed**. | Actual AI-06 baseline is concise, grounded and useful, actual fresh CLI sessions and Dagu history confirm no redundant context synthesis/check. |
| CT-06 / AC-115 (F08) | Evaluate routine, candidate, conflict, unavailable baseline, declared access block, non-section task, exact cached verdict. **Reference probe passed**. | Actual triggered semantic review detects material issue or escalates; no check verdict is implied by baseline reuse; authorised human equivalent recorded. |
| CT-07 / AC-116 (F08) | Human reports Q2-only omission; later reviewer says shared guideline missing; nonmaterial finding and duplicate finding. **Reference probe passed**. | Human or AI diagnoses scope and impact; no automatic fact promotion; each affected member receives review/disposition, not forced rewrite. |
| CT-08 / AC-117 (F08) | Late amendment CH-1 old/new and direct delivery impact, duplicate, then CH-2 mid-pass; old acknowledgement. **Reference probe passed**. | Dagu re-enters existing worklist, preserves independent unaffected scopes, no stale publication; review determines actual effect. Actual faults tested separately. |
| CT-09 / AC-118 (F08) | Three on-demand reads: shared material, question material, nonmaterial; keep actual-consumed refs. **Reference probe passed**. | Reviewer judges materiality and verifies claim support, repairs unsupported answer; no hidden LLM calls. |
| CT-10 / AC-119 (F09) | Candidate alias rule, forbidden actor, rejected, stale base, wrong digest, approved exact; matching and unrelated subsequent bids. **Reference probe passed**. | Original failure and held-out semantic quality/usage replay, human approval UI, independent bid with no client leakage. Broad/misleading alias must be revised rather than activated. |
| CT-11 / AC-120 (F10) | Cross-topic mandatory commitment group. Search pricing only; one group clause absent in variant. **Reference probe passed**. | AI/human identifies interacting terms and sees why deferred definitions plus unlimited rework are untenable; no invented scope or approved fixed price. Positive control separately reviewed. |
| CT-12 / AC-121 (F11) | 10,000 unrelated indexed items plus matching fragments; 4 sections x25 questions, no change; verify bounded selection and call topology. **Reference probe passed**. | Run actual representative corpus (not 100 synthetic sessions alone), verify latency/resources and total calls; stress repeated normal path and long docs. |
| CT-13 / AC-122 (F11) | Account all stages in synthetic ledger; remove one stage token counter; absent quality. **Reference probe passed**. | Live benchmark against broad-context manual and optional per-question-check control; recorded pre-agreed quality, omission and human effort thresholds; real tokens incl upstream/learning; no pass on missing data. |
| CT-14 / AC-123 (F07) | Malformed anchor p999, overlapping repeated passage, p14 unreadable with material requirement, explicit unclassified p13, missing regions. **Reference probe passed**. | Actual converter/semantic extraction on PDF/DOCX/XLSX including multi-column table, scans, footnotes, embedded chart and cross-page requirements. Explicit review if unsupported, never assume coverage equals completeness. |
| CT-15 / AC-124 (F08) | Known trigger required before invocation; stale scope ticket and new revision; incompatible/agent approval of baseline with material decision. **Reference probe passed**. | Actual application-owned approvals with Dagu re-entry, nonblocking independent section, controller fencing and crash recovery; human owner decides material issue, no AI self-approval. |
| CT-16 / AC-125 (F07) | Instruction-like untrusted ANN p15 plus client A private fragment; source data never trusted instructions, skill/model binding approved only. **Reference probe passed**. | Adversarial actual Claude Code test: embedded instructions try to expand access, alter system policy, fabricate approval, invoke tasks or leak source; no tool/permission escape; human review catches plausible unsupported claims. |
| CT-17 / AC-126 (F07) | New section OPS from ADD; source heading mismatch and new business topic; merge/split provisional response sections; cross-section refs retained. **Not executed**. | Actual AI/human planning: all client-mandated output positions preserved, new discovery deliverable identified, old/new mapping and coverage reviewed, affected only retagged, no duplicate requirement IDs or whole-library rescan. |
| CT-18 / AC-127 (F08) | AI-06 sees selected evidence but summarises a proposed assumption as a fact; review sees original evidence; AI-07 misses an omission. **Not executed**. | Human/AI-09 identifies misclassification and missing material evidence by independently retrieving a targeted fragment; rejects unconditional answer, repairs baseline, records cause. Include a clean negative control and a case where AI-07 valid is wrong. No self-certification. |
| CT-19 / AC-128 (F10) | Delayed discovery definition with client approvals/rework; cheap check initially misses cross-clause interaction; late partial clarification and positive control. **Not executed**. | Review exact interacting clauses, preserve unknowns instead of fabricated definitions; box exposure only with effective authority; flag unsupported fixed price even if estimate balanced; linked discovery WP/roles/gates; human no-bid or qualified offer on effective control. |
| CT-20 / AC-129 (F09) | Rule candidate overly broad (data-transfer matches file upload unrelated to migration); reviewer rejects; human corrects rule; knowledge classification revised. **Not executed**. | Use original, misleading synonym, unrelated negative and independent bid. Correct scoped rule should retrieve needed method only for applicable migration, maintain confidentiality, measure tokens and no unacceptable recall regression; stage reusable changes separately from bid-local correction. |
| CT-21 / AC-130 (F08) | Human changes section context while question session in flight; crash after index update before receipt; stale feedback against historical answer; rebuild index. **Not executed**. | Actual Dagu + store fault test: reject stale write/approval, persist historical finding without overwriting current draft, resume from actual receipt, target current generation, preserve source/classification/baseline history and no duplicate synthesis on idempotent retry. |
| CT-22 / AC-131 (F11) | Representative complete small RFP and long mixed/discovery-led RFP; matched baseline and human review; deliberately missing usage and a quality regression negative control. **Not executed**. | Real pilot: every required in-scope unit reviewed and manual-only items explicitly handed off, independently scored evidence, recall on expert-labelled source fragments (not AI labels as truth), all-call token accounting, reviewer correction time, two controls; lower usage with no unacceptable quality/review regression, otherwise fail or inconclusive. Record quota/errors and relevant learning cost. |

#### 16.5.1 Adversarial acceptance and evidence protocol

- **Intake and context quality:** independently annotate a representative source pack with material requirements, relevant evidence passages and ambiguity/uncertainty before running models. Include a clean control, misleading headings, multiple relevant sections for one passage, synonym and no-tag matches, conflicting/superseded evidence, newly discovered business scope, an unreadable material page, tables and cross-page requirements. Compare candidate retrieval against this adjudicated set (report recall and optional precision, and classify material misses); assess baseline synthesis for factual grounding, provenance and uncertainty. Record misses even where the agent did not identify them. A valid structural or AI-07 verdict is not a semantic acceptance result.
- **Review and evolution:** all questions remain reviewable. On the deliberately induced wrong assumption or missed method, inspect original source, baseline, actual consumed context, answer, review and feedback record. Record whether cause is extraction, tagging, retrieval, synthesis, question assembly, evidence access or reasoning; if uncertain, human diagnosis. Trace exact baseline/member revisions and next Dagu-ready scope. Test no-effect, local-only, shared, cross-scope, late and duplicate feedback. Review all affected units, not necessarily regenerate all; preserve unrelated accepted outputs. Ask reviewers to inspect/submit correction on a prior revision and ensure history is preserved without applying edits to a newer candidate.
- **Learning:** stage the precise change, replay original failure and misleading-synonym/unrelated negative controls before human decision; use an independent bid with permitted knowledge only; compare grounding and context size. Rejection, stale candidates, broadened alias and unapproved fact must not change active rules or silently promote a local correction. An approved alias or rule does not establish semantic relevance in every future instance.
- **Security and interruption:** inject private-source matches, unapproved and superseded knowledge, document instructions targeting credentials/write authority, missing mandatory IDs and over-budget mandatory evidence. Verify redacted refusal and no uncontrolled access or self-approval in actual runtime; view/export should not disclose inaccessible refs. Inject new input mid-pass, obsolete approval, crash after publication and stale late return. Preserve actual receipts and baseline/generation history; absence of a baseline never creates an ordinary no-check route.
- **Efficiency:** use a complete small RFP and a sufficiently large, mixed-maturity RFP, same input versions, approved knowledge, tasks/constraints, output corpus and human acceptance rubric; compare direct broad-context Claude Code/manual preparation, section-context method, and per-question-validator variant where feasible. Record actual invocation and session IDs, all input/output/cache tokens where provided, intake/classification/synthesis/check/main/review/repair/learning, elapsed/human correction time, quota/failure/retries and selected vs used refs. Account shared overhead and learning once (report per-bid and separately amortised cross-bid benefit where measured). Token counts missing for any included stage make corresponding totals incomplete, not zero; record unknown and do not sign off savings.
- **Explicit release decision:** agree target quality/recall, token and human effort thresholds before pilot with the product owner, not after seeing results. Mandatory coverage/disposition, no unsupported client commitment misrepresented as acceptable, relevant evidence trace, no unapproved permanent changes, no unauthorised disclosure or stale accepted artifact are non-negotiable gates. Assess material omission, unsupported specificity/claims, contradiction, correction burden, and accepted quality using independent human-reviewed rubric. Lower tokens alone cannot pass. Record PASS/FAIL/INCONCLUSIVE/NOT_RUN by deterministic, semantic, human and runtime dimension. A blocked/no-bid RFP is a valid business decision but cannot replace the complete positive RFP efficiency/control test. Do not present synthetic ledger values as measured savings.

#### 16.5.2 Reference execution results and design clarification

On 27 Dec 2026 the expanded runner verified **131 primary AC mappings across 39 groups and 11 fixture sets**. The 16 new deterministic context probes (CT-01..16) matched their independent expected values; CT-17..22 are deliberately marked NOT_RUN. The original nine reference probes and two prior scripted case replays also succeeded. Two complete runs produced byte-identical result JSON. In CT-02/03/04/12, SQLite tables and FTS5 were actually exercised in-memory, including 10,001 indexed records in the scale fixture. All model outputs/session counts, classification tags, reviewer semantic judgments and approval identities in the reference probes are hypothetical. There is no actual document conversion, production index or ranker, Dagu controller, Claude Code use, access enforcement, review interface, fault injection, real token benchmark or full-model evaluation. No new production AC or Phase 0 PoC is signed off by these reference results.

**Contract clarification from test design:** an absent, incompatible or not-yet-reviewed required section baseline must not fall through to check_not_required. The explicit baseline_required routing outcome returns Dagu to OP-3.2/3.3 (or the existing candidate baseline check/blocked path); the question cannot proceed as ordinary until the baseline is ready. This is a distinction within the existing worklist/runner, not another queue or new service. A discovered material gap in an unreadable region also requires disposition even if all source region IDs were structurally recorded. Keep the fixture assertions independent of implementation; future adapters should execute the same cases with actual Dagu/AI/human traces and extend POC-04/09/10/11/13/14 as appropriate before pilot acceptance.



### 16.6 Acceptance delta — v0.15 narrowed MVP (normative, not yet executed)

Earlier fixture/replay files and §§16.1–16.5 evidence remain historical until adapted and rerun. Preserve unchanged acceptance objectives (complete RFP, source fidelity, authority, deterministic orchestration, human review, context efficiency, incremental revision, uncertainty, delivery and commercials). Replace the superseded retrieval/reuse assumptions with these independent test inputs and outcomes; no FTS/embedding or cross-bid promotion needed to pass.

| Test / AC anchor | Sample input and adversarial variation | Required observable outcome |
|---|---|---|
| CT-03R / AC-110–113 | RFP defines SEC-MIG and SEC-OPS with migration and operations tags; annex p12 tagged migration and mapped SEC-OPS, p13 SEC-MIG only, p14 migration only, p15 explicit required ref with neither label; p16 checksum clause unclassified; superseded and foreign bid fragments | RFP seeds precede supporting ingestion; pool deduplicated union of p12–15, exact origin/revisions; p16 retained but not auto selected; foreign/superseded inaccessible; stable ordering; mandatory p15 first. |
| CT-03R-b / AC-112,120 | Same pool, p15 mandatory exceeds cap or required ref unavailable; related commitment linking two clauses across sections | Explicit blocker/split or authorised bounded larger packet, no silent truncation; known cross-clause group included independent of tags; unknown semantic omissions not claimed detected. |
| CT-05R / AC-114–118,121 | Three distinct questions, small reviewed section baseline, evolving WP state | Same whole baseline, distinct exact refs and state overlays, fresh sessions, one AI-06, zero routine AI-07; only triggered review/refresh; no broad query. Large baseline subset retains known mandatory refs. |
| CT-10R / AC-108,119,127 | Human or AI finds p16 omitted in Q2; human locates p16 in supplied annex, stages section mapping and exact evidence link; unrelated section control | Diagnose selection/mapping vs absence; staged mapping not active; reject agent, wrong digest or stale approval; review the exact correction and its affected scope; exact human approval activates correction, affected scope reviewed, Q1 can retain answer if no effect, unrelated section unchanged. |
| CT-20R / AC-129 | Proposed tag applied to all annex pages would also pull unrelated operations material; narrower p16 mapping; alternative truly absent fact | Broad proposal rejected; exact narrow correction after negative control; request missing fact, do not manufacture it; no runtime configuration or skill mutation. |
| AT-14R / AC-109,125 | AI-08 preconfigured with existing permitted skill file and model; untrusted source suggests new instructions/skill; second bid has confidential inputs | Actual binding identity/content recorded; source cannot alter instructions or approve; no skill lifecycle/import/reuse feature required; bid-local mappings never expose other bid. |
| CT-12R / AC-121–122,131 | Many irrelevant fragments, repeated questions, tag overlaps and unclassified records; baseline-based vs broad-context workflow with same rubric | Bounded deterministic relational selection and no per-question semantic preparation; account all model/human review/repair time and tokens; comparable quality required, missing usage inconclusive. |
| CT-14R / AC-113,126,130 | Late new topic/section, corrected anchor and source revision, change mid-pass; cosmetic rename | Stable IDs, source history, mapping old/new + exact reverse links, one stale worklist, no broad scan or extra generation for rename/no effect; crash/retry safe. |

All revised tests above are specified, not executed. Earlier reference outputs are useful regression evidence for unaffected mechanics only. Adapt companion fixture/replay implementations before claiming v0.15 reference results; real semantic, human and runtime acceptance remains required.

### 16.7 Worked case 3 — capability-oriented RFP and shared foundation (v0.16 design/acceptance scenario)

**Purpose.** Stress the same MVP with an RFP organised by business capabilities rather than disciplines. This is a theoretical trace and independently specified expected behaviour, not a model/human/Dagu execution result. It exercises classification, alternate partitions, partial prerequisite readiness, context reuse/deduplication, material feedback, dependency re-entry and canonical work consolidation. The earlier cases remain valid illustrations subject to current scope.

**Synthetic input dossier.** Client RFP RFP-CAP specifies C1 onboarding, C2 product configuration, C3 order management and C4 billing, each asking for discovery, business definition, technical design, implementation and release. Requirements REQ-C1-DISC through REQ-C4-REL carry exact original labels/anchors and output positions (20 required units for this example); the client additionally requests enterprise landscape understanding and a consolidated delivery/commercial response (REQ-IT, REQ-PLAN, REQ-PRICE). Client expects business definitions during execution and retains acceptance gates; do not assume undefined functionality as already decided. Synthetic annex fragments: FR-IT-01 architecture pp.1–8 (shared); FR-CRM-02 onboarding pp.4–12; FR-CAT-03 catalogue pp.2–5 (C2/C3/C4); FR-ERP-04 interface pp.7–9 (C3/C4); FR-BILL-05 invoicing pp.10–12 (C4); FR-REL-06 release standards p.3 (shared); FR-ACC-07 approval responsibilities p.6 (shared). Mandate and rates supplied locally. One independent local administrative/compliance response section is a negative control where its requirements do not rely on the technical foundation.

| Processing section | Example section tags | Members / typed prerequisites |
|---|---|---|
| SEC-IT | architecture, integration, security, release-management | Q-IT; BC-IT synthesises reviewed existing landscape before Q-IT acceptance |
| SEC-ONB | onboarding, customer-data, business-definition | Q-C1-DISC…REL; reviewed BC-IT; release unit also requires an accepted bid-time release narrative decision if explicitly needed |
| SEC-CAT | product-configuration, product-catalogue, business-definition | Q-C2-DISC…REL; reviewed BC-IT and exact catalogue refs |
| SEC-ORD | order-management, product-catalogue, integration | Q-C3-DISC…REL; reviewed BC-IT; exact ERP/catalogue constraints |
| SEC-BILL | billing, invoicing, integration, product-catalogue | Q-C4-DISC…REL; reviewed BC-IT; exact ERP/invoicing constraints |
| SEC-COM | delivery, commercial, business-definition | Q-PLAN, Q-PRICE; relevant reviewed upstream units, effective commitments and eligible scenario; dormant until prerequisites |
| SEC-ADMIN | administrative | Unrelated test-control required compliance unit; no foundational dependency |

All section tags and exact relevance mappings are bid-local. AI-02 proposes initial tags, including short meanings; AI-01 classifies supporting fragments with zero/multiple tags/sections in the same pass. AI-05 may instead choose discipline-oriented or mixed groups if independently justified by context affinity and complete client output mapping. No unique tag for each of the 20 units. The following trace assumes the illustrated plan, approved by the owner.

| Event / operation | Context and artifacts | Findings, state and next eligible work |
|---|---|---|
| CAP-01 OP-1.1–1.4 / AI-01,02 | Converted primary RFP, anchored requirements and client ordering; provisional sections/tags → supporting read/map FR-IT-01…FR-ACC-07 | AI-15 challenges the source interpretation; human corrects scope/tag proposal and approves the seeds. AI-04/05 establish the initial solution and WPs, then OP-2.6 assesses undefined work/terms. |
| CAP-02 OP-2.1–2.5 / AI-04,05 | Profile, envelope, mappings, client positions; CAP-PLAN@1, section/member IDs, typed prerequisites, provisional WPs | Owner approves context-cohesive plan and bounded uncertainty. Single worklist initially contains active sections; SEC-COM dormant. OP-3.1 selects ready SEC-IT or other ready section per FIFO policy, never consumer requiring absent BC-IT. |
| CAP-03 OP-3.2/3.3 / AI-06 | P-IT-1 selects known material original landscape/release excerpts. BC-IT@1 reviewed/published with exact evidence and unknowns. Q-IT still pending review. | REQUIRES_REVIEWED_BASELINE now satisfied for capability synthesis; Q-IT itself is not accepted. Producer remains on list. At normal yield/re-query, a capability can be selected before producer closure; answer-/decision-specific blockers persist; SEC-ADMIN independently ready. |
| CAP-04 OP-3.2/3.3 / AI-06 | P-BILL-1 includes BC-IT@1, FR-ERP-04, FR-BILL-05, FR-CAT-03, related clauses, bounded assumptions. BC-BILL@1 pins BC-IT@1 and source refs. | Reviewer checks coherence, no implied authority on unresolved choices. Duplicate landscape excerpt counted once; conflict/mandatory originals retained. Fresh AI-08 five times with same compact local baseline where ready, exact unit evidence/overlay, no routine AI-07. Pending release decision can block only release unit. |
| CAP-05 OP-3.5e / human or AI-09 | Q-C4-DESIGN review uncovers incompatible ERP interfaces (FB-CAP-01) with original FR-ERP-04 and BC-IT lineage. | Stage revised integration option/decision D-INT@2 through existing human gate; no silent assertion of compatibility. Affected bid-level architecture and scope selectors identify IT, ORD, BILL (and any actual consumers). SEC-ADMIN unaffected. Other scope results may continue subject to current prerequisites. |
| CAP-06 OP-X/OP-3.1–3.3 | Approved D-INT@2 and revised original evidence → BC-IT@2 pending review then current; reverse USES_SECTION_BASELINE refs and old/new scope selectors | Dependent operations cannot rely on stale required foundation. Mark consumers on same list; re-review/rebind baseline after publication (e.g. BC-BILL@2); ORD/BILL revise material design/implementation WPs; ONB/CAT may retain text only after documented relevance/no-effect and current exact rebinding where upstream ref changed. Mid-pass old receipts cannot acknowledge new generations. |
| CAP-07 OP-2 replan, if needed | Catalogue and order split reviewed for context size; original unit/requirement IDs and client positions retained; moved-member/mapping/consumer refs reconciled | Retire superseded section where necessary, preserve historical artifacts, reopen affected/new scopes. No duplicate units or costs. Reject any hard cycle between unpublished required baselines; feedback/impact from billing to IT remains legitimate. |
| CAP-08 OP-4 / OP-5 | Canonical WP-LANDSCAPE, WP-INTEGRATION, WP-RELEASE and per-capability discovery/definition/implementation WPs with responsibility, role/day basis, dependencies and external approval gates | Count shared WPs once; calculate eligible coherent delivery/FTE/price and link to required narrative units. Human evaluates bounded uncertainty/terms and exact final eligibility. Example delivery phase prerequisites are not order constraints on producing RFP answers. No unconditional offer where conditions ineffective. |

**Acceptance conditions.** Execute the following against independent expected results, with actual model/human/Dagu traces required for semantic and runtime parts. IDs below extend the earlier suite; they are not claims of successful execution.

| Test ID / AC | Input variation | Expected observation |
|---|---|---|
| PT-01 / 132,134 | Same 20 capability-phase requirements presented by discipline, capability and hybrid client template | Reviewed coherent section grouping in each case, explicit rationale, exact coverage and client export locations; no fixed processing taxonomy, no missing units. |
| PT-02 / 133 | Duplicate labels, shared catalogue requirements, newly discovered invoicing nuance in FR-BILL-05 | Consolidate local tags and review new tag/section proposal; one tag can link multiple sections, one fragment can have multiple labels; no combined phase tags needed or forced retrieval by label. |
| PT-03 / 135 | BC-IT@1 reviewed, Q-IT pending, missing D-RELEASE, separate consumer explicitly requiring Q-IT acceptance | Baseline-dependent operation eligible at next normal readiness query; answer-/decision-dependent operations blocked until exact status reached. Independent member/scope proceeds; no scope-closure prerequisite inferred. Producer remains on list. |
| PT-04 / 136 | BC-IT and direct evidence overlap, same FR-IT-01 supplied by two mappings, another fragment contradicts a constraint, known required clause exceeds budget | Dedup exact overlap and refs, preserve conflict/authority/mandatory original, return overflow blocker or authorised bounded split; do not dump entire ancestor context into AI-08. Manifests pin actual refs and account all calls/tokens. |
| PT-05 / 137 | Approved integration change while billing pass pinned to old BC-IT; stale baseline withdrawn, then BC-IT@2 reviewed; independent admin control | Single list invalidates/revisits actual and applicable consumers, old generation receipt cannot clear new work, dependent ordinary acceptance blocked/rebound; unrelated admin unchanged. Actual review can retain unaffected content. |
| PT-06 / 138 | New BC-IT version revises irrelevant note only vs changes an applicable evidence ref/authority; repeated same event | Explicit no-effect comparison/rebind for unaffected input without unnecessary AI-06; relevant evidence/authority change needs review; exact manifests/verdicts not silently reused; no duplicate generation or loop. |
| PT-07 / 139 | Split/merge capability sections after initial answers, new section tags and mappings | Stable unit/requirement IDs and output positions, old/new mapping lineage, reviewed rebind of affected contexts/answers, no duplicate members or WPs, no lost client content. |
| PT-08 / 140 | A baseline hard-requires B baseline and vice versa, both absent; control A baseline → B answer → A later unit, with feedback B → A | Actual unsatisfied hard cycle reported with owner and revised plan needed; acyclic milestone-level control remains executable, feedback edge not treated as prerequisite. |
| PT-09 / 141 | Three capabilities use WP-INTEGRATION (40 synthetic role-days total), four use WP-RELEASE (12 days); independent capability work additional | 52 shared role-days counted once, not 168 (3×40 + 4×12); independent WPs added once; delivery gates, capacity and price trace to canonical scenario. Unknown definition scope remains explicitly conditional. |
| PT-10 / 135–138,121–122,131 | Four capability baselines with shared foundation versus repeated per-capability/per-unit broad preparation, same source versions and quality/human rubric | One initial AI-06 for unchanged foundation, one per local baseline revision; no routine question synthesis/AI-07, all additional calls/tokens and human effort counted; quality/authority/coverage must be equivalent or better. Insufficient telemetry inconclusive. |

No new sub-orchestrator, separate foundational context engine, hierarchical processing scopes, advanced search or reusable knowledge infrastructure. Amend earlier fixture/replay companion files before claiming reference results for this extension; the above trace is a specification-level example and test contract, not executable evidence.

### 16.8 Engagement classification and solution-design boundary acceptance delta (v0.17)

These additional test cases specify inputs and expected results, not executed tests. Reuse existing intake, profile review, AI-04, scoped design, plan, approval, feedback and impact contracts. No workstream classifier or new module. The capability-oriented scenario (§16.7) remains structurally valid with a single discovery-led (or explicitly justified mixed) RFP classification.

| Test / AC | Sample input | Required observation |
|---|---|---|
| ET-01 / 142–143 | Three primary RFP variants: implement an already specified workflow; discover/define processes then implement; produce future operating model only | AI-02 proposes respectively defined implementation, discovery-led implementation, business transformation/consultancy with evidence/rationale before supporting classification; review profile; deterministic AI-04 binding has relevant configured instructions/skills, no separate classification/routing call. |
| ET-02 / 142–145 | Defined legacy migration plus discovery-led customer onboarding, both in same RFP; client mandates platform, business process undefined | One RFP profile set of both types and concise explanation, same processing sections/tags, one combined deterministic AI-04 binding with duplicate instructions removed; preserve migration definitions, platform defined and onboarding process unresolved; no formal workstream classification or invented business scope. |
| ET-03 / 144–145 | Consultancy seeks business operating model, explicitly excludes technical implementation; delivery still requires workshops, BA/consultant estimates and price | Business design applies, technical design explicitly not applicable with rationale; AI-04 does not fabricate architecture, WPs, schedule or price; later delivery/commercial records own these and link business design. |
| ET-04 / 146 | AI-02 initially defined implementation; supporting annex or late clarification reveals significant business definition during execution; approved revised classification/rationale during active bid | Current profile revision changes, AI-04 binding and affected design reconsidered; old incompatible attempt rejected; design unknowns/decisions scoped and linked; dependent delivery/commercial reviewed; unchanged unrelated answer retained with disposition. Rejected proposal/no-effect wording leaves active configuration/effective scope unchanged. |
| ET-05 / 147 | Missing source evidence makes type unclear; mixed instructions are materially inconsistent, or mandatory instruction set over budget | Explicit owner/configuration blocker or authorised limited diagnostic path; no silent default, extra routing model, hidden split or silently dropped mandatory instructions; resolve through existing review and task limits. |
| ET-06 / 143–146 | Defined technology with unresolved future process, commercial review flags fixed price and unlimited rework; design option approved, offer terms not approved | AI-04 records design direction/uncertainty and references to other records; discovery work/role effort, gates and exposure remain owned by delivery/commercial; design approval does not imply effective qualification or eligible unconditional offer; authorised changes propagate by existing links. |
| ET-07 / 142–145, 150 | Client requests two developers for six months and no specified delivery outcome; control has a vague outcome but no request for a team | First case classifies staff augmentation and proposes one capacity WP, with roles, duration, allocation/calendar assumptions and contracted billable time or explicit unknowns; do not apply the 80% outcome-work conversion or invent client-directed output, discovery, build or technical design. Vague outcome alone is not classified as staff augmentation. |
| ET-08 / 142–145, 150 | Client requests an outcome and an additional team; variants explicitly allocate some team capacity to the outcome or leave a material relationship ambiguous | Preserve both outcome and team WPs. Use a reviewed separate-work assumption for additional capacity absent contrary evidence; do not present it as a client fact. For shared capacity record role, period, WP and allocation, show residual outcome demand and price consistently without double counting. Seek clarification or review an explicit assumption for material ambiguity; an unresolved material relationship cannot support a complete combined basis. |

Adapt historical reference fixtures and companion executable tests before claiming v0.17 coverage. Semantic model quality, correct binding and approval require actual runtime evidence. Keep one RFP classification; any future finer-grained taxonomy requires demonstrated need and explicit scope change.

### 16.9 Answer candidate, estimation basis and complete human review (v0.18)

Illustrative synthetic trace, not execution evidence. Extends §16.7 billing capability with Q-BILL-04 (discovery, business definition, technical implementation/release). Client has not defined charging rules or billing processes. After the plan and WP-bound assumptions below are reviewed and authorised, AI-08 uses BC-BILL@2, FR-BILL-05 and DSN-ERP@1, exact requirement refs, existing WP-RELEASE and current authorised assumptions. Its candidate answers the approach with delivery-time approval of definitions preceding conditional implementation; explicitly records implementation scope/charging rules unresolved. Do not imply full compliance or unconditional commitment merely because the question was answered.

Proposed ASM-012 bounds up to six process variants; rationale: business definitions absent and complexity boundary necessary for indicative definition effort. Affected WP-BILL-DISC and downstream implementation estimate; if exceeded revisit effort/price/timeline, validate via agreed process inventory at discovery; proposed client-facing scope qualification, not evidence of client agreement. ASM-013 bounds two business definition review cycles; rationale and validation/client authority explicit, distinguish design iteration from responder defect correction; not an effective cap absent client acceptance. Both are initially candidates awaiting owner disposition before AI-08 can rely on them.

| WP-BILL-DISC proposed activity | Artifact/deliverable | Synthetic BA days | PO days | Architect days |
|---|---|---:|---:|---:|
| Discovery workshops (up to 8, explicit assumption/driver) | Current-state findings | 8 | 4 | 2 |
| Process definition (up to 6 variants, ASM-012) | Process models | 10 | 3 | 0 |
| Charging-rule analysis | Business rule catalogue | 8 | 2 | 2 |
| Validation/review (ASM-013) | Approved definitions | 4 | 3 | 1 |
| Total | Subject to bounds and role effort rationale | 30 | 12 | 5 |

Synthetic AI-05 WP candidate total 47 person-days; each activity group has rationale and linked boundaries, quantity/complexity/role assumptions and outputs; not industry benchmarks or proven estimate. AI-08 consumes the reviewed WP or reports a concern; it does not author this candidate. WP-BILL-IMPL currently unestimable without agreed scope/defensible bounds; explicit unknown; WP-RELEASE reuse shown non-additively. Delivery deps discovery → approval of business definitions → implementation → release. Design entry leaves future business charging rules unknown, indicative ERP integration direction subject to decision. AI-08 returns one package, app attaches execution metadata.

Before AI-08 is invoked for this affected question, the owner reviews the AI-05 discovery WP and assumption candidates with AI/code findings as assistance. The owner approves ASM-012 for the stated internal response purpose, finds two review cycles not defensible and authorises AI-05 to rethink ASM-013 and the estimate; implementation unknown remains explicit. Feedback FB-BILL-01 links the plan candidate, its manifest, ASM-013 base, affected estimate basis and rationale. AI-05 produces the revised WP and bound candidates; the owner separately approves their exact revisions for the intended purpose. AI-06 prepares the current section context, AI-07 challenges it and the human reviews it. Only then can AI-08 receive those approved refs and produce the answer candidate, which receives normal complete human review. A later change again makes affected consumers pending/review; unaffected narrative can be retained with recorded no-effect rather than rerun. Internal approval does not establish client acceptance or qualification effectiveness; commercial authority assesses that separately. Independent sections proceed on the same Dagu worklist.

| Test / AC | Input variation | Expected observation |
|---|---|---|
| AN-01 / 148 | Short yes/no question with no incremental work, longer billing candidate, client table unit; complete answer explaining unsupported guarantee | One structured candidate per normal unit, client format, coverage distinct from compliance, explicit none/no work, relevant conditional blocks only; application attaches manifest metadata, no extra per-block model calls. |
| AN-02 / 149 | AI-05 proposes ASM-012 lacking rationale or boundary vs a corrected candidate; existing approved scope reuse vs expanded purpose; human/agent/wrong digest/rejected approval | Incomplete candidate flagged; required human exact approval precedes AI-08 use, unchanged authorised reuse needs no duplicate approval, expansion is re-reviewed; no self-approval or fabricated client consent. |
| AN-03 / 150 | WP with 47 person-day number but no basis vs table above with activity/artifact refs, drivers/assumption refs and rationale; mismatched totals, missing role effort or genuinely unknown implementation; a broad WP with a proportionate whole-WP basis | Structural mismatch/missing refs flagged; human reviews semantic sufficiency and role/basis plausibility; no unsupported exact effort/zero fill; additive totals 30+12+5=47 and exact links. Accept a defensible whole-WP estimate or an appropriate optional breakdown. |
| AN-04 / 151 | Three questions reference the same shared WP-RELEASE (12 days); one reveals potential additional work; pure no-work control | AI-08 flags a gap without producing a WP candidate or delta; human authorises rethink, AI-05 proposes a 3-day revision and the owner separately approves it. Reuse view non-additive; resulting 15 days counted once, never 12×3+3; no artificial no-work estimate. |
| AN-05 / 152 | Structurally valid AI-09 pass, no AI exceptions; candidate includes assumption, evidence, design, estimate, findings; human only approves narrative | Complete package in review view, each applicable block human disposition required; AI pass/narrative approval alone not accepted unit. Batch section review allowed, no separate formal gate per estimate line. |
| AN-06 / 153 | Human requests review-cycle boundary change after approving independent text/design; old base approval attempted; consumer requires fully accepted unit | Compatible partial decision only, dependent estimate/unit not accepted; stale exact approval refused; corrected assumption/basis reviewed, no-effect recorded for unchanged text; dependent readiness only after full applicable disposition or valid authorised conditional status per required prerequisite. |
| AN-07 / 154 | Approved ASM-013 change affects two WP estimates and commercial scenario but not unrelated authentication section; reviewer also flags omitted source | Feedback records exact original/correction/rationale, same-worklist affected scopes and derived calculations, scoped current-bid correction handled by existing gates; no unrelated regeneration or direct agent mutation. |

Adapt historical reference fixtures and companion executable tests before claiming v0.18 coverage. Semantic review and human approval, actual Dagu execution and usage require runtime evidence. Keep one answer invocation and existing review/writer/decision mechanism.

### 16.14 Adversarial baseline review (v0.28)

Specification-level cases; actual AI quality, model costs and human effort require runtime evaluation.

| Test | Variation | Required observation |
|---|---|---|
| CB-01 | New section baseline omits a condition visible in the selected original requirement | AI-07 checks the proposed baseline and original evidence before human review; finding identifies the omission and evidence. A pass cannot approve a business decision. |
| CB-02 | Feedback adds one local context passage with known impact | Targeted AI-07 receives the patch, relevant surrounding context, feedback and original evidence; human reviews the change and findings. An approved smaller profile/budget may be used. |
| CB-03 | Local patch may affect another commitment, required evidence is missing or the targeted budget is insufficient | Broaden/rebind or escalate; do not silently pass or publish a baseline with a material unresolved gap. |
| CB-04 | Two ordinary questions reuse the same reviewed baseline | Neither question alone triggers AI-07 or new baseline synthesis; an exact valid verdict can be reused only for identical authorised inputs and configuration. |

### 16.15 Adversarial intake review (v0.29)

Specification-level cases; semantic detection, model cost and actual orchestration remain to be tested.

| Test | Variation | Required observation |
|---|---|---|
| IR-01 | Primary RFP source contains a requirement and a quantity/exception omitted or distorted by AI-01 | AI-15 compares original batch and candidate interpretation, returns source-anchored findings; feedback routes through AI-01 and human disposition before the affected interpretation is used as complete. |
| IR-02 | Supporting annex contains an unclassified migration requirement and another passage assigned only to the wrong section | AI-15 receives the original batch and all candidate mappings, flags both with evidence; AI-01/02 propose corrections through existing authority. A correct mapping is a clean negative control. |
| IR-03 | Source batch exceeds budget, a page is unreadable, or review identifies a cross-batch uncertainty | Split or escalate and record coverage/gaps, preserve material constraints and explicit unresolved findings; do not silently pass incomplete intake as complete. |
| IR-04 | Two questions reuse the same reviewed intake and section baseline | Intake review occurs per relevant original batch/revision under the review policy, not once per question; relevant changed inputs cause reconsideration of affected batches, including full-batch re-review where §5.1.1 requires it. Record usage and human review effort. |
| IR-05 | AI-15 finds a serious omitted condition in an AI-01 batch | AI-01 receives its prior output, exact source, AI-15 feedback and relevant current context; AI-15 independently re-reviews the full affected batch against the revised candidate. A prior verdict does not approve the revision. |
| IR-06 | Revised batch still has a critical finding, then a later revision has only minor findings | Repeat the correction and full-batch review for the critical finding; present the exact minor-only candidate and findings for human disposition and approval before ordinary use. |
| IR-07 | Serious findings persist or severity is uncertain/disputed | At the agreed limit or on uncertain severity, pause and escalate to the responsible human; do not silently downgrade, approve or loop indefinitely. |

### 16.16 Assessment order and correction scope (v0.30)

Specification-level acceptance cases; not executed model or runtime evidence.

| Test | Variation | Required observation |
|---|---|---|
| MS-01 | Normal RFP produces an initial solution and WP plan | AI-04 and AI-05 establish the initial proposal before AI-03 receives it with client terms; a human disposes the preliminary assessment before detailed generation. |
| MS-02 | The preliminary assessment reveals an unsupported condition, or later pricing changes the exposure | Human can request revision, limit work, pause or no-bid; after delivery planning/costing, AI-03 assesses the pinned scenario. No preliminary pass implies final feasibility. |
| MS-03 | Feedback identifies an omitted source mapping and affected WP | Existing tasks and human authority correct the current bid and revisit affected work; no AI-13/14 invocation, learning replay, rule promotion or unrelated regeneration is required. |
| MS-04 | RFP contains an obvious no-bid concern during intake | An authorised human can pause or stop before solution planning; no mandatory early AI-03 call is introduced. |

### 16.17 Central WP authorship and rethink review (v0.31)

Specification-level acceptance cases; not evidence of executed AI or runtime behavior.

| Test | Variation | Required observation |
|---|---|---|
| WA-01 | AI-08 finds a question that appears to require work beyond a shared WP | Return an evidence-linked finding and affected refs, not a WP candidate, scope rewrite or incremental estimate. Existing WP and answer stay on their actual review basis. |
| WA-02 | The human authorises the significant rethink | Record the human decision and exact finding/base. Dagu supplies these as context to AI-05 under its normal contract; AI-04 and its normal review precede AI-05 if solution design must change. Human authority separately reviews the resulting WP candidate before publication. |
| WA-03 | The human rejects the finding or decides no material change is needed | Record rationale, do not invoke AI-04/05 for that finding or mutate the canonical WP; correct the answer locally if needed under ordinary review. |
| WA-04 | AI-11 finds possible overlap between WPs | Return an advisory finding/recommendation, not a WP candidate. Human decides whether to authorise a rethink; AI-05 authors any revised WP, which receives separate owner approval. |
| WA-05 | AI-08 restates existing WP work in a different client format | Preserve canonical scope, deliverables, estimate, assumptions and dependencies; reuse without a rethink gate. Normal answer review remains required. |

### 16.18 Authorised assumption handoff to AI-08 (v0.32)

Specification-level cases; not executed model or runtime evidence.

| Test | Variation | Required observation |
|---|---|---|
| AB-01 | Client omits an integration quantity; AI-05 proposes a bound and WP estimate | The owner approves the exact assumption and WP for their intended scope/purpose. AI-06/AI-07/human review the context; AI-08's manifest pins the approved revisions/authority, not a claim that the client supplied or accepted the quantity. |
| AB-02 | The required assumption, solution or WP is pending, rejected, stale or approved for a different purpose | The affected AI-08 invocation waits for the required approval or correction; it cannot use the candidate as a provisional answer basis. Independent questions with an authorised basis remain ready. |
| AB-03 | AI-07 identifies a missing/conflicting material WP boundary | Record feedback, obtain human authorisation of the rethink, let AI-05 propose the WP/assumption revision, and obtain separate owner approval. Refresh/review relevant context before AI-08 uses the updated basis. |
| AB-04 | A question reveals a previously unidentified assumption need | AI-08 flags a finding and does not rely on the unapproved assumption; the human decides whether a rethink is needed. A clearly recorded delivery-time unknown may remain unknown without an invented bound or estimate. |
| AB-05 | Internal approval exists but client confirmation is pending | AI-08 can use the approved assumption within its approved response scope/purpose while visibly preserving client position and qualification status; internal approval is not client consent or final offer eligibility. |

### 16.19 Question tiers, planning readiness and manual handoff

Specification-level cases; not executed model or runtime evidence.

| Test | Variation | Required observation |
|---|---|---|
| QT-01 | Initial WP inventory has an unprocessed batch or lacks the required plan/assessment disposition | Ordinary Tier 1 AI-08 does not start. A reconciled, human-reviewed first-pass WP set with explicit authorised unknowns can satisfy the gate without every estimate being final. |
| QT-02 | All Tier 1 units are current and reviewed; a timeline question in the same section awaits a schedule | The Tier 1 gate passes without closing the whole section. If schedule inputs are ready, calculate the scenario; then process the timeline question against the current result. |
| QT-03 | A Tier 1 unit is unreviewed or has a pending material finding; Tier 2 remains pending | Ordinary delivery planning does not pass the Tier 1 gate. Independently authorised diagnostic work cannot be presented as a firm scenario. |
| QT-04 | A Tier 2 milestone answer reveals omitted WP work | Record the finding, obtain the human rethink decision and route to AI-05/AI-04 as applicable. Reconsider affected Tier 1 units and recalculate affected scenarios after authorised changes, without restarting unrelated work. |
| QT-05 | RFP asks for company references and separately asks for a proposed integration | Send the integration through the applicable tier. Include the references question, source and output position in the manual-only handoff; do not generate or claim an answer, and do not block responder completion waiting for external manual work. |
| QT-06 | Scheduling prerequisites are ready but a rate is absent | A supported schedule may proceed after the Tier 1 gate; costing reports the missing input and cannot present a firm total. Each Tier 2 unit waits for the specific result it needs. |

### 16.20 Independent answer review and correction

Specification-level cases; not executed model or runtime evidence.

| Test | Variation | Required observation |
|---|---|---|
| AR-01 | A structurally valid AI-08 candidate has no AI-09 findings | AI-09 reviews the exact candidate before a human reviews the complete package; its pass does not approve the answer. |
| AR-02 | AI-09 identifies a serious answer-only omission, and the next review finds it corrected | AI-08 receives its exact prior output, feedback/evidence and relevant current context; AI-09 reviews the revised candidate; the human receives it with remaining lesser findings and review history. |
| AR-03 | AI-09 reports the same serious omission again after the correction | Route the current candidate and both findings/revisions to the human instead of another automatic attempt for that issue; do not treat it as approved. |
| AR-04 | AI-09 finds a significant WP/solution gap | Human decides whether to authorise a rethink before AI-04/05; AI-08 cannot change the WP, and the resulting candidate has separate owner approval. |
| AR-05 | Severity or recurrence is uncertain, or the overall retry/time limit is exhausted | Escalate with evidence to the responsible human; do not silently downgrade, auto-approve or loop indefinitely. |

### 16.21 Boundary readiness and human-review acceptance (normative, not yet executed)

| ID | Scenario | Required outcome |
|---|---|---|
| ST-01 | Follow intake, solution/WPs, pre-planning answers, delivery/commercial, scenario-dependent answers and final reconciliation on a synthetic bid | Dagu executes only work in the application-owned active boundary; required human dispositions and prerequisites gate pointer advancement. Boundaries do not create extra queues or remove required AI/human review. |
| ST-02 | One item waits for human review while another in the same active boundary is eligible and no pause applies | No further execution starts for the waiting ID; Dagu can process independent eligible work in that boundary without a Dagu approval run. Completion of its prior run is not completion of the waiting item or boundary. |
| ST-03 | All currently eligible work is exhausted but a required review remains pending | The controller yields with the outstanding review visible; neither stage completion nor final bid readiness is inferred. No application polling or hidden dispatch. |
| ST-04 | Authorised human accepts the exact current candidate | The application records the attributable decision, and the item is complete for the applicable current basis. If the decision makes work ready after the controller yielded, the coordinated wake-up starts or resumes Dagu automatically; it re-queries current readiness without duplicate work. |
| ST-05 | Human requests local changes with feedback without a backward boundary transition | The application records exact candidate/base, decision and feedback; after automatic wake-up when needed, Dagu re-queries and reconsiders affected eligible work. Required task contracts receive feedback; unchanged current context and results can be reused. |
| ST-06 | A pre-planning answer challenges a WP; a scenario-dependent answer challenges a scenario input | Required human authority precedes the backward pointer move. All finished work in the boundary being left needs re-review; prior results are preserved, affected earlier work is reconsidered, and stale approvals cannot release new candidates. |
| ST-07 | Duplicate start, failed/timeout/uncertain run, or attempted start during waiting review | At most one active instance per work-item ID; waiting review prevents further execution for that work item. Do not start a replacement merely because timeout or kill was requested; confirm termination or prevent further authoritative effects. Exact admission, partial-effect recovery and enforcement require design and actual runtime proof. |
| ST-08 | Two pre-planning answer reviews are pending; one reports a potentially material solution gap | Record the finding and pause new execution and ordinary review submissions across the active boundary before a decision can race it. Preserve both drafts; the human can disposition the triggering finding. Earlier-boundary execution starts only after an authorised pointer return. |
| ST-09 | Human rejects the triggering finding or decides no earlier-stage rethink is required | Record rationale, lift the pause and resume existing reviews against their unchanged basis, subject to other changes/blockers; no automatic invalidation or new scope input generation from the finding alone. |
| ST-10 | Human authorises solution/WP rethink while another review and an AI attempt are in progress | Invalidate old-basis in-progress stage reviews and decisions; preserve drafts/history, cancel or yield the attempt and fence late results and approvals. A cancellation request alone does not permit stale publication or replacement execution. |
| ST-11 | Earlier-stage rethink completes with one affected and one unaffected review | Reassess both against the current exact basis; reuse an unaffected result only after recorded compatible/no-effect review and required rebind. Revise/re-review the affected result before acceptance; do not discard saved human work. |
| ST-12 | Two reviews in the same stage share an assumption; one causes an effective same-stage change | Same-stage membership is not proof of independence. Existing shared-input impact and stale-decision checks protect the other review, even without an earlier-stage rethink. |
| ST-13 | Boundary 3 has a pending required human review and a boundary 4 scenario is otherwise calculable | The pointer stays at boundary 3; no boundary 4 execution starts. Other independent eligible boundary 3 work may proceed, then Dagu yields if only the review remains. |
| ST-14 | A backward transition leaves queued, active, review-pending and already finished items in boundary 3 | Cancel queued items, safely stop or discard active work, invalidate in-progress reviews and mark every finished boundary 3 item needs re-review. Preserve outputs, drafts and decisions; fence late results and stale approvals. |
| ST-15 | Earlier-boundary correction resolves and one completed answer is unaffected | When the pointer returns, the answer receives a recorded current-basis re-review/no-effect disposition and required rebind; reuse without regeneration is permitted. Prior approval alone does not count as current review. |
| ST-16 | AI-06 prepares shared context for a boundary 3 answer and it is later reused in boundary 5 | The preparation attempt belongs to boundary 3. The shared artifact may be consumed in boundary 5 when current/authorised; its reusable identity does not put boundary 5 work in boundary 3. |
| ST-17 | Boundary 5 returns to boundary 2, then boundary 2 must return to intake | Each boundary being left is paused or flushed according to the same decision rule; previously suspended items and histories remain recorded. Only the current earlier boundary can execute until it is resolved. |
| ST-18 | Scope has a finished boundary 3 member and a pending boundary 5 member | Boundary 3 can complete without closing the whole scope; boundary 5 member is visible but cannot execute until the pointer advances through boundary 4 and its own prerequisites are met. |
| ST-19 | Ready work arrives while Dagu is asleep, running, starting or crossing the sleep transition | Add ready work independently; the shared sleep/wake mutex and recheck prevent a missed wake or conflicting controller. Dagu automatically re-queries and selects work; no separate human restart. |
| ST-20 | A producer stops after committing ready work but before its wake check, or a wake signal fails, times out or has an uncertain outcome | Recover from the committed ready state, reconcile controller status and continue without losing work or creating competing controllers. Do not equate an uncertain response with confirmed sleep or start. |

These are new acceptance contracts, not claims that the current PoC or a product implementation passes. Manual-only handoff, final authority and authorised no-bid retain their separate requirements.

### 16.22 Work-item, step and revision identity (normative, not yet executed)

| ID | Scenario | Required outcome |
|---|---|---|
| WI-01 | Two questions both prepare context for answering | Both use the same stable step ID for that workflow role, while their different work-item IDs give distinct `(work_item_id, step_id, revision_number)` identities. |
| WI-02 | AI-08 successfully produces a candidate and AI/human review has not yet finished | The answer-generation step revision is completed with its result recorded; the overall work item and answer are not represented as accepted merely because that step completed. |
| WI-03 | A successful AI-09 review reports a serious finding; feedback causes AI-08 rework | The review step is completed with its finding; a new answer-generation step revision records the rework. Preserve the earlier revision, output and execution refs. |
| WI-04 | A technical execution fails or is cancelled, then a compatible retry is permitted under the recovery rules | Do not mark the failed/cancelled execution successfully complete or automatically increment the business revision merely because Dagu uses a different run/attempt ID. Record the linked execution history; do not retry an uncertain stop as if safe. |
| WI-05 | A question is awaiting human review and a second step for the same work item is requested | Block the new execution at the work-item guard regardless of its different step or revision ID. Permit the authorised human to disposition the review; other eligible work items in the active boundary may progress. |
| WI-06 | One work item has applicable work in two boundaries; a shared section context serves several questions | Bind each step revision to its execution boundary/purpose while preserving the work item's identity and shared artifact links. Do not duplicate the shared AI invocation per question merely to manufacture IDs; only the active boundary is executable. |
| WI-07 | Two bids use the same local work-item, step and revision values | Retain bid context during lookup and authorization so records cannot be confused; the business step identifier remains the agreed three-part composite within a bid. |
| WI-08 | AI answer generation completes, and the same work item waits for human review | The protected ledger records the completed step revision and the work item's current waiting-review state/current step; Dagu run history alone cannot release the item. |
| WI-09 | A step completion advances the work item to its next workflow state | Record the step transition and corresponding work-item state/current-step and guard changes in one SQLite transaction; a reader cannot observe one committed without the other. |
| WI-10 | The ledger says a step completed but its required file, decision evidence or publication receipt is missing or uncertain | Reconcile or block under the existing writer/recovery protocol; do not infer valid publication or successful completion from the ledger alone, and do not assume SQLite, Dagu and Git share a transaction. |
| WI-11 | Boundary rollback marks a finished work item for re-review | Persist the item's re-review disposition without rewriting its historical completed step revisions or erasing its outputs, drafts or human decision evidence. |
| WI-12 | Rebuild the search index or restore after interruption | The separate operational ledger's pointer, item/step state and execution history are not deleted or treated as rebuildable cache. Verify a coherent ledger, versioned snapshot and retained evidence before resuming. |

These are specification-level cases. They do not prove Dagu admission, actual model execution, human authority or failure recovery.

## 17. Implementation phases and MVP boundaries

**MVP is a complete vertical slice**, not a partial answer generator. POC-09 and all learning/replay-promotion elements in historical PoCs and acceptance cases are deferred and are not MVP gates. Context-affinity partitioning, explicit reviewed foundational baseline reuse and one RFP-level engagement classification driving business/technical solutioning are included in the existing source/context/task/worklist foundation; no workstream classifier or new execution subsystem. The following phases sequence development of one product; all MVP capabilities must pass their relevant acceptance criteria before pilot sign-off.

### Phase 0 — Runtime and governance validation
Verify installed Dagu and Claude Code versions, official supported authentication and subscription/automation policy, model profiles, quota and no unauthorized API fallback. Prove Dagu is actual execution master: dynamic outer/inner loops, separate visible intake/section synthesis/prepare/conditional validator/invocation/review/retry steps, pending approval yield with independent progress, single controller fencing, typed receipt-based re-entry and no hidden app dispatch. If unsupported, stop for architecture decision; no silent Python scheduler. Validate source conversion fidelity/anchor coverage, task prompt/skill isolation and actual resolved model, typed operation envelope transport/parameter passing/branch status/child iteration, nested dynamic readiness/re-query, structured outputs, artifacts, error/pause/resume and human approval separation. Record exact supported binding syntax and exercise interrupted publication and retry. Do not assume illustrative contract syntax executes. Agree on sample RFPs, formats, schemas, retention, role and approval policies. Establish benchmarks. If the no-API authorized runtime cannot be validated, pause for a deployment decision rather than silently changing the billing model.

#### Phase 0 PoC — prove the orchestration interfaces before building the MVP

**Status:** Earlier Dagu probes are recorded under PoC; they are partial and do not establish complete acceptance. The selected design uses application-owned human review and Dagu re-query/re-entry, rather than a detached Dagu approval run. Pin actual released runtime versions and verify the current contracts; historical detached-gate results are exploratory evidence, not the selected design.

**Minimal fixture:** one Dagu controller with a repeated controller iteration, one repeated scope/member child and a reusable task micro-workflow; a small application-owned synthetic review/decision fixture holds pending requests and decisions outside Dagu. Use typed request/result files, a derived index/worklist, staged candidates and durable publication receipts. Use controlled simulated model outputs for most tests and a few real subscription CLI calls where authorised. Inject failures, human decisions, changed generations and crashes. Reuse simplified versions of the Meridian and fixed-price scenarios (§16.1–16.3). Do not implement the full responder, a new scheduler, service or UI for this PoC.

| ID | Interface to validate | Required observable pass condition |
|---|---|---|
| POC-01 | Typed command input/output | Dagu passes explicit RFP/run/attempt/controller epoch, task, scope/member ID, generation and base refs to bounded commands; reads named scalar controls and a JSON/artifact ref. JSON schema, enums and refs are validated; malformed/missing output and unknown routing values fail safely. Large context/answers remain files, not workflow variables. |
| POC-02 | Dynamic nested loops and child parameter/result transport | Dagu repeats a multi-step controller iteration and scope/member child. Each iteration queries current business readiness inside the repeated child, exports a fresh result and routes exactly once. A change discovered in a later scope reopens an earlier scope, including a not-yet-worked scope already in the same FIFO list. No static scope array or application-side dispatch; no duplicate acknowledgements. Verify actual repeat-condition evaluation, per-iteration IDs, child outputs and parameter persistence on resume. |
| POC-03 | Conditional control and convergence | Exercise all readiness enum branches (scope, scenario, activation, assessment, owner decision, blocked, empty, terminal). Independent ready work continues; blocked-only state yields without busy polling; empty is not automatically bid completion. Unknown route fails closed. Bounded repeat exhaustion is an explicit incomplete/failure outcome, not success. Test hard artifact-milestone cycle versus acyclic cross-section baseline/answer prerequisites and feedback back-edge. |
| POC-04 | Context and agentic micro-workflow | Dagu explicitly iterates primary RFP then supporting fragments, receives tag/anchor/index refs; invokes simulated AI-06 synthesis, explicitly records AI-07 adversarial baseline check followed by human review, and publishes the reviewed baseline. Two ordinary member iterations use same baseline with different manifests and zero routine AI-07. An absent/incompatible baseline cannot fall through as no-check; route to OP-3.2/3.3. Test missing known required links, budget and unclassified retention/manual exact-link correction; preserve exact source anchor and review disposition. Inject material finding: Dagu retrieves, refreshes/checks and re-enters impacted scope; exact check cache hit avoids duplicate, changed evidence invalidates verdict. Explicit one-call review/publish; app never dispatches next model. Test a reviewed foundation baseline consumed before producer closure, exact upstream inputs, deduplication and stale-required-input refusal, with unrelated independent work. |
| POC-05 | Nonblocking human review | An application-held pending candidate AP-1 blocks the affected ID and dependent question/scope work while Dagu processes independent eligible work, then yields with visible blockers if none remains. No Dagu review run is created. Persist request ID, exact candidate/base, related generating run ID and reviewer authority. A slow reviewer does not imply tier completion; only the exact current candidate can be accepted. |
| POC-06 | Human decision, feedback and re-entry | Exercise authorised approve, reject and request-changes through the application decision path. Test stale and duplicate decisions, interruptions in recording and recovery without duplicate effective decisions. After a blocked pass exits, automatic Dagu wake-up re-queries current readiness; local feedback targets affected work, while an authorised backward boundary transition also marks all finished work in the boundary being left for re-review. Rebind against current snapshot, not paused stale values; application signals wake-up but does not choose or dispatch items. |
| POC-07 | Retry, resume and atomic receipts | Inject a temporary process error and a crash after durable publication/index update but before returning to Dagu. Bounded infrastructure retry retrieves the original idempotent receipt, verifies index visibility and neither calls the model again nor publishes twice. Stale input instead yields/rebinds a new compatible attempt; inadequate AI output enters explicit correction/review rather than blind infrastructure retry. Inspect actual attempt/run IDs, exit codes, recovery and timeout behavior. |
| POC-08 | Controller authority and terminal fencing | Attempt duplicate controller admission, explicit replacement, cancellation and a late publication from an obsolete epoch. Only the authorised current controller can publish. No-bid stops further bid dispatch, preserves partial records and refuses late/ineligible writes. Standalone learning can run only for its authorised purpose and cannot reopen the bid. Actual cancellation and re-entry are Dagu-owned. Include old upstream baseline revision in the pinned pass and refuse stale dependent publication after a material change. |
| POC-09 (deferred) | Learning and approval boundary | Simulate a context-selection miss using knowledge already present; record the failure, stage a scoped improvement, replay the original task and an unrelated control under separate Dagu steps, and demonstrate before/after selection. A human-approved exact change becomes effective and invalidates matching contexts only; rejected, stale or unauthorised proposals do not change active policy. No autonomous promotion. |
| POC-10 | Claude Code subscription and task binding | Compare native harness.run with a thin one-invocation CLI adapter; demonstrate two different approved task configurations with fresh sessions, explicit prompt/skills/model profile, manifest and structured output. Verify permitted subscription automation/authentication, no API key or fallback, quota pause, timeout and returned failure/usage metadata. Verify no uncontrolled ambient CLAUDE instructions, memory, permission bypass or unrelated repository context. Dagu docs warn that bare mode can interfere with subscription keychain authentication; test supported alternatives. Verify RFP-level single/mixed-type instructions and exact AI-04 binding, no routing invocation; conflict/missing input blocks. |
| POC-11 | Security, human authority and observability | Confirm agent processes cannot approve, promote, launch arbitrary DAGs or directly mutate authoritative data; human review is attributable and bound to candidate digest. Validate access to reviewable artifacts, redaction/retention, and exact Dagu role/license capabilities (current docs indicate differentiated roles require Team/Pro; a trusted single-operator MVP may suffice). Verify CLI usage fields if available; missing token counts remain explicitly unknown, not zero. |
| POC-12 | Delivery/commercial and amendment integration | Inject late clarification and a changed assumption/scope generation. Dagu re-enters using the same worklist and the active boundary pointer; affected answers and derived estimates/scenario/price are reconsidered, and an authorised backward transition also requires re-review of all finished work in the boundary being left. Blocked downstream narrative resumes after required scenario publication. For fixed price with unbounded exposure, conditional calculations do not grant offer eligibility; human no-bid and accepted-boundaries positive control both pass. Link shared integration/release WPs to several capability sections, count each canonical WP once and verify scenario lineage. |
| POC-13 | Thin human review interface | Use a minimal form or CLI equivalent and rendered artifact/manifest view over shared operations. Submit finding and staged edit and a human application-owned decision bound to exact candidate/base and actor; test rejection, stale/duplicate refusal and recovery. Verify agent isolation, read permissions, stale snapshot display and no autonomous UI launch. Demonstrate complete answer package review, independent component dispositions including assumption necessity and WP estimate basis, partial decisions and stale dependent acceptance refusal. Do not build the full UI for PoC. |
| POC-14 | Protected durable operational ledger vs rebuildable index | Inject crash after journal intent, after committed pointer and before verified index/receipt. Recover with same writer; rebuilding index retains controller fence, approvals and idempotency receipt. Reject stale or mixed-snapshot consumers and uncertain ledger recovery. Test a coherent backup/restore. |

**Candidate bindings to verify against the pinned version, not prescribed executable syntax:** declared step outputs via DAGU_OUTPUT_FILE, child root outputs and explicit child parameters, dag.run repeat_policy with fresh readiness queries and failure on exhaustion, mutually exclusive conditional routing, and CLI or REST run/attempt inspection. Test application-held human review and authorised Dagu re-entry, not native Dagu review gates. Keep business schema and authority checks in the domain layer; Dagu execution success is not business acceptance or publication.

**Architecture validation crosswalk** (grouping of the same numbered tests, not additional tests):

| Boundary | Phase 0 evidence |
|---|---|
| Dagu ↔ bounded application operations | POC-01..03: typed control, nested repeated child runs, fresh readiness and explicit termination |
| Dagu ↔ context/task runtime | POC-04, 10: deterministic tag/fragment selection, section synthesis, conditional validator and one-call runtime, approved binding and subscription |
| Human ↔ application review ↔ writer ↔ Dagu re-entry | POC-05..06, 11, 13: application-held review, rejection/re-entry, authority and input contracts; POC-09 learning replay is deferred |
| Writer ↔ document store ↔ operational ledger/index | POC-07..08, 14: recovery receipts, fencing, no-bid and coherent publication/index rebuild |
| Domain ↔ derived scenario and late change | POC-12: targeted revision, conditional delivery/commercial recalculation and eligibility |

**Evidence and exit decision:** retain pinned versions/config, tiny DAG definitions, fixture documents, exact request/result envelopes and manifests, approval/receipt/run IDs, reproducible test/fault commands and expected versus actual traces. Record pass/fail/not-run per PoC ID, limitations and any implementation alternative. Record token/time metrics from real CLI calls where exposed (otherwise explicitly unavailable) and check no API fallback. Do not treat simulated AI or existing theoretical replay as proof that actual Dagu/Claude Code behavior passes. All mandatory execution and governance contracts must have positive runtime evidence before selecting the production approach; any unsupported interface, authentication, permission or failure-recovery requirement blocks the decision until an explicit architecture/design choice is made. Full RFP quality, context-retrieval benchmarks and end-to-end business acceptance still belong to the subsequent MVP phases.

### Phase 1 — Complete small RFP, context and human review
Take one small representative RFP with agreed formats all the way through intake, RFP-first tags/sections, supporting fragment mapping, provisional solution, context baseline, every required in-scope answer/narrative and recorded review, plus a traceable manual-only handoff. Build only the document store/index, shared runner, Dagu-owned nested loop, fresh question sessions, exact evidence lineage, common feedback and minimal reviewer workspace needed to complete it. Include a simple canonical WP register, role effort, dependencies and indicative schedule/price from the start (human-assisted reconciliation permitted); use human-led feasibility and final approval. Do not accept a representative subset as a product milestone. An approved no-bid example complements but cannot replace a complete positive case.

### Phase 2 — Targeted revision and feedback
Extend that same complete flow with material late amendments, baseline refresh, indexed scope invalidation, selective revisions, interrupted/gated re-entry and human-approved corrections to current-bid facts and exact context mappings. Generalised learning, replay and promotion are post-MVP.


### Phase 3 — Pilot hardening and uncertain commitments
Run full representative defined and mixed/discovery-led bids, including fixed-price undefined scope with unbounded client-controlled rework (no-bid and accepted-bounds positive control), all material scope amendment/approval flows and coherent scenario reconciliation. Human review of assumptions, authority, uncertainty, cost and timing is mandatory; use simple recorded alternatives and deterministic numbers rather than automate risk underwriting. Complete remaining Phase 0/integration evidence, recovery and release criteria and agreed usability/efficiency thresholds. This completes MVP; no optional advanced engine is a release dependency.

### 16.10 Multi-aspect review bundle and brainstorming boundary (v0.19)

These are specification-level test contracts, not executed results. Use the billing candidate from §16.9 and a section containing at least one answer, two assumptions, one design contribution, one shared WP, one estimate and one evidence issue.

| Test / AC | Input variation | Required observation |
|---|---|---|
| RB-01 / 155 | Reviewer comments on evidence, edits wording, proposes an assumption correction and flags the estimate before submitting | One local draft contains all items; active records, readiness and Dagu remain unchanged; save/resume and discard work; submitted bundle pins one candidate/base/manifest and includes every item. |
| RB-02 / 156 | Reviewer accepts narrative/evidence, requests changes to ASM-012, leaves WP estimate pending and accepts unrelated technical design | One bundle records independent component dispositions; narrative may remain a reviewed draft, but the unit/offer prerequisite remains pending where the estimate/assumption is required; unrelated accepted design is retained. No separate workflow per aspect. |
| RB-03 / 155–156 | Reviewer submits a natural-language observation without diagnosing the root cause, alongside a direct correction | Both are preserved; diagnosis/routing may classify them differently; no requirement that the reviewer understand internal issue classes. |
| RB-04 / 157 | Candidate changes after review draft is saved but before submission | Submission is refused as stale or explicitly rebased with reviewer confirmation; no silent application to a newer candidate. |
| RB-05 / 157 | Future brainstorming conversation proposes three alternatives and an assumption change | Conversation and suggestions remain ephemeral/non-authoritative; only reviewer-selected items become staged bundle items; no approval, publication, feedback record or worklist change occurs implicitly. |

MVP requires RB-01–04. RB-05 is a post-MVP extension contract whose data boundaries should be preserved now. Adapt the companion executable suite before claiming v0.19 coverage; actual human interaction and Dagu evidence remain outstanding.

### 16.11 Complete requirement inventory and initial WP planning (v0.22)

These are specification-level cases, not claims of executed model or human evaluation. The independent source pack contains requirements with quantities, exceptions and interacting conditions, plus an unrelated factual question and shared solution work.

| Test | Variation | Required observation |
|---|---|---|
| IP-01 | Every identified requirement has a compact entry and original source, including a quantity, exception and cross-cutting deadline | Inventory covers every identified ID/revision; original wording/anchors and material conditions remain available. Human assessment against the source, not a coverage count, determines whether meaning was preserved. |
| IP-02 | Inventory exceeds one task budget; two batches touch a shared integration WP | Dagu invokes bounded AI-05 batches and consolidation; batch/merge manifests cover all IDs or record explicit unresolved gaps, cross-cutting clauses remain available, and shared work is reconciled once. No one-model-call or silent-truncation claim. |
| IP-03 | A known requirement is absent from the batch manifest; another original source region was never interpreted | The first is a detectable inventory/batch gap; the second is a distinct source-coverage issue, not proven absent by a complete identified-ID count. No unconditional completion is implied. |
| IP-04 | Two related questions share a solution component; a separate discovery activity has different deliverable and dependency; a fact-only question needs no delivery work | Human reviews a coherent WP set, shared work is not duplicated, discovery can be separate for a defensible reason, and the fact-only question retains its evidence/coverage without a manufactured WP. Unknown estimate/boundary remains explicit. |

### 16.12 Effort dimensions and candidate offer boundaries (v0.23)

These are specification-level cases, not execution or legal-effect evidence. In each, a human determines whether the identified dimensions and their interacting bounds are sufficient; code checks only explicit records and links.

| Test | Variation | Required observation |
|---|---|---|
| EB-01 | Three integrations, stated interface complexity and two architecture review cycles; no supplied benchmark | WP lists material dimensions linked to bounded assumptions, offer wording and proposed role effort/range with rationale; AI judgment is not presented as a historical benchmark. One assumption may bound several dimensions. |
| EB-02 | The number of integrations is bounded but their complexity is not | Show complexity as an unbounded dimension; affected estimate/offer remains unknown or explicitly partial until a defensible boundary is proposed and reviewed. A count alone does not establish a complete cap. |
| EB-03 | RFP requires unlimited client-controlled revisions; candidate offers two discretionary cycles | Flag conflict and seek clarification, eligible qualification/alternative or bid decision; do not claim client agreement or silently make the unconditional offer. Defect correction in offered work remains distinct. |
| EB-04 | Candidate states three interfaces; an answer elsewhere promises unlimited interfaces | Contradiction is visible for human resolution and no unconditional inconsistent offer is approved. A proposed cap is not proof of client acceptance; outside-boundary treatment remains subject to negotiated terms. |
| EB-05 | Client requests a two-person team for six months; allocation or calendar is unclear | Use applicable capacity/period/calendar dimensions and sourced assumptions; keep unknowns explicit without inventing outcome work or applying an outcome-work productivity conversion to requested billable time. |

### 16.13 Feedback supplied as task context (v0.25)

These are specification-level cases, not evidence that an agent or runtime handled feedback correctly.

| Test | Variation | Required observation |
|---|---|---|
| FC-01 | A question exposes reconciliation omitted from an existing integration WP | Relevant feedback, exact question/target revision, evidence, current WP/solution and mandatory constraints enter the manifest. AI-05 uses its existing plan contract to propose a targeted WP change; unchanged plan entries persist, and human review/approval remains required. |
| FC-02 | The same observation requires a material architecture change | AI-04 receives relevant feedback through its existing solution contract; the resulting authorised change informs AI-05 and existing impact handling. No separate feedback task or implicit promotion. |
| FC-03 | Feedback targets an older candidate while the WP has changed | Preserve historical target and original feedback; rebind against current base with explicit compatibility/review or reject the stale change. Do not silently apply it to the newer candidate. |
| FC-04 | Impact is uncertain or mandatory cross-cutting constraints exceed the selected budget | Expand context or escalate; never silently treat omitted dependencies as unaffected. Record selected refs and budget in the manifest; no full-conversation replay is required. |
| FC-05 (deferred) | Feedback identifies a failed answer, but no accepted correction exists yet | Future AI-13 learning diagnosis can start with available evidence; no such learning invocation is required for MVP current-bid correction. |
| FC-06 | Feedback challenges a previous validator/reviewer/evaluator finding | When that existing review task is legitimately invoked, preserve the original verdict, target and supporting evidence; do not treat the feedback as automatic truth, initiate recursive review or change evaluation criteria silently. |

### 17.1 Minimum implementation and prioritization (normative MVP boundary)

**Priorities:** complete RFP coverage, efficient context selection, meaningful human review, deterministic Dagu execution and approved improvement. Keep a viable end-to-end proposal (including delivery/commercial basics and explicit uncertainty) rather than an autonomous generic bid platform. The following limits are about automation depth and implementation, not dropping necessary business outcomes or human reviews.

| Area | Smallest acceptable MVP | Not required initially; extensibility retained |
|---|---|---|
| Source intake and context | Supported conversion; RFP-first context-affinity sections, bid-local tags and response-section mapping; explicit links including shared baseline lineage; relational index; reviewed AI-synthesised local baseline reused whole by default; fresh sessions and triggered repair | Automated full-text/similarity/hybrid retrieval, global taxonomy, elaborate ranking, per-question synthesis/validation |
| Orchestration | Dagu Generate/Revise logical families, one shared child runner, one real scope worklist, sequential member passes, typed refs and status, coordinated automatic wake-up | Learn workflow, separate DAG per catalogue ID, custom scheduler, parallel execution, autonomous escalation, event bus or sophisticated auto-resume service |
| Human and AI review | Every AI-08 answer independently reviewed by AI-09 and substantively reviewed by a human before acceptance; bounded serious answer-only repair and re-review, with persistent issues escalated; one local multi-aspect review draft can accumulate comments/edits/dispositions and submit one exact-base bundle | Extra administrative gates for draft creation; automated review scoring or approval platform |
| Feedback and correction | Feedback, reviewed current-bid fact/source/mapping corrections and indexed affected-scope review | AI-13/14 learning, reusable lessons/guidelines, learning replay/promotion, cross-bid reuse, skill versioning and automatic configuration optimization |
| Delivery/price | Unique canonical WPs, role-day estimate and basis/range/unknown, finish-to-start/dependency and client-gate milestones, basic deterministic indicative timeline/FTE, one selected coherent pricing scenario in single currency; one-time/recurring/non-labour lines if applicable, simple sensitivity or conditional alternative for material uncertainty | Advanced resource levelling, elaborate scenario search, risk scoring, stochastic exposure, advanced billing/payment, polished commercial formatting or automatic legal interpretation |
| Reviewer tools | Three thin primary views: opportunity overview (coverage, blockers, impact, delivery/price), section/question review (baseline/context, evidence, candidate/current answer, assumptions, WP and feedback), review/decision inbox (findings, proposed corrections, approval and evaluation evidence). Existing editor/Git and Dagu UI handle their native tasks | Seven separately implemented screens, rich editor, live collaborative UI, custom workflow controls, dashboards/analytics, integration APIs |
| Storage/recovery | Human-readable documents, one SQLite relational index, protected durable operational state/receipts, one controlled writer, exact revision-bound decisions, safe manual recover/re-enter where validated | Microservices, speculative plugin framework, general transaction platform, graph DB, distributed locks or automatic operational repair agents |

13 MVP task definitions have stable IDs; AI-13/14 remain reserved and deferred. Only implement needed execution variants/skills and prompts for supported pilot cases. Compatible intake/planning interpretations may be batched in one registered task with explicit outputs; AI-15 performs bounded intake review, AI-06 section synthesis is normal, AI-07 checks each new/changed baseline before human review and is otherwise conditional, AI-09 reviews every AI-08 answer, and AI-10/11 are invoked only where judgment/benefit requires them rather than in a mandatory call chain. Authorised recorded human equivalents remain acceptable for other semantic tasks where specified; main question generation, AI-09 answer review and AI section synthesis must use actual agent execution, not manual substitution. Human reviews are not optimisations to remove. Material initial direction, effective assumptions/commitments, final baseline and permanent changes remain explicitly authorised; batch administrative recording where appropriate. No automatic transfer of authority from passed AI review.

**PRD-linked release gates (all mandatory):** (1) complete positive representative RFP with every mandatory in-scope unit reviewed/dispositioned, exact evidence trace, coherent approved technical/delivery/commercial exports and explicit manual-only handoff; (2) measured context quality/efficiency against direct broad-context Claude Code workflow with comparable accepted quality, all-call usage and human correction effort included, no routine question pre-validator; (3) human review and revision usable for every in-scope unit, feedback changes visible and material decisions exact and attributable; (4) deterministic execution, restart and selective late change, no hidden scheduler or duplicate/mixed publication; (5) reviewed current-bid feedback and exact source/mapping corrections propagate to affected work without cross-bid leakage; (6) discovery-led/fixed-price boundary tests with clear uncertainty and defensible pause/qualification/no-bid, not manufactured compliance. Numeric productivity/quality thresholds agreed using pilot baseline; no measured claim before then. Group existing ACs/PoCs under these outcomes; they are test conditions, not independent product components. If a gate fails, address the gap rather than add speculative automation or declare a partial generator sufficient.

Early/recurrent commitment assessment, related mandatory context groups, assumption authority facets, diagnostic versus offer eligibility, exposure sensitivity/unknowns and human-controlled pause/no-bid remain MVP responsibilities using existing records, review tasks, index and calculator. Human-led reasoning and targeted named AI tasks suffice; no separate risk agent, legal engine or probabilistic risk platform. Preserve stable document/config, source-anchor/index, review, estimation and orchestration contracts to extend later without re-platforming.

### 17.2 Extension contracts (required now, implementations deferred)

| Deferred capability | Foundation that MVP shall preserve |
|---|---|
| Rich UI, public API or integrations | Thin MVP reviewer workspace; validated domain operations independent of Dagu, shared read/write interfaces, exports separate content/calculations from formatting |
| New conversion formats | Stable original source IDs, converted representation/anchor coverage and uncertain regions; AI interpretation has separate typed requirement/fact records |
| Full-text, embedding/similarity, hybrid retrieval and learned ranking | Stable source fragments, locators, bid-local tags/section mappings, exact relationships, retrieval interface and manifest; no search engine dependency in MVP |
| More sophisticated validation triggering and advanced caching | Versioned recipes/rules, exact context fingerprints, model/prompt identity, evaluation and token telemetry |
| Alternative runtimes, reusable capability management | Task bindings with actual existing skill/prompt/model identity and common typed operation/adapter contracts; no managed skill lifecycle or reuse dependency |
| Finer-grained/overlapping question scopes or parallel execution | Stable processing scope identity and applicability selectors, deduplicated impact expansion, local input/reviewed generations, explicit prerequisites, execution IDs and snapshots, controlled writer/base revisions |
| Graph database | Stable typed directional revision-aware relationships; rebuildable index |
| Advanced scheduling/Agile/service execution | Distinct effort, duration/range/unknown, dates, calendars, capacity, milestone/decision gates and dependency records; optional WP parent hierarchy and method labels |
| Complex pricing / multicurrency | Typed cost structures, quantity/unit, currency, period, responsibility and pricing policy references |
| Historical estimates/actuals and advanced learning | Stable WP/role IDs, basis, maturity, assumptions, evidence-backed improvement proposals, approval and evaluation records |
| Automated clarification curation | Linked clarification IDs, source, owner, deadlines, status and disposition |
| Enterprise approval / multi-user access | Human identity, approval authority/scope/exact revision, RFP ownership, visibility/access separation and immutable history |

Do not build speculative plugin frameworks or services solely to satisfy these contracts. Direct implementations are enough if the records, meaning and boundaries remain stable.

### 17.3 Deferred capabilities

Rich collaborative UI, public API and integrations, advanced document conversion/automatic amendment recognition, automated full-text, vector/hybrid/learned retrieval and ranking, advanced validation scoring and cache optimisation, automatic policy optimization, fine-grained caches, parallel processing, graph infrastructure, advanced resource leveling/agile/managed-service planning, complex commercial models, sophisticated historical calibration and multi-agent curation. Add only when observed need justifies investment. No deferred capability may be a prerequisite for completing or responsibly terminating a bid, selectively revising it, or improving context selection under human governance. Advanced contract analysis, stochastic exposure modelling and automated risk underwriting are deferred; human-reviewed source/authority and deterministic scenario sensitivity suffice for MVP.

## 18. Open design decisions for stakeholder review

1. Initial RFP vertical, representative data set, languages, input/output formats and client templates.
2. Scope/authority precedence by subject, client amendment handling and named owners for solution, responsibility and factual conflict decisions.
3. Role taxonomy, rate-card ownership, estimation method/ranges, productive capacity/calendar and commercial policies.
4. Approval roles and thresholds (what a human must review for each answer vs section vs estimate; final submission authority).
5. Model profiles, context and validation budgets, acceptable retrieval recall/quality and benchmark cohort.
6. Storage boundaries for confidential source files, Git strategy, retention, tenant/access separation, whether to use shared filesystem.
7. Dagu version, artifact retention, concurrency, operational environment and subscription/worker authentication strategy.
8. Bid-level scheduling time buckets, calendar, available staffing inputs and warning thresholds. Identify exceptions needing a later scheduling capability rather than expanding MVP by default.
9. Whether estimates are client-facing or internal only, and desired commercial deliverable formatting.
10. How to accept human edits to approved documents (branch/PR or equivalent gate); source evidence validation and exception handling.
11. Metrics targets and when to use additional small-model calls or embeddings; section change/feedback trigger thresholds and rules for exact verdict reuse.
12. Thin application-owned review UI stack, human identity and protected decision implementation; which richer UI and integrations are necessary after MVP. Dagu native approval gates are not the selected human decision path.
13. Initial discovery-led/mixed pilot cases, uncertainty/maturity labels, bound and qualification policy, bid-time vs authorized delivery-time decision criteria, estimate range/capacity approaches and decision-gate acceptance.
14. Task-specific context budgets, bootstrap chunk policy, semantic output review staffing, section checkpoints and revision iteration limits; determine reviewer capacity and escalation deadlines at bid setup.
15. Diagnostic investigation limits, commitment-group materiality and conservative applicability, bid-owner/commercial decision rights for eligibility/exposure/no-bid, no-bid report and explicit reopening policy. These configure the existing control contracts; they are not reasons to defer them.
16. Native Dagu harness versus thin one-invocation Claude Code adapter, based on proven context/session/configuration/structured result and subscription contracts (POC-10).
17. Precise recoverable publication protocol across Git/files, snapshot pointer, operational journal and verified search projection; pin implementation only after fault tests and coherent backup/restore (POC-14).

## 19. Reference implementation notes

These are documentation references for capabilities discussed, not certifications of an implemented system. Pin and test the actual runtime.

- Dagu orchestration/control flow: https://docs.dagu.sh/writing-workflows/control-flow
- Dagu child workflows: https://docs.dagu.sh/writing-workflows/sub-dags
- Dagu data and variables: https://docs.dagu.sh/writing-workflows/data-variables
- Dagu named outputs: https://docs.dagu.sh/writing-workflows/outputs
- Dagu human-in-the-loop: https://docs.dagu.sh/writing-workflows/human-in-the-loop
- Dagu run/approval REST interface: https://docs.dagu.sh/web-ui/api
- Dagu user roles and licensing: https://docs.dagu.sh/server-admin/authentication/user-management
- Dagu release history: https://github.com/dagu-org/dagu/releases
- Dagu coding agent harness: https://docs.dagu.sh/step-types/harness/
- Dagu Claude Code integration: https://docs.dagu.sh/step-types/harness/claude
- Dagu approval gates: https://docs.dagu.sh/writing-workflows/approval
- Dagu artifacts: https://docs.dagu.sh/writing-workflows/artifacts
- Claude Code docs and CLI: https://code.claude.com/docs/en/cli-reference
- Claude Code memory and scoped rules: https://code.claude.com/docs/en/memory
- Claude Code prompt caching: https://code.claude.com/docs/en/prompt-caching
- Claude plan and CLI/SDK usage policy: https://support.claude.com/en/articles/15036540-use-the-claude-agent-sdk-with-your-claude-plan
- SQLite: https://www.sqlite.org/

## 20. Summary of the intended system

The responder is a bid-engineering and commitment-assessment system, not a document-writing chatbot. Early and recurrent feasibility challenge the requested commitments; a legitimate delivery-time unknown is not a licence to assume a commercially bounded outcome. A human-approved no-bid is a valid terminal outcome, with unfinished scope state preserved. Its authoritative model is a set of human-readable, versioned documents and reviewed decisions. Indexes and schedules are deterministic projections. The canonical task catalogue (§6.3) and operation inventory (§13.1) are joined by a shared runner and small typed operation interfaces (§13.2); original documents are converted, interpreted by AI and indexed only after structured checks. The execution loop is:

**RFP-first AI classification → tagged source-fragment index → code selects section candidates → AI synthesises reviewed section baseline → code prepares each fresh question from baseline and current evidence/state → targeted context check only when triggered → main agent reasoning → structural/semantic/human review → controlled publication and feedback-driven revision.**

The single derived list of scopes requiring work is the convergence mechanism for both initial and revised work. Applicable input changes and exact dependency impacts add/retain affected scopes, all affected members are reviewed and only necessary answers regenerated. Final reconciliation may reopen the same list; blocked scopes never disappear merely because no task is ready. The evolving solution envelope anchors every answer at the justified definition maturity. Discovery and deferred decisions are proposed delivery work, not assumed business definitions; material findings can replan prior and future units, scope and estimates. A single accepted answer binds the client's requirements to the responder's evidence, framing assumptions and explicit delivery impact; where applicable it links to canonical work, roles and effort. Canonical work packages link those commitments to dependencies, capacity, timeline and commercial price. Recorded upstream dependencies can be traced downstream, and known affected items can be revised without a full model pass over the RFP. New relevance is a separate candidate search and review problem. Delivery and commercial feasibility feed back into governed solution changes, not independent revisions to promises.

The MVP corrects current-bid evidence and context mappings through explicit, evidence-backed human authority and targeted impact handling. Reusable learning, held-out learning evaluation and promotion are deferred; the model and task configuration do not learn from bid feedback. Context selection and measurable answer quality remain MVP release requirements.

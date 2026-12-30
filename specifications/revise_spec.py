from pathlib import Path
p=Path('RFP-Responder-Specification.md')
s=p.read_text()
def replace(a,b):
    global s
    if a not in s: raise ValueError(a[:100])
    s=s.replace(a,b,1)
def section(start,end,body):
    global s
    a=s.index(start); b=s.index(end,a+len(start)); s=s[:a]+body.rstrip()+'\n\n'+s[b:]
replace('**Version:** 0.1 — proposed implementation baseline','**Version:** 0.2 — reviewed implementation baseline, proposed for stakeholder sign-off')
replace('**Status:** For stakeholder review','**Status:** Adversarial review changes incorporated; for stakeholder sign-off')
replace('Build a document-first, human-governed agentic system','Build a solution-driven, document-first, human-governed agentic system')
replace('The system shall decompose the RFP into sections','The system shall establish one shared solution baseline before detailed response generation, and evolve it through governed decisions. The responses, delivery estimate, schedule and commercial proposal are views of that solution, not independent inventions. The system shall decompose the RFP into sections')
replace('- Document-first storage:', '- **Solution-first:** approve or explicitly accept a provisional solution baseline; resolve material conflicts and iterate when delivery or commercial feasibility exposes gaps.\n- Document-first storage:')
replace('- A deterministic context preparation task runs immediately before each answer; a lightweight model validates a compact representation when necessary.', '- A deterministic context preparation task runs immediately before each answer; a lightweight model validates a compact representation adaptively, and always for designated high-risk material unless an exact, current approved validation is reusable.')
replace('### 1.3 Terminology','''### 1.3 Revision summary

This version incorporates the adversarial review: shared solution definition, authority/conflict and compliance dispositions, clarification lifecycle, responsibilities, approval rights, estimation maturity and impact classifications, feasibility iteration, simpler records and orchestration families, risk-adaptive context validation, change-set integrity, and explicitly bounded bid-level planning. The detailed v0.1 capabilities that are not essential to a first release are deferred, not discarded.

### 1.4 Terminology''')
replace('- **Work package (WP):**','- **Solution baseline:** versioned scope, architecture, operating model, bid strategy, responsibilities and approved or explicitly provisional decisions shared by all response units.\n- **Clarification:** unresolved material question requiring a business or client disposition.\n- **Work package (WP):**')
replace('2. RFP decomposition, section planning, question classification and generation ordering.', '2. Shared solution definition, clarification and requirements compliance; RFP decomposition, section planning, question classification and generation ordering.')
replace('7. Deterministic delivery planning, resource allocation, commercial calculation, compliance matrix and exports.', '7. Indicative delivery planning, resource allocation, commercial calculation, feasibility review, compliance matrix and exports.')
replace('- Perfect semantic retrieval or guaranteed complete causal provenance from an LLM is not assumed.', '''- No detailed resource-loaded project execution schedule, resource optimizer or advanced scheduling dependency support is required for MVP. Bid-level planning includes basic reproducible finish-to-start sequencing, milestones, role effort and capacity warnings.
- No separate physical file for every small record, graph database, elaborate semantic ranking, mandatory small-model call for every question, or automatic learning from every minor error is required.
- Complex volume pricing, multi-currency optimization, automatic estimation calibration and historical data integration are later extensions.
- Perfect semantic retrieval or guaranteed complete causal provenance from an LLM is not assumed.''')
replace('| Ingestion and planning | Normalize input, extract typed entities, classify units and plan dependencies | Deterministic parsers plus Claude Code |','| Ingestion and solution planning | Extract requirements, define shared solution, classify units and plan dependencies | Deterministic parsers plus Claude Code and human decisions |')
replace('    C --> D[Versioned document repository]','    C --> S[Shared solution definition and clarification]\n    S --> D[Versioned document repository]')
replace('    I --> J[Commercial calculation and document exports]','    I --> J[Commercial calculation]\n    J --> V{Feasibility review}\n    V -->|Solution revision proposed| S\n    V -->|Approved baseline| X[Document exports]')
replace('Dagu coordinates components but does not own business state.', 'The component names are responsibilities, not a requirement for separate services. A single local application/CLI with cohesive modules is preferred for MVP. Dagu coordinates meaningful execution stages but does not own business state.')
section('### 4.1 Proposed directory layout','### 4.2 Common metadata contract','''### 4.1 Proposed document-first layout

Use separate documents for substantial independently reviewed content; use structured registers for small homogeneous records. Stable record IDs and revisions are independent of physical file granularity. This is a recommended starting layout, not a requirement to create every file/folder in every bid.

```text
rfp-workspace/
├── knowledge/
│   ├── capabilities.md
│   ├── guidelines/
│   ├── lessons.yaml
│   ├── estimation/
│   └── taxonomy.yaml
├── rfps/RFP-001/
│   ├── RFP.md
│   ├── SOLUTION.md
│   ├── inputs/                 # protected originals
│   ├── sources.yaml            # source/fragment locator records
│   ├── requirements.yaml
│   ├── assumptions.yaml
│   ├── clarifications.yaml
│   ├── decisions.md
│   ├── context/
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
│   ├── baselines/
│   └── output/
├── workflows/
├── context-recipes/
├── prompts/
├── schemas/
├── scripts/
└── .system/
    ├── index.sqlite
    └── executions/
```

A document can contain multiple indexed records with stable record IDs and record versions. Split a register only when independent editing/review, access control or size justify it. Use concise Markdown for human-facing rationale and YAML for small typed records. Do not duplicate the same authoritative fact/estimate across files. The approved knowledge library is globally reusable only where authorized; client-confidential knowledge stays RFP-scoped. The index is rebuildable. Git preserves version history; an approved baseline pins exact record revisions, source hashes and document content, not a moving branch name.''')
replace('Every authoritative document has YAML frontmatter (or equivalent validated YAML/JSON for purely machine-oriented records), plus human-readable Markdown body where applicable. Persist:', 'Every authoritative record is stored in YAML frontmatter, a structured register, or equivalent validated YAML/JSON, with human-readable Markdown where useful. Logical entities below are types within a small set of documents/registers, not separate services or physical files. Persist:')
replace('| Requirement | exact wording, source fragment, mandatory/desirable, category, acceptance criteria, trace to response units |','| Requirement | exact wording, source fragment, mandatory/desirable, category, acceptance criteria, evaluation weight if supplied, compliance disposition, commitment type, trace to response units |\n| Solution baseline | architecture, components, scope/exclusions, responsibilities, win themes, commitments, alternatives, constraints, decisions, approval status |\n| Clarification | question, source/affected items, materiality, owner, due date, status, proposed fallback assumption, client reply/source and disposition |')
replace('| Work package | deliverables, effort by role, assumptions, contributors, phase, duration, delivery dependencies, external prerequisites |','| Work package | deliverables, responsibility, cost treatment, effort by role, estimate maturity, assumptions, contributors, phase, duration, delivery dependencies, external prerequisites |')
replace('The canonical quantitative estimate lives in the unique work package,','The response references the current solution baseline and any specific solution decisions, and records compliance disposition and commitment type per requirement. The canonical quantitative estimate lives in the unique work package,')
replace('Every answer explicitly declares whether it creates new work, references shared work, covers an existing capability with no incremental work, or needs estimation clarification.', 'Every answer explicitly declares its delivery/commercial impact: new WP, shared/reused WP, incremental effort, no incremental work, or unresolved estimation. A role effort view is included where applicable; no effort is invented merely to populate an answer.')
section('### 5.2 Processing','## 6. Context engineering','''### 5.2 Business lifecycle and readiness gates

1. Understand opportunity: register and classify original sources; extract requirements, submission rules, evaluation criteria and constraints, facts, provisional assumptions, contradictions and gaps.
2. Define proposed solution: establish coherent architecture/scope, operating and delivery approach, responsibilities, differentiators and material commitments; review against mandates. Record unresolved alternatives.
3. Plan response: decompose into sections/content units, map every requirement to units or explicit gap, retain original wording/order and expected output, classify topics and retrieval metadata once, and plan generation prerequisites.
4. Generate response units against the accepted or explicitly provisional shared solution definition; stage suggested changes rather than independently changing it.
5. Consolidate assumptions and canonical work packages, estimates and delivery dependencies.
6. Review delivery and commercial feasibility against agreed solution, constraints, deadline and budget. If infeasible, propose a bounded solution, scope, staffing or assumption change; a human authorized for that change chooses disposition. Revisit affected units/estimates and recalculate. An infeasible unresolved baseline cannot become approved merely because generation succeeded.
7. Reconcile requirements, evidence, technical commitments, estimates, schedule, assumptions and price. Obtain authorized approval.
8. Assemble client-format outputs from one immutable baseline and obtain final submission approval. Preserve previous baselines.

Each stage has an owner, readiness checks, draft/approved status and visible blockers. Independent work may proceed on clearly identified provisional inputs, but material unresolved items block the corresponding commitment or final approval.

### 5.3 Shared solution definition

SOLUTION.md is the governing solution view; it is not a second RFP answer. It should be concise with linked approved decisions and components rather than an ever-growing prompt. Include:

- solution objectives, evaluation criteria, promised outcomes, differentiators and win themes;
- scope, exclusions, alternatives and constraints; functional/technical architecture, components, integrations, non-functional requirements, deployment and operating model;
- delivery approach, phases and responsibility boundaries; customer, responder, third-party and shared responsibilities;
- commitments vs existing verified capabilities vs optional/proposed capabilities and qualifications;
- key decisions and assumptions, open issues and feasibility limits.

The solution is proposed by a planning agent and reviewed by the bid owner/architect before detailed generation. It can be accepted as provisional with explicitly recorded limits. Material changes require authorized approval of an exact change set and create a new solution revision. A response agent elaborates the shared solution, flags mismatches and proposes improvements; it does not silently choose another technology or delivery approach. The index links solution decisions/components to answers, WPs and schedule/price. Revise only relevant downstream units as appropriate. Cross-section reconciliation checks that all units describe one coherent solution.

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

### 5.6 Client clarification register

Create a clarification candidate when a requirement, evidence, scope, responsibility or assumption is ambiguous. A record includes stable ID, originating requirement/answer, exact question, duplicate links, impacts (solution/scope/time/cost), materiality, owner, client clarification deadline, proposed fallback assumption and status (candidate, approved-to-ask, sent, answered, resolved, closed-with-assumption, withdrawn).

Programmatic consolidation and targeted agent review may merge duplicates; a human approves externally sent questions. Client response is ingested as a new source with authority/supersession metadata. The owner resolves or escalates the affected decision/assumption and triggers indexed change impact. No automatic external sending. At deadline, an authorized owner may accept a clearly qualified assumption, conditional price or deviation, or leave it blocking; never mark unresolved information confirmed simply because time expired.

### 5.7 Responsibility allocation

Use a lightweight responsibility register or fields on solution components/WPs/assumptions: responder, client, third party, shared, or to be confirmed; identify accountable owner and acceptance/handoff responsibilities. Price only responder-borne work and costs under the selected commercial policy; client prerequisites are modeled as dependencies/milestones rather than responder labour. Shared responsibility must state split and effort basis; uncertainty generates clarification or provisional assumption.

''')
replace('4. Question: exact prompt, mandatory requirement and dependency IDs, expected response format, relevant facts and evidence, applicable estimation patterns/roles.', '4. Question: exact prompt, mandatory requirement and dependency IDs, relevant solution decisions/component references, compliance and commitment context, output format, evidence, applicable estimation patterns/roles.')
replace('2. Load mandatory context (mandates, question, output contract, explicit requirements/dependencies, mandatory scoped rule).','2. Load mandatory context (mandates, question, relevant solution baseline decisions, output contract, explicit requirements/dependencies, mandatory scoped rule).')
replace('semantic_validation:\n  enabled: true\n  model_profile: lightweight','semantic_validation:\n  mode: adaptive\n  always_for: [contractual_commitment, security, sla, commercial, material_conflict]\n  model_profile: lightweight')
replace('8. Run or reuse lightweight semantic validation;', '8. Apply risk/novelty policy: proceed after deterministic checks for routine, low-risk, sufficient context where allowed; reuse an exact current validation where appropriate; otherwise run lightweight semantic validation (required for designated high-risk items and new/conflicting/uncertain context);')
replace('Statuses: valid, incomplete/retry, conflict/escalate, validation_failed.', '''Context sufficiency comprises separate mandatory completeness (all required inputs), optional relevance, evidence sufficiency for material claims, and unresolved gaps. Classify validation as not_required (policy and checks recorded), valid, incomplete/retry, conflict/escalate, validation_failed. High-risk changes in solution, security, contractual/SLA or commercial context require current semantic validation and applicable human review; no unconditional approval with missing mandatory evidence. Cached validation is valid only for exact current inputs/policy and authorization. A low-risk skip never waives later business quality checks.''')
replace('The execution shall produce structured output containing:', 'The execution shall produce structured output containing (always referencing the governing solution version and relevant decisions):')
replace('- client-facing narrative or typed content block, with requirement coverage and exact factual claim/evidence links.', '- client-facing narrative or typed content block, with per-requirement coverage and compliance disposition, commitment type, and material factual/contractual claim evidence links; generic explanatory prose does not need claim-by-claim attribution.')
replace('- scope activities, deliverables and work-package references or candidates; explicitly identify no incremental work where applicable.', '- scope activities, deliverables, responsibilities and work-package references or candidates; declare new, reused, incremental, no incremental work or unresolved effort.')
replace('- unresolved questions/clarifications, unsupported claims, unknowns, conflicts and proposed findings/learnings.', '- unresolved questions/clarifications, unsupported claims, unknowns, conflicts, proposed changes to solution/assumptions/knowledge and proposed findings/learnings.')
replace('A successful LLM exit is not an accepted answer. Publication, scope approval and commercial approval are separate decisions.', '''A successful LLM exit is not an accepted answer. Three gates govern acceptance:

| Gate | Checks | Consequence |
|---|---|---|
| Structural | Schema, identifiers, references, units/format and totals | Reject or bounded repair |
| Semantic | Grounding, compliance disposition, consistency with shared solution, relevant assumptions, evidence sufficiency, conflicts | Targeted review or revision; block unsupported unconditional commitments |
| Business | Customer objectives, evaluation alignment and differentiation, commercial/schedule alignment, acceptance of deviations and commitments | Authorized owner decision or provisional draft only |

The answer quality rubric covers correctness/evidence, compliance, solution coherence, commercial scope, client relevance, supplied evaluation criteria, differentiation, completeness of assumptions/risks/dependencies, and required presentation/length. Record pass/issue/not-applicable and severity with reviewer evidence; do not optimize for token savings at the expense of answer quality. Structural and semantic checks do not replace business approval.''')
replace('Stage draft outputs and derived entity changes for schema validation. Persist via a controlled writer transaction/atomic revision bundle; ensure answer, dependency edges and candidate outputs are consistent before making the revision visible.', '''Every completed question execution yields a self-contained proposed change set: base revisions and solution snapshot, draft answer revision, reference changes, proposed assumption/WP/clarification/decision/learning changes, operational state changes and validation/approval requirements. It must not pretend candidates are accepted facts or commercial commitments. A controlled writer validates the whole change set, checks base revisions and applies only authorized changes. The accepted bundle becomes visible as one logical document revision set; subsequent units never observe a half-updated section. On interruption, resume or discard staged changes, not partial publication. Material changes requiring approval remain staged for independent review. This is a consistency contract; exact transaction/storage implementation is deferred.''')
replace('### 8.3 Scope and improvement policies','''### 8.3 Decision rights and approval boundaries

| Change | Default authority and behavior |
|---|---|
| Draft answer, execution finding, candidate WP/assumption/lesson | Agent may stage or record automatically; visible as draft/provisional, not authoritative |
| Non-material wording or presentation edit | Designated editor, policy-configurable review; no claim/scope change |
| Material solution, scope, responsibility or client interpretation | Bid owner plus relevant domain/delivery/contract authority; explicit decision |
| Framing assumption/clarification disposition | Named business owner; client confirmation where required, otherwise authorized qualification |
| Accepted fact, permanent guideline, lesson, estimation or retrieval rule | Mandatory human approval before promotion, including deletion |
| Compliance deviation, SLA/contractual commitment | Authorized bid/commercial/legal/domain reviewer as applicable |
| Canonical estimate / delivery plan | Delivery owner review; maturity state recorded |
| Price/rate/contingency or commercial exception | Commercial owner approval |
| Submission | Bid owner final approval of exact immutable baseline; no autonomous external submission |

Approval governs promotion into authoritative state, not creation of every draft artifact. Material changes cannot inherit unrelated previous approval. Pending review need not block independent draft generation, but dependencies that require an authoritative decision remain gated or explicitly conditional. Define owner and required approval roles during bid setup; do not invent client consent.

### 8.4 Scope and improvement policies''')
p.write_text(s)

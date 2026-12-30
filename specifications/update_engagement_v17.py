from pathlib import Path
import re
S=Path('RFP-Responder-Specification.md'); L=Path('RFP-Responder-LLD.md')
s=S.read_text(); l=L.read_text()
a,h=s.split('> **Historical walkthroughs',1); hist,b=h.split('### 16.6 Acceptance delta',1)
def repl(t,old,new):
 assert old in t,old[:150]
 return t.replace(old,new,1)
def row(t,first,new):
 t,n=re.subn(r'^\| '+re.escape(first)+r'[^\n]*',lambda _:new,t,count=1,flags=re.M)
 assert n==1,first
 return t
def before(t,head,body):return repl(t,head,body.strip()+'\n\n'+head)
a=repl(a,'**Version:** 0.16 — context-affinity partitioning and shared foundational context','**Version:** 0.17 — RFP-level engagement classification and solution-design boundaries')
a=repl(a,'**Status:** v0.16 revised specification; prior v0.14 reference evidence retained as historical; v0.15 and v0.16 tests specified but not executed; actual runtime, semantic, human and pilot validation outstanding.','**Status:** v0.17 revised specification; prior v0.14 reference evidence retained as historical; v0.15–v0.17 tests specified but not executed; actual runtime, semantic, human and pilot validation outstanding.')
a=repl(a,'v0.16 formalises context-affinity partitioning','v0.17 simplifies engagement classification to one RFP-level set of applicable types with rationale, drives AI-04 instructions deterministically, separates business/technical solution design from delivery and commercial ownership, and adds acceptance conditions (§16.8). No workstream-level classifier or new agent/service. v0.16 formalises context-affinity partitioning')
a=repl(a,'- **Solution envelope / current solution baseline:** versioned shared direction, constraints, commitments, proposed components, maturity, bounded assumptions, discovery needs and approved or explicitly provisional decisions. Approval of a bounded direction is not approval of a fully defined solution.','- **Solution envelope / current solution baseline:** versioned business and technical design only (where applicable), including direction, scoped components/definitions, constraints, maturity, assumptions, unknowns and design decisions. References delivery and commercial artifacts but does not own them. Approval of a bounded direction is not approval of a fully defined solution or an offer.\n- **Engagement classification:** one RFP-level set of applicable engagement types and concise evidence-based rationale; drives solutioning instructions, not processing sections, delivery workstreams or design maturity.')
a=before(a,'### 0.6 Bid-local improvement','''**Product boundary:** solution design comprises business design (capabilities, requirements, processes, functional behaviour and operating model where applicable) and technical design (components, architecture, data, integration and technology where applicable). Delivery design owns discovery/definition/implementation activities, execution responsibilities, canonical WPs, estimates, dependencies and timeline. Commercial owns rates, price, contractual conditions, qualifications and commitment feasibility. These areas exchange versioned references and findings bidirectionally; delivery or commercial constraints can trigger solution reconsideration without becoming part of solution design.''')
a=row(a,'RFP |','| RFP | Client, deadline, mandate references, delivery constraints, evaluation criteria, RFP-level engagement profile reference, processing lifecycle and bid disposition, linked decision/approval/snapshot, next review trigger |')
a=row(a,'RFP profile |','| RFP profile | Objectives, domain/industry, RFP-level engagement type set, concise rationale with source refs and unresolved classification issues, major known definitions/unknowns, capabilities, evaluation priorities, intake source refs, owner, revision/status |')
a=row(a,'Solution envelope |','| Solution envelope | Business design and technical design (as applicable), scoped identified components/definitions and independent maturity, design objectives/constraints/options, design assumptions, unknowns, deferred design decisions, evidence and approval status; links to discovery objectives, delivery and commercial/commitment artifacts without duplicating their authority |')
a=a.replace('linked client output locations, engagement characteristics, explicit typed generation prerequisites','linked client output locations, explicit typed generation prerequisites')
a=repl(a,'2. **Form initial solution envelope:** classify engagement characteristics per RFP/workstream (defined implementation, discovery-led implementation, business transformation/consulting; combinations permitted). Propose direction, scope boundaries, responsibilities, discovery objectives, assumptions, bid-time blockers and intentionally deferred decisions. Do not invent detailed design.','2. **Form initial solution envelope:** use the reviewed RFP-level engagement classification from AI-02 (§5.2.1) to resolve AI-04 instructions/skills programmatically. Propose business and technical direction only where applicable, design scope/boundaries, uncertainties and deferred definitions/decisions with relevant links. Do not invent detailed design or produce the delivery plan/price in this task.')
# Replace the narrow subsection with updated classification.
start=a.index('### 5.2.1 Compact RFP profile')
end=a.index('### 5.2.2 Early',start)
a=a[:start]+'''### 5.2.1 Compact RFP profile and engagement classification (bootstrap contract)

RFP.md or a small structured record includes a human-correctable profile with stable ID/revision, domain/industry, business objectives and source anchors, **one RFP-level classification** (one or more of the three types below), a concise evidence-based rationale explaining the nature/mix of the engagement, major known definitions/unknowns, required capabilities/topic seeds, client evaluation priorities and eligibility constraints, known scope bounds, owner and review status. Use explicit unknown values; never infer client priorities as facts. AI-02 proposes this classification in its first primary-RFP interpretation/consolidation pass, before supporting input classification. Supporting sources and clarifications can refine it. Human reviews/corrects it through the existing profile/plan review; material unresolved ambiguity is a finding for owner disposition before ordinary AI-04 binding, not a silently chosen default.

| Type | When applicable | AI-04 business design objective | AI-04 technical design objective |
|---|---|---|---|
| Defined implementation | Client has substantively defined what must be implemented | Understand/validate supplied business definitions; identify gaps, preserve client authority | Propose technical solution against defined requirements and constraints; detail only where evidence permits |
| Discovery-led implementation | Important business definitions/requirements are to be produced during engagement | Identify known capabilities, boundaries and definitions still required; leave unknowns explicit | Indicative architecture/options, constraints and dependencies on future business definitions; do not invent those definitions or assume scope by assertion |
| Business transformation / consultancy | Primary purpose includes business design/advice, not necessarily software implementation | Propose justified business direction, processes/operating model or definitions to produce, at appropriate maturity | Include only the technical design necessary for agreed scope; explicitly not applicable or unresolved where appropriate |

A mixed RFP has multiple applicable types plus a short narrative explaining the mix (e.g. defined legacy migration alongside discovery-led onboarding); no workstream IDs, workstream-level types, per-section classification or new taxonomy is required. Classification describes what is procured, not how the response is partitioned. Do not create type combinations as new categories. Business and technical maturity can vary independently across individual design elements: a mandated technology may be defined while business processes are unknown. A single type is not proof every element is defined, and classification does not determine commercial eligibility.

The effective reviewed profile is a mandatory AI-04 input. Code selects the base solutioning prompt plus the configured instruction and applicable existing skill additions for all selected types in one deterministic binding, deduplicating repeated material; pass the rationale and relevant evidence as data. The agent applies instructions to the actual scope and maturity evidenced, not uniformly to every element of a mixed RFP. Explicit authority and no-invention constraints take precedence; if applicable instructions conflict materially or exceed a required budget, surface a configuration/owner issue rather than silently apply one type or call another model to route. No additional classifier or solutioning invocation simply because multiple types apply.

Changes to the classification or material rationale after supporting evidence/clarification are staged and approved under existing profile/plan authority. Re-resolve the binding and reconsider the affected design under the current evidence, using existing applicability and dependency links to identify scopes for potential review; a classification change itself is not a request to regenerate every answer. A relevant profile/authority/binding change invalidates incompatible pending executions; actual design changes propagate to delivery and commercial dependents via OP-X and the same worklist. Preserve historical bindings and no-effect dispositions. If the affected scope is unclear, conservatively review the authorised RFP scope. Cosmetic wording/no-effect changes need no model call. No separate workstream classifier, registry or task router beyond existing task configuration.

The profile remains a compact selection aid, not a duplicate solution or independent knowledge store. Before normalized requirements and section tags exist, use available profile fields, source headings and operator seeds to select bounded existing configured skills/explicitly linked guidance. No automated text/semantic lookup or shared knowledge infrastructure.

'''+a[end:]
start=a.index('### 5.3 Shared solution envelope')
end=a.index('### 5.3.1 Assumption semantics',start)
a=a[:start]+'''### 5.3 Shared solution envelope and progressive definition

SOLUTION.md remains one concise governing view of **business and technical solution design**, with individually identified components, design decisions and relevant links (not a second proposal or a monolithic prompt). Neither dimension is compulsory when clearly outside the engagement. Preserve separate business/technical applicability and maturity; do not create an additional design platform.

| Area | Owns | Relationship to solution design |
|---|---|---|
| Business design | Capabilities, functional behaviour, business processes, operating model, business requirements/definitions where applicable | Part of solution design; may be supplied, proposed, unresolved or deferred |
| Technical design | Architecture, technical components, integrations, data and technology constraints/options where applicable | Part of solution design; may depend on business definitions or be independently mandated |
| Delivery design | How to discover/define/design/develop/implement/release, execution/approval responsibilities, canonical WPs, role effort, dependencies and schedule | Separate artifacts (§§10–11); consume solution inputs and link discovery deliverables/gates to unresolved design definitions; feasibility may trigger design change |
| Commercial proposal | Pricing, rates, contractual commitments/qualifications, exposure and offer eligibility | Separate commercial and decision records (§§5.2.2,12); reference solution and delivery bounds; terms/feasibility may trigger design change |

The envelope summarises evidenced design objectives and known constraints, agreed/proposed business and technical direction, alternatives, assumptions that bound design, unknowns/contradictions, intentionally deferred design definitions and decisions, and unresolved design blockers (linked to source, owner and affected sections). Reference relevant discovery objectives, commitment assessments, WP or commercial decisions where useful; do not redefine or duplicate their canonical contents. Distinguish business operating-model responsibilities from project execution/acceptance responsibilities; distinguish a business/technical scope boundary from the legal/price effectiveness of a qualification. A constraint originating in delivery/commercial terms may constrain the design through a link without being owned by the design.

Assess definition maturity of each relevant **business or technical** element (unknown, hypothesis, bounded/indicative, defined), with evidence and design scope, independently of other elements and approval status. An approved bounded proposal is not a defined solution; a technology mandated by the client may be defined while the business process is unknown. Use explicit not-applicable status for a genuinely excluded design area; absence of evidence is not not-applicable. No mandatory workstream or per-section engagement classification. Distinguish a fact from an assumption, and an unknown intentionally to be defined during execution from an unresolved bid-time blocker. Do not manufacture assumptions to substitute for undefined business processes. For example, identify an approved future-state onboarding process as a required future business definition, linked to a discovery objective; delivery design proposes workshops and estimates the work, rather than inventing the future process.

AI-04 proposes the initial envelope using the RFP-level classification and reviewed evidence. Human approves its bounded direction; subsequent answers can elaborate, consume or challenge scoped business/technical elements and propose material changes. Material design scope, business definition, architecture or design assumption/uncertainty change requires authorised decision on an exact candidate; ordinary non-material elaboration may be staged under existing policy. A related delivery/commercial change is handled in its own records and approval boundaries, coordinated through dependencies; no automatic commercial commitment from design approval. Index component/decision/assumption/discovery IDs and revisions independently of the envelope file so only affected work is reopened. Cross-area findings can trigger OP-X or AI-04 reconsideration through the existing worklist, never a new design/feasibility queue. A provisional solution does not authorize use of pending durable knowledge; feedback and proposals remain distinct from approved facts.

'''+a[end:]
a=row(a,'AI-02 RFP profiling |','| AI-02 RFP profiling | Extracted records/coverage and gaps, source anchors, mandates, existing profile on revision | Business concepts, response format/order, procurement nature and evaluation priorities | Versioned profile, RFP-level engagement type set/rationale/source refs, provisional context-affinity section/topic seeds and uncertainty; human corrects material profile | standard; engagement classification |')
a=row(a,'AI-04 Solution hypothesis/evolution |','| AI-04 Solution hypothesis/evolution | Reviewed RFP-level type set/rationale, requirements/coverage, mandates, current design and authorised changes on revision, relevant open blockers/commitment refs | Deterministically selected solutioning instructions/existing skills, business and technical constraints/definitions, feedback | Candidate business/technical design envelope, scoped element maturity and decisions, unknowns/deferred definitions and linked findings; no delivery plan/price; human approves initial/material direction | reasoning; business/technical design |')
a=a.replace('when: {workstream_type: business_transformation}','when: {engagement_types_contains: business_transformation_consultancy}')
a=a.replace('effective RFP/workstream profile','effective RFP-level profile')
a=a.replace('permitted skills and profile','permitted skills and profile')
a=row(a,'OP-1.4 |','| OP-1.4 | AI-02: bootstrap/refine profile | Primary RFP extracted records and mandate; later material supporting evidence if needed | Profile including RFP-level engagement type set/rationale/source refs, provisional context-affinity sections/rationale, local tag IDs/descriptions and section-topic associations, uncertainty refs; reviewed publication; Dagu iterates OP-1.1–1.3 for supporting inputs then OP-1.5 |')
a=row(a,'OP-2.1 |','| OP-2.1 | AI-04: solution hypothesis/evolution | Reviewed engagement type set/rationale, resolved instruction/skill binding, profile, requirements, mandates, current design and authorised changes, linked commitment constraints | Candidate business/technical solution envelope only, scoped maturity, design decisions/bounds/unknowns and related findings; OP-2.2 or owner review |')
a=row(a,'AC-49 |','| AC-49 | Discovery-led RFP with undefined business processes | Business/technical envelope captures known direction, bounded assumptions and deferred definitions linked to discovery deliverables/gates in delivery records; no invented process definition |')
a=row(a,'AC-51 |','| AC-51 | Mixed defined and discovery-led RFP | RFP-level set and rationale drive deterministic solutioning binding; element-specific maturity and evidence guide design, methodology and estimate basis; no workstream classifier; approval does not imply full definition |')
a=row(a,'AC-91 |','| AC-91 | Select task configuration for business transformation vs implementation, mixed type set or critical risk | Deterministic approved variants select required/applicable skills, prompt, context recipe, model profile and schema; union type instructions/dedup, record binding/reasons, no extra routing LLM, unapproved model/API or ambient instruction fallback |')
# Insert classification change impact using existing scope rows.
a=row(a,'Solution maturity, discovery objective','| Solution maturity, discovery objective, deferred decision or uncertainty boundary changed | Locate explicit dependent units, WPs, gates and commitments plus scope candidates; replan structure or scenario when necessary; reopen affected sections, not all questions |\n| Effective RFP engagement classification/material rationale changed | Re-resolve AI-04 binding against reviewed profile, reconsider design affected by revised procurement understanding; invalidate incompatible pending execution, propagate actual design/other canonical changes to applicable scopes/dependents; no automatic blanket regeneration |')
new_ac='''| AC-142 | RFP-level classification in initial primary-RFP pass | AI-02 produces reviewed one/multiple allowed types, concise anchored rationale, uncertainty; supports all three and mixed; no formal workstream/section types or separate routing model. |
| AC-143 | Deterministic type-driven solutioning binding | AI-04 gets applicable instruction/skill additions for one or more types, dedup and exact binding with profile ref; one normal invocation, explicit conflict/missing input escalation, no silent default. |
| AC-144 | Business/technical design boundary and applicability | AI-04 outputs only applicable business/technical design, links but does not own delivery/price/commitment records; no solution detail fabricated for consulting-only or undefined work. |
| AC-145 | Independent element maturity and authority | Defined technology with undefined business processes, indicative design or not applicable explicitly represented; evidence and separate approvals, no forced uniform maturity or invented definition. |
| AC-146 | Approved classification change and impact | Refine defined → mixed/discovery-led on late evidence; rebind AI-04, review affected design and dependent scopes/WPs/scenario via existing indexed links; stale execution refused, unrelated/no-effect dispositions preserved. |
| AC-147 | Uncertain or conflicting initial classification | Missing evidence or conflicting material instructions produce explicit review/blocker, not implicit classification or a fabricated solution; same gate corrects/authorises limited diagnostic path. |'''
a=re.sub(r'(^\| AC-141 \|[^\n]*\n)',lambda m:m.group(1)+new_ac+'\n',a,count=1,flags=re.M)
# Retained historical walkthroughs unchanged; clarify scope of historical evidence.
h='> **Historical walkthroughs'+hist
h=h.replace('shared knowledge, cross-bid learning, imported skills or version-managed skills. Current MVP requirements and test adaptations are in §§0–15, 16.6 and 17.','shared knowledge, cross-bid learning, imported skills, version-managed skills, workstream-level engagement classification or conflation of solution and delivery/commercial ownership. Current MVP requirements and test adaptations are in §§0–15, 16.6–16.8 and 17.',1)
b='### 16.6 Acceptance delta'+b
b=before(b,'## 17. Implementation phases','''### 16.8 Engagement classification and solution-design boundary acceptance delta (v0.17)

These additional test cases specify inputs and expected results, not executed tests. Reuse existing intake, profile review, AI-04, scoped design, plan, approval, feedback and impact contracts. No workstream classifier or new module. The capability-oriented scenario (§16.7) remains structurally valid with a single discovery-led (or explicitly justified mixed) RFP classification.

| Test / AC | Sample input | Required observation |
|---|---|---|
| ET-01 / 142–143 | Three primary RFP variants: implement an already specified workflow; discover/define processes then implement; produce future operating model only | AI-02 proposes respectively defined implementation, discovery-led implementation, business transformation/consultancy with evidence/rationale before supporting classification; review profile; deterministic AI-04 binding has relevant configured instructions/skills, no separate classification/routing call. |
| ET-02 / 142–145 | Defined legacy migration plus discovery-led customer onboarding, both in same RFP; client mandates platform, business process undefined | One RFP profile set of both types and concise explanation, same processing sections/tags, one combined deterministic AI-04 binding with duplicate instructions removed; preserve migration definitions, platform defined and onboarding process unresolved; no formal workstream classification or invented business scope. |
| ET-03 / 144–145 | Consultancy seeks business operating model, explicitly excludes technical implementation; delivery still requires workshops, BA/consultant estimates and price | Business design applies, technical design explicitly not applicable with rationale; AI-04 does not fabricate architecture, WPs, schedule or price; later delivery/commercial records own these and link business design. |
| ET-04 / 146 | AI-02 initially defined implementation; supporting annex or late clarification reveals significant business definition during execution; approved revised classification/rationale during active bid | Current profile revision changes, AI-04 binding and affected design reconsidered; old incompatible attempt rejected; design unknowns/decisions scoped and linked; dependent delivery/commercial reviewed; unchanged unrelated answer retained with disposition. Rejected proposal/no-effect wording leaves active configuration/effective scope unchanged. |
| ET-05 / 147 | Missing source evidence makes type unclear; mixed instructions are materially inconsistent, or mandatory instruction set over budget | Explicit owner/configuration blocker or authorised limited diagnostic path; no silent default, extra routing model, hidden split or silently dropped mandatory instructions; resolve through existing review and task limits. |
| ET-06 / 143–146 | Defined technology with unresolved future process, commercial review flags fixed price and unlimited rework; design option approved, offer terms not approved | AI-04 records design direction/uncertainty and references to other records; discovery work/role effort, gates and exposure remain owned by delivery/commercial; design approval does not imply effective qualification or eligible unconditional offer; authorised changes propagate by existing links. |

Adapt historical reference fixtures and companion executable tests before claiming v0.17 coverage. Semantic model quality, correct binding and approval require actual runtime evidence. Keep one RFP classification; any future finer-grained taxonomy requires demonstrated need and explicit scope change.''')
b=repl(b,'Context-affinity partitioning and explicit reviewed foundational baseline reuse are included in the existing source/context and worklist foundation; no new execution subsystem.','Context-affinity partitioning, explicit reviewed foundational baseline reuse and one RFP-level engagement classification driving business/technical solutioning are included in the existing source/context/task/worklist foundation; no workstream classifier or new execution subsystem.')
# Add to existing POC-10 (not new POC)
b,n=re.subn(r'(^\| POC-10 \|[^\n]*?) \|$',lambda m:m.group(1)+' Verify RFP-level single/mixed-type instructions and exact AI-04 binding, no routing invocation; conflict/missing input blocks. |',b,count=1,flags=re.M);assert n==1
s=a+h+b
# LLD
l=repl(l,'**Version:** 0.3 — context-affinity partitioning and foundational context dependencies','**Version:** 0.4 — RFP-level engagement classification and solution-design boundaries')
l=l.replace('v0.16','v0.17')
l=repl(l,'**Acceptance baseline:** specification v0.17 §§16.6–16.7; prior fixture/replay suite (schema 2) is historical pending adaptation; 141 AC anchors, 14 PoCs. New PT-01–10 are specified, not executed.','**Acceptance baseline:** specification v0.17 §§16.6–16.8; prior fixture/replay suite (schema 2) is historical pending adaptation; 147 AC anchors, 14 PoCs. PT-01–10 and ET-01–06 specified, not executed.')
l=row(l,'RFP / profile |','| RFP / profile | Mandate, objectives, RFP-level type set/rationale, evidence refs/uncertainty, topic/section seeds, deadline, lifecycle, authorised disposition | RFP.md |')
l=row(l,'Solution / fact / assumption / decision |','| Solution / fact / assumption / decision | Business/technical design element type, scope, maturity, source refs, effective status, authority, rationale, bounds, uncertainty, triggers; assumption internal vs client authority; links to delivery/commercial ownership | SOLUTION.md and existing registers |')
l=before(l,'### 3.3 Response planning contract','''### 3.2.1 RFP-level engagement classification

AI-02 returns one compact profile field family in the primary RFP consolidation pass (before supporting input classification). Code validates allowed values and canonical source refs, not semantic correctness. Example, initial LLD wire shape:

~~~yaml
engagement_types: [defined_implementation, discovery_led_implementation]
engagement_rationale: "Migration is specified; onboarding business definitions are to be produced during delivery."
engagement_evidence_refs:
  - {id: FR-MIG-01, revision: 1}
  - {id: FR-ONB-03, revision: 1}
classification_review_state: proposed
classification_findings: []
~~~

Allowed set values: defined_implementation, discovery_led_implementation, business_transformation_consultancy. No mixed enum; combination is a set. No workstream ID/classification record, section-level type, type-to-tag mapping or additional dimension of scope. Normalize/dedup in fixed order; at effective reviewed classification require nonempty set and rationale/evidence basis (authorised human sources/mandate permitted). A provisional unresolved classification can be empty with explicit finding, cannot silently bind ordinary AI-04; clarification/review uses existing gates and authorised diagnostic purpose if applicable. Retain the single RFP profile's stable ref, revision, owner and approval state. Reuse the AI-02 pass, not an extra LLM classifier. On material supporting evidence, AI-02/human proposes revision through existing profile review; OP-X propagates affected design/input links. Classification is independent of context partitioning and element maturity.

''')
l=l.replace('Deterministic task variants from workstream, task mode and materiality','Deterministic task variants from reviewed RFP-level engagement type membership, task mode and materiality')
l=row(l,'AI-02 |','| AI-02 | Bootstrap RFP-level engagement type set/rationale, profile/context-affinity section seeds, tag meanings and section-topic links; consolidate primary interpretation and reconcile supporting input | standard |')
l=row(l,'AI-04 |','| AI-04 | Business/technical solution design only, at justified element maturity; configured type-driven instruction/skill union, explicit design unknowns/deferred definitions and cross-area links | reasoning |')
l=l.replace('when: {workstream_type: discovery}','when: {engagement_types_contains: discovery_led_implementation}')
l=before(l,'### 5.2 Starter AI-08 configuration','''### 5.1.1 AI-04 binding and design candidate contract

Use the shared task resolver, not a new task type/router. AI-04 common instruction file and type-specific additions from reviewed static configuration, e.g.:

~~~yaml
id: AI-04
prompt: prompts/solution-design.md
model_profile: reasoning
requirements: [reviewed_rfp_profile, current_requirements, mandate]
instruction_additions:
  defined_implementation:
    instruction: prompts/solution-defined.md
    skills: [skills/technical-solution-design/SKILL.md]
  discovery_led_implementation:
    instruction: prompts/solution-discovery-led.md
    skills: [skills/discovery-and-definition/SKILL.md, skills/technical-solution-design/SKILL.md]
  business_transformation_consultancy:
    instruction: prompts/solution-business-led.md
    skills: [skills/business-design/SKILL.md]
~~~

These are illustrative config paths, not claimed existing skill files or model bindings. Implement approved files in the relevant increment, verify availability/runtime in POC-10; use existing configured skills where available. Base prompt requires business/technical only, evidence, uncertainty, linked constraints, explicit not-applicable status and no invention or authority escalation. For all reviewed types select configured additions in stable enum order, merge identical file identities/content hashes and retain provenance/reasons; apply configured common constraints once. One AI-04 invocation for a mixed RFP by default, not one per type. Context carries profile ref, type set, rationale and relevant exact source evidence alongside current design. Agent determines local applicability from evidence, not formal workstream classification. For consulting-only, technical design only as expressly required; for mixed, use relevant instructions and do not invent uniform maturity. Do not mechanically infer design applicability from types. No model selection/routing call. Missing reviewed choice/config/file, material conflicting instructions or mandatory over-budget bundle yields explicit resolution/blocker; do not drop a type or invent a skill. Normal configured escalation/authorised diagnostic routes remain.

Binding pins effective profile revision/type set, canonical input fingerprint, actual instruction paths/digests, selected existing skills/digests and selection reasons, resolved model, recipe/schema and authority. Existing manifest/receipt rules handle stale inputs. A material approved type/rationale change re-resolves binding and triggers targeted AI-04/design reconsideration; if effect uncertain use scoped owner/semantic review. Rejected candidates never activate; cosmetic change with recorded no-effect does not cause new model work. No separate workstream state or classification dimension.

AI-04 result is a candidate for existing SOLUTION.md and linked design decision/assumption/unknown records, using independently scoped stable element IDs. Minimal element shape (illustrative, reconcile existing common schema):

~~~yaml
element_id: DSN-ONB-PROCESS
design_area: business
applicability: applicable
definition_maturity: unknown
statement: "Future onboarding process must be defined in delivery."
scope: {kind: sections, section_ids: [SEC-ONB]}
source_refs: [{id: FR-ONB-03, revision: 1}]
design_decision_refs: []
deferred_definition_refs: [DISC-ONB]
related_delivery_refs: []
related_commercial_refs: []
~~~

design_area business or technical; applicability applicable / not_applicable / unresolved (record rationale); maturity unknown / hypothesis / bounded_indicative / defined for applicable elements, null when not applicable/unresolved as appropriate. Independent of approval/authority; technical platform can be defined, business process unknown. A genuine not-applicable area requires evidence/rationale, never use it to hide missing evidence. Element uses existing scope selector and refs; no new design subsystem. Candidate outputs proposed relevant design boundaries, constraints, alternatives, deferred definition/decision refs and findings; not canonical WPs, role days, schedules, rate/pricing or commitment authority. Delivery and commercial teams own those records and link them to design. AI-04 may flag feasibility issue or propose a discovery objective for existing register; delivery planning specifies/estimates associated activity, commercial owners evaluate qualification/commitment independently. Review design and any cross-area proposals through existing separate exact gates. Code validates explicit types/refs/permissions/required fields; human/AI judge maturity, appropriateness, cohesion and uncertainty.

''')
l=before(l,'## 10. PoC and build order','''### 9.2 RFP classification and solution boundary tests

Use ET-01–06 (§16.8) with primary RFP variants for defined implementation, discovery-led implementation, pure business consultancy and a mixed bid. Independent assertions: AI-02 precedes supporting classification; a single RFP profile type set and source-based rationale, no workstream-specific type field; exact deterministic AI-04 composed binding (dedup and no routing invocation), unknown/conflict block; independent business/technical element maturity and explicit not-applicable basis; no canonical delivery/commercial mutation by solutioning. Check material new evidence and exact human approval revise profile, incompatible old binding refused, affected design scopes and downstream WPs/scenarios reconsidered, unaffected units not automatically rewritten. Rejection/no-effect control. Actual semantic pilot checks that solutioning does not fabricate business definitions or technical design in consultancy-only case, and approval of design does not confer commercial authority. Extend POC-10; no new PoC. No runtime execution implied by this contract.

''')
l=l.replace('AI-03/04 solution and commitment assessment, full nested processing','AI-03/04 RFP-type-driven business/technical solution and separate commitment assessment, full nested processing')
l=l.replace('CT-17–22, PT-01–10 actual tests','CT-17–22, PT-01–10, ET-01–06 actual tests')
l=l.replace('PT-01–02, 07; AC-110–113, 123, 126, 132–134, 139','PT-01–02, 07; ET-01–02, 04–05; AC-110–113, 123, 126, 132–134, 139, 142–143, 146–147')
l=l.replace('AC-07–09, 28, 90–95, 125; POC-04, 10–11','AC-07–09, 28, 90–95, 125, 143–147; ET-01–06; POC-04, 10–11')
l=l.replace('CT-07–11, 15, 19–21, PT-05–07, learning/regeneration controls','CT-07–11, 15, 19–21, PT-05–07, ET-04/06, learning/regeneration controls')
l=l.replace('Complete positive bid, all required units, evidence, human review and coherent estimate/narrative; not subset generation','Complete positive bid, all required units, evidence, human review and coherent estimate/narrative; ET-01–03/05–06, not subset generation')
S.write_text(s);L.write_text(l)

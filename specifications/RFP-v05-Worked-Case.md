# RFP responder v0.5 — worked operational case

**Synthetic case:** Meridian Services future-state customer onboarding and regional implementation (RFP-DEMO-001)

**Purpose:** stress-test the business and orchestration specification, not implement the production responder. Includes a 31-event deterministic replay using the companion Python file. AI answers, validator verdicts and human approvals below are scripted fixture inputs. The Python program actually checks the scope worklist, revision acknowledgements, deduplication, readiness, scheduling and Decimal price arithmetic. No Claude Code, Dagu, real client or live approval system was invoked. This is a specification walk-through and fixture simulation, not empirical model or retrieval accuracy evidence.

Reference: RFP-Responder-Specification.md v0.5, especially §§5.2–5.3, 6.3, 7.3, 8.1, 9.3–9.4, 10–13, 16. The master has not been changed.

## 1. Synthetic input pack

The client's onboarding processes are not defined. It wants a future-state operating model and subsequent implementation across initially assumed two regions. The RFP specifies deliverables, data locality and a preferred delivery deadline, not the detailed process or implementation design. Discovery is part of the engagement, not something the bid agent should pretend to have completed.

| ID | Source fragment / knowledge | Status and use |
|---|---|---|
| SRC-RFP §§1–8 | Design onboarding future state and implement; define accountability, architecture, integration, historical transfer, milestones, pricing conditions. | Client source; exact question purposes below. |
| SRC-MAND | Identifiable records and operational audit evidence remain within originating region unless authorized; central aggregate reporting allowed. Preferred completion in 16 working weeks; justified alternative allowed. | Client constraint. No assumed consent to transfer. |
| SRC-ANN | Regional onboarding systems, local administrators, historical cases. | Client evidence; endpoint availability initially unresolved. |
| FACT-API@1 | Approved responder capability: local adapter processes regional records and calls local approval interface; no approved central execution endpoint across regions. | Responder evidence, not a client commitment. Relevant to I1. |
| GUIDE-INTAKE@1 | Preserve anchors, distinguish outcomes from defined requirements, flag undefined volumes. | Approved global intake guidance. |
| GUIDE-DISC@1 | Workshops, current state, target process/RACI, client acceptance before implementation. | Approved discovery method. |
| GUIDE-ARCH@1 | Architecture at justified maturity; check constraints and integration facts; defer implementation detail. | Approved. |
| GUIDE-SEC@1 | Local audit, access controls, restricted data movement; distinguish aggregate metrics from identifiable data. | Approved. |
| GUIDE-INT@1 | Map source/target interfaces, test API and transfer behavior. | Approved generic integration guidance. |
| GUIDE-EST@1 | Canonical WPs, role-day basis, conditional scenario, no invented precision. | Approved. |
| GUIDE-MIG@1 | Historical transfer requires record-count and field reconciliation, exception handling and sign-off; estimate QA validation work. Tagged **migration**, not data-transfer/history. | Approved but intentionally omitted by fixture selector in E10. |
| RATE-01@1 / PRICE-01@1 | Role-day rates below, 10% contingency on labour, 20% gross margin. | Synthetic authorized rates and policy; not market benchmarks. |
| CAP-01@1 | 3 developer FTE; BA 2, architect 2, QA 2, DevOps 2, PO 1, PM 1. Productive 4 days/week per FTE. | Synthetic planning capacity. |
| SRC-CL-01 | Later clarification: 3 regions, third environment available **start week 9**, 16 weeks preferred, justified alternative allowed. | Not visible until E21; authority accepted by human. |

All source identifiers are local to this fixture. Context IDs below reference these records and derived artifacts, not entire document contents. Unversioned initial source/knowledge IDs resolve to @1; later changed records carry explicit revisions. Shared mandatory context includes the applicable RFP mandate, question output schema, and current authorized snapshot (not repeated in every row).

## 2. Response plan, initial envelope and work packages

| Processing scope | Question/requirement ID | Asked content | Generation prerequisites / applicability |
|---|---|---|---|
| B — Business definition | B1 / REQ-B1 | How will the future-state onboarding process be defined? | Discovery objective, requirements and scope bounds. |
| B | B2 / REQ-B2 | How will business decisions and accountability work? | B1 and shared operating/architecture direction DEC-01; trace DEC dependency. |
| A — Architecture | A1 / REQ-A1 | Outline target platform/operating topology. | Mandate, DEC-01, envelope, conditional integration facts to validate. |
| A | A2 / REQ-A2 | Describe evidence, security and reporting controls. | A1 and mandatory locality constraints. |
| I — Integration | I1 / REQ-I1 | How will regional systems and approvals be integrated? | Local API facts and topology hypothesis; A1 provisional is permitted. |
| I | I2 / REQ-I2 | How will historical cases be transferred and completeness established? | I1, transfer/estimation guidance; tagged integration, data-transfer, history. |
| D — Delivery | D1 / REQ-D1 | Describe discovery, implementation milestones and FTE implications. | Reviewed I scope, discovery gate, WPs and capacity. |
| D | D2 / REQ-D2 | Define commercial scope/conditions, exclusions and indicative basis. | D1, current WPs/estimate assumptions and price policy. |
| S — Final narrative | S1 / REQ-S1 | Executive proposal summary tying solution, timeline and commercial scenario. | Reviewed B/A/I/D and calculated scenario. Activated after calculations for this replay; v0.5 ambiguity discussed in findings. |

Initial list is [B,A,I,D]. The planned output order remains B,A,I,D,S even if work is selected in different order. D is blocked until I is reviewed, because both its members here need I2 effort. This is a deliberate case-specific generation dependency, not a rule that all delivery questions always wait for integration. One canonical processing scope per section; application expands selectors into these IDs. Scope group selectors are not extra work entries.

### Initial envelope (SOL-01@1, human-approved bounds AP-01)

| Type | Artifact | Definition and scope |
|---|---|---|
| Known constraint | SRC-MAND | Regional locality constraint and preferred 16-week target; all relevant sections. |
| Proposed direction | DEC-01@1 | Shared orchestration direction, placement explicitly subject to validating local workflow/interface restrictions; B/A/I/D consumers; no permission for central identifiable processing asserted. |
| Bounded assumption | ASM-01@1 | Two regional deployments for indicative sizing; B/A/I/D. |
| Discovery objective | DISC-01 | Identify current and future processes, RACI, exceptions, requirements and regional variants; client approves future-state process/RACI and implementation scope at MS-D. B, downstream I/A/D. |
| Deferred decision | MS-D | Client/business owner chooses detailed future process and implementation scope after discovery, within approved commercial bounds or rebaseline. Not a bid-time blocker if explicitly qualified. |
| Query | CL-01 | Confirm regional count and access dates; client clarification pending under authorized provisional scenario. |
| Business definition | Not yet known | No invented future-state business process. |

The initial seed register is WP-D (discovery), WP-A (workflow/configuration), WP-I (regional integration/transfer), WP-T (transition). The discovery package is an estimate based on planned workshops/analysis bounded by assumed region count. Implementation is conditional on the approved business definition and regional constraints. Main reasoning tasks produce proposed role-days and basis; human validates the fixture quantities. One WP may support multiple answers; direct references do not duplicate price. Final pricing is not automatically accepted by approving the initial plan.

The solution is **not** waterfall: DEC-01 changes at E08, when I1 combines client constraint with an approved capability fact. A1 had only stated a design hypothesis; the initial plan did not make an unconditional locality-violating commitment.

## 3. Execution trace conventions

Each E-number represents a logical task or event boundary, not a claimed count of LLM calls. AI rows carry the named context manifest and selected IDs; for new agentic context, the lightweight validator is simulated as part of the row and has the default valid verdict unless feedback says otherwise. Targeted AI semantic review or recorded human equivalent occurs before reviewed acceptance. Changed inputs produce new manifests; simple code/human approval events use the listed typed inputs rather than LLM contexts. Scope revisit rows can contain several member dispositions; unaffected members have documented no-effect/retention decisions. AI-stage manifests are illustrative selected IDs (all subject to access and task rules), not actual token-level prompts or measured tokens. No hidden or free model reasoning pass is assumed.

Notation: B(1→2) means last reviewed local generation 1, current applicable generation 2; '-' means never fully reviewed. Revision counts are local scope generations, not global Git commits. 'blocked' means remains on the same worklist but not selectable. '∅' means no current work, not necessarily final accepted proposal. Next column is next ready **scope**; where none, the next control stage is shown. Approvals AP-xx are scripted human decisions with scope indicated, not a live action. Code/human stages do not require a separate model call. No actual context cache reuse was artificially claimed.

## 4. Every logical execution / event

### E01 — Extract and profile (AI)

- **Context / inputs:** CM-01: SRC-RFP §§1–8, SRC-MAND, SRC-ANN; GUIDE-INTAKE.
- **Output / change:** REQ-B1..D2@1, PROF-01@1; future business definitions unknown.
- **Feedback:** FB-01: region count unspecified; clarify.
- **Gate:** Human verifies extraction and scope tags.
- **Worklist after:** ∅.
- **Next:** Initial envelope and plan.

### E02 — Initial solution and work breakdown (AI)

- **Context / inputs:** CM-02: PROF-01, REQ-B1..D2, SRC-MAND, GUIDE-DISC, GUIDE-ARCH, GUIDE-EST.
- **Output / change:** SOL-01@1; DEC-01@1 provisional shared orchestration direction; ASM-01@1=2 regions for estimate; DISC-01; WP-D@1, WP-A@1, WP-I@1, WP-T@1.
- **Feedback:** CL-01 region count/access; no business design invented.
- **Gate:** AP-01 approves bounded direction, plan and provisional estimate; human authorizes client query.
- **Worklist after:** B(-→1), A(-→1), I(-→1), D(-→1; blocked).
- **Next:** B.

### E03 — Business section: future-state design (AI)

- **Context / inputs:** CM-03: REQ-B1, SOL-01@1, DISC-01, WP-D@1, GUIDE-DISC, ASM-01@1.
- **Output / change:** ANS-B1@1 describes workshops and future-state approved process deliverable; WP-D reuse.
- **Feedback:** Unknown target-process definition recorded as delivery objective; not blocker.
- **Gate:** Draft only; AI semantic check.
- **Worklist after:** B(-→1), A(-→1), I(-→1), D(-→1; blocked).
- **Next:** B.

### E04 — Business section: responsibility model (AI)

- **Context / inputs:** CM-04: REQ-B2, DEC-01@1, DISC-01, ANS-B1@1, GUIDE-DISC.
- **Output / change:** ANS-B2@1 client process owner approves future model; shared-direction RACI provisional.
- **Feedback:** No unsupported commitment.
- **Gate:** AP-02 section review (bounded scope).
- **Worklist after:** A(-→1), I(-→1), D(-→1; blocked).
- **Next:** A.

### E05 — Architecture: target pattern (AI)

- **Context / inputs:** CM-05: REQ-A1, SOL-01@1, DEC-01@1, GUIDE-ARCH, ASM-01@1, WP-A@1.
- **Output / change:** ANS-A1@1 shared orchestration proposal; placement conditional on regional constraints.
- **Feedback:** No final data-location decision.
- **Gate:** Draft; semantic review.
- **Worklist after:** A(-→1), I(-→1), D(-→1; blocked).
- **Next:** A.

### E06 — Architecture: control objectives (AI)

- **Context / inputs:** CM-06: REQ-A2, SOL-01@1, SRC-MAND, GUIDE-SEC, ANS-A1@1.
- **Output / change:** ANS-A2@1 least privilege, local audit evidence, aggregate reporting; no cross-region identifiable export.
- **Feedback:** None.
- **Gate:** AP-03 section review; topology still indicative.
- **Worklist after:** I(-→1), D(-→1; blocked).
- **Next:** I.

### E07 — Integration answer exposes topology change (AI)

- **Context / inputs:** CM-07: REQ-I1, DEC-01@1, SRC-ANN, FACT-API@1, GUIDE-INT, WP-I@1.
- **Output / change:** ANS-I1 draft; PROP-01 proposes local workflow/adapters, central aggregate metrics only.
- **Feedback:** FB-02: regional approvals/API locality incompatible with central orchestration as proposed.
- **Gate:** Material design decision awaiting human; draft cannot commit.
- **Worklist after:** I(-→1), D(-→1; blocked).
- **Next:** I.

### E08 — Approve material solution change (Human)

- **Context / inputs:** PROP-01, FB-02, REQ-I1, DEC-01@1, ANS-B2@1, ANS-A1@1, related WPs.
- **Output / change:** AP-04; DEC-01@2 and SOL-01@2, WP-A@2; CHG-01 applies A/I; explicit dependent scopes B/D.
- **Feedback:** Update RACI, architecture, integration and delivery; I pass started at gen1.
- **Gate:** Human bid + architect approves exact change.
- **Worklist after:** I(-→2), D(-→2; blocked), A(1→2), B(1→2).
- **Next:** I.

### E09 — Reprepare integration topology answer (AI)

- **Context / inputs:** CM-09: REQ-I1, DEC-01@2, FACT-API@1, GUIDE-INT, WP-I@1, FB-02.
- **Output / change:** ANS-I1@1 local adapters and data processing; shared aggregates only.
- **Feedback:** Context revalidated; output review passes.
- **Gate:** Conditional WP estimate; no binding design detail.
- **Worklist after:** I(-→2), D(-→2; blocked), A(1→2), B(1→2).
- **Next:** I.

### E10 — Historical case transfer answer fails (AI)

- **Context / inputs:** CM-10: REQ-I2, DEC-01@2, WP-I@1, GUIDE-INT; GUIDE-MIG@1 not selected (tag mismatch).
- **Output / change:** ANS-I2 draft with transfer/test but no reconciliation; proposed QA 4 days/region.
- **Feedback:** FB-03: lightweight validator missed omitted existing GUIDE-MIG; human reviewer catches absent reconciliation.
- **Gate:** Reject draft; required member remains unfinished.
- **Worklist after:** I(-→2), D(-→2; blocked), A(1→2), B(1→2).
- **Next:** I.

### E11 — Diagnose retrieval failure and test proposed rule (AI)

- **Context / inputs:** CM-11: FB-03, CM-10, ANS-I2 draft, GUIDE-MIG@1, REQ-I2, GUIDE-INT.
- **Output / change:** LP-01 proposes CTX-01@1 matching data-transfer/history in I; fixture candidate replay finds GUIDE-MIG; unrelated I1 not matched.
- **Feedback:** Classified existing knowledge omitted, not new knowledge needed.
- **Gate:** Proposal only; test-before-activation chosen for case.
- **Worklist after:** I(-→2), D(-→2; blocked), A(1→2), B(1→2).
- **Next:** I.

### E12 — Approve context selection improvement and yield unfinished scope (Human)

- **Context / inputs:** LP-01, exact rule diff, replay cases, FB-03.
- **Output / change:** AP-05; CTX-01@1 active, CHG-02 increments I; I1 already reviewed at gen2, I2 unfinished; no gen2 acknowledgement.
- **Feedback:** D blocked pending reviewed integration; other ready scopes proceed.
- **Gate:** Human curator approves; approved rule only.
- **Worklist after:** D(-→2; blocked), A(1→2), B(1→2), I(-→3).
- **Next:** A.

### E13 — Reconsider architecture scope (AI)

- **Context / inputs:** CM-13: CHG-01, DEC-01@2, ANS-A1@1, ANS-A2@1, FACT-API, GUIDE-SEC, WP-A@2.
- **Output / change:** ANS-A1@2 local workflow/storage; ANS-A2@2 explicitly local operational audit, aggregate metrics only.
- **Feedback:** Both materially affected; review confirms no cross-region identifiers.
- **Gate:** AP-07 architecture review.
- **Worklist after:** D(-→2; blocked), B(1→2), I(-→3).
- **Next:** B.

### E14 — Reconsider business scope (AI)

- **Context / inputs:** CM-14: CHG-01, DEC-01@2, ANS-B1@1, ANS-B2@1, GUIDE-DISC, DISC-01, WP-D@1.
- **Output / change:** ANS-B1@1 retained: discovery deliverable unchanged; ANS-B2@2 specifies regional accountability + aggregate governance.
- **Feedback:** Recorded no-effect B1, direct revision B2.
- **Gate:** AP-06 business owner confirms role split.
- **Worklist after:** D(-→2; blocked), I(-→3).
- **Next:** I.

### E15 — Reconsider I1 and retry I2 (AI)

- **Context / inputs:** CM-15: CHG-01/02, REQ-I1/I2, DEC-01@2, CTX-01@1, GUIDE-MIG@1 via approved rule, WP-I@1, FB-03.
- **Output / change:** ANS-I1@1 retained (no-effect); ANS-I2@1 reconciliation + exception handling; propose WP-I@2 QA 6 instead of 4 days/region.
- **Feedback:** FB-03 repaired; rule inclusion verified, no new guideline.
- **Gate:** AP-08 delivery reviewer accepts WP estimate change; answer reviewed against gen3.
- **Worklist after:** D(-→2; blocked), I(-→3).
- **Next:** I.

### E16 — Publish WP update and acknowledge only reviewed input (Code)

- **Context / inputs:** AP-08, WP-I@1→2, ANS-I2@1, scope I gen3.
- **Output / change:** CHG-03: material WP change applies I/D; gen4 I and gen3 D; I members were reviewed at gen3.
- **Feedback:** Updated WP is a real input to I projections; must recheck, cannot blindly acknowledge gen4.
- **Gate:** Approved scoped effort update, not final commercial signoff.
- **Worklist after:** D(-→3; blocked), I(-→4).
- **Next:** I.

### E17 — Review I member dispositions against current WP (AI)

- **Context / inputs:** CM-17: CHG-03, WP-I@2, earlier review manifests, ANS-I1@1/I2@1, DEC-01@2.
- **Output / change:** Both narratives retained; projected WP QA days refreshed; I acknowledges gen4; LP-01 outcome recorded.
- **Feedback:** New and held-out case verified as fixture; real quality benchmark still required.
- **Gate:** AP-09 scoped human reviewer verifies projections/feedback closure.
- **Worklist after:** D(-→3).
- **Next:** D.

### E18 — Delivery and commercial framing (AI)

- **Context / inputs:** CM-18: REQ-D1, DISC-01, decision gate MS-D, ASM-01@1, DEC-01@2, WP-D@1/A@2/I@2/T@1.
- **Output / change:** ANS-D1@1 discovery → parallel conditional build/integration → transition; preferred 16 weeks not promised.
- **Feedback:** External access pending CL-01; conditional dates.
- **Gate:** Delivery draft; semantic review.
- **Worklist after:** D(-→3).
- **Next:** D.

### E19 — Commercial boundaries (AI)

- **Context / inputs:** CM-19: REQ-D2, ASM-01@1, DISC-01, canonical WPs, GUIDE-EST, pricing policy PRICE-01.
- **Output / change:** ANS-D2@1 discovery price vs conditional implementation; no duplicate WPs or invented future business design.
- **Feedback:** No unconditional total; scope reviewed.
- **Gate:** AP-10 delivery/commercial framing.
- **Worklist after:** ∅.
- **Next:** First scenario calculation.

### E20 — First worklist drain: calculate initial scenario (Code)

- **Context / inputs:** WP-D@1/A@2/I@2/T@1, ASM-01@1, CAP-01@1, RATE-01, PRICE-01, schedule constraints.
- **Output / change:** PLAN-01@1, COST-01@1: 12 weeks; EUR 180400 indicative combined.
- **Feedback:** CL-01 remains pending; authorized conditional planning only.
- **Gate:** AP-11 delivery/commercial reviewer accepts draft scenario, not submission.
- **Worklist after:** ∅.
- **Next:** Await clarification / conditional review.

### E21 — Late client clarification and authorized replan (Human)

- **Context / inputs:** SRC-CL-01: 3 regions; third integration environment available start week 9; 16 weeks preferred, alternative allowed; CL-01, current envelope and WP drivers.
- **Output / change:** ASM-01@2, SOL-01@3, WP-D@2/A@3/I@3/T@2; CHG-04 all four scopes; CL-01 resolved.
- **Feedback:** FB-04: new volume/access changes previous scope and effort; no future processes asserted.
- **Gate:** AP-12 validates source authority, quantity change and scaled WP candidates; figures still indicative.
- **Worklist after:** A(2→3), B(2→3), D(3→4; blocked), I(4→5).
- **Next:** A.

### E22 — Revisit architecture for third region (AI)

- **Context / inputs:** CM-22: SOL-01@3, DEC-01@2, ASM-01@2, WP-A@3, ANS-A1/A2, CHG-04.
- **Output / change:** ANS-A1@3 three local deployments under same envelope; A2@2 retained: controls scope independently applicable.
- **Feedback:** No new material design decision; all members dispositioned.
- **Gate:** AP-14 architecture review.
- **Worklist after:** B(2→3), D(3→4; blocked), I(4→5).
- **Next:** B.

### E23 — Revisit business for third region (AI)

- **Context / inputs:** CM-23: SRC-CL-01, ASM-01@2, CHG-04, DISC-01, WP-D@2, ANS-B1/B2.
- **Output / change:** ANS-B1@2 three-region workshops; B2@2 updated coverage but same accountability pattern.
- **Feedback:** Future-state design remains delivery deliverable.
- **Gate:** AP-13 scope review.
- **Worklist after:** D(3→4; blocked), I(4→5).
- **Next:** I.

### E24 — Revisit integration for third region (AI)

- **Context / inputs:** CM-24: SRC-CL-01, DEC-01@2, WP-I@3, CTX-01@1, GUIDE-MIG, ANS-I1/I2, CHG-04.
- **Output / change:** ANS-I1@2 three adapters with access gate; I2@2 three-region reconciliation; QA six days per region.
- **Feedback:** Verified rule remains applied; no extra duplicate WP.
- **Gate:** AP-15 integration review.
- **Worklist after:** D(3→4).
- **Next:** D.

### E25 — Revisit delivery conditions (AI)

- **Context / inputs:** CM-25: CHG-04, SRC-CL-01, WP-D@2/A@3/I@3/T@2, DISC-01, prior D answers.
- **Output / change:** ANS-D1@2 updated gates; D2@2 three-region commercial scope; no unconditional 16-week promise.
- **Feedback:** Await calculated feasibility.
- **Gate:** AP-16 delivery scope review.
- **Worklist after:** ∅.
- **Next:** Recalculate scenarios.

### E26 — Recalculate scenario after clarification (Code)

- **Context / inputs:** WP-D@2/A@3/I@3/T@2, ASM-01@2, CAP-01@1, RATE-01, PRICE-01, week 9 access.
- **Output / change:** PLAN-01@2, COST-01@2: 17 weeks; EUR 260425 indicative combined; developer peak 3.125 > 3 FTE.
- **Feedback:** FB-05: preferred 16 weeks missed by one, capacity overloaded; unconditional approval blocked.
- **Gate:** Code flags; AI explains, human must choose.
- **Worklist after:** ∅.
- **Next:** Human feasibility decision.

### E27 — Authorize qualified alternative and capacity (Human)

- **Context / inputs:** CM-27: FB-05, PLAN-01@2, COST-01@2, SRC-CL-01 permits alternative, CAP-01@1.
- **Output / change:** CAP-01@2=4 DEV FTE during overlap; DEC-02@1=17-week conditional alternative; CHG-05 D only.
- **Feedback:** No claim of client acceptance; effort and rates unchanged; extra available allocation confirmed by synthetic delivery owner.
- **Gate:** AP-17 delivery owner + bid owner approve exact qualification and capacity.
- **Worklist after:** D(4→5).
- **Next:** D.

### E28 — Revisit final delivery wording (AI)

- **Context / inputs:** CM-28: PLAN-01@2, DEC-02@1, CAP-01@2, D1@2/D2@2, CHG-05.
- **Output / change:** ANS-D1@3 17-week indicative alternative and staffing bound; D2@2 retained (price basis unaffected).
- **Feedback:** Code recomputation required; no material change elsewhere.
- **Gate:** AP-18 delivery review.
- **Worklist after:** ∅.
- **Next:** Reconcile scenarios.

### E29 — Reconcile revised scenario, activate final narrative scope (Code)

- **Context / inputs:** WP-D@2/A@3/I@3/T@2, CAP-01@2, DEC-02@1, PRICE-01/RATE-01.
- **Output / change:** PLAN-01@3, COST-01@2 unchanged price; SUMMARY scope activated on defined scenario after drain (case interpretation).
- **Feedback:** FB-06: v0.5 must specify deferred activation of scenario-dependent narrative scopes to avoid blocked-list deadlock.
- **Gate:** AP-19 human reviews 17-week conditional plan and price basis.
- **Worklist after:** S(-→1).
- **Next:** S.

### E30 — Executive summary and reconciliation (AI)

- **Context / inputs:** CM-30: reviewed ANS-B1/B2 A1/A2 I1/I2 D1/D2, SOL-01@3, PLAN-01@3, COST-01@2, DISC-01, DEC-02@1.
- **Output / change:** ANS-S1@1; references all selected versions, conditional implementation and alternative delivery; S reviewed.
- **Feedback:** No unsupported fixed implementation or client agreement.
- **Gate:** AP-20 final narrative review.
- **Worklist after:** ∅.
- **Next:** Final approvals.

### E31 — Final sign-off and export (Human)

- **Context / inputs:** All reviewed scope revisions, SOL-01@3, requirement dispositions, decision gates, PLAN-01@3/COST-01@2, approvals and qualification.
- **Output / change:** BASE-01@1 immutable; synthetic technical, delivery, price and compliance outputs; ready for human submission, not submitted.
- **Feedback:** No bid-time blockers in fixture; discovery decisions remain deferred.
- **Gate:** AP-21 distinct bid/delivery/commercial approvals simulated.
- **Worklist after:** ∅.
- **Next:** Complete; human submission external.

## 5. Worklist checkpoints (computed from scope register)

| Boundary | Worklist | Explanation |
|---|---|---|
| E02 | B(-→1), A(-→1), I(-→1), D(-→1; blocked) | Initial scopes; S not yet activated |
| E06 | I(-→1), D(-→1; blocked) | Business and architecture reviewed; I next |
| E08 | I(-→2), D(-→2; blocked), A(1→2), B(1→2) | Material design change during I; prior A/B added; D still one row |
| E12 | D(-→2; blocked), A(1→2), B(1→2), I(-→3) | Rule approved while I unfinished; yield to other ready scopes; D stays blocked |
| E16 | D(-→3; blocked), I(-→4) | WP update material to current I; do not acknowledge gen4 from gen3 review |
| E17 | D(-→3) | I rechecked all members at gen4; D unblocked |
| E19 | ∅ | First drain; compute scenario, not submission |
| E21 | A(2→3), B(2→3), D(3→4; blocked), I(4→5) | Late clarification reopens all four; eligibility, not output order, determines next |
| E25 | ∅ | Second drain; recalculate and review infeasibility |
| E27 | D(4→5) | Authorized alternative/capacity invalidates D only |
| E29 | S(-→1) | Updated scenario available; activate S (case interpretation) |
| E31 | ∅ | All current scopes reviewed, approvals recorded |

No second initial/revision queue. In E08 the selector A/I plus recorded dependent B/D produces exactly four affected scopes. A and B have the same first-needs-work sequence; stable scope ID breaks ties (A before B). D already existed and remains in its first position but blocked on I. E12 places incomplete I at the tail after a bounded pass. E16 changes a current input within I; simply using the latest revision counter as the review acknowledgement would lose an invalidation, so E17 records both member dispositions at the new generation. A and B do not re-open from ordinary answer publication because their responses elaborate the already-promoted DEC-01, not an additional effective decision.

A conservative scope check is necessary even for unused knowledge: CTX-01 newly matches I2 which could not have used the rule before it existed. I1 receives no-effect disposition because its topics and requirements do not match the rule. D is affected by the later QA effort change, not merely by approval of the context rule.

### Example context and improvement record

| Manifest | Mandatory | Selected | Omitted | Review |
|---|---|---|---|---|
| CM-10 | REQ-I2, DEC-01@2, WP-I@1, source locality constraints | GUIDE-INT, related WP | GUIDE-MIG (tag mismatch) | Lightweight model says valid; human FB-03 catches missing reconciliation |
| CM-15 | same plus current change and feedback | GUIDE-INT, GUIDE-MIG via CTX-01@1, WP-I@1 | — | Reconciliation fixed; review passes |
| CM-17 | WP-I@2, change CHG-03, both new/reviewed answers and manifests | Prior rule and affected projection | — | Both narratives retained with exact revised effort projection, gen4 acknowledged |


```yaml
id: CTX-01
revision: 1
entity_type: context_selection_rule
scope: {rfp: RFP-DEMO-001, sections: [I]}
applies_when:
  task: answer_and_estimate
  topics_any: [data-transfer, history]
include:
  - {ref: GUIDE-MIG}
status: approved
proposal_ref: LP-01
approval_ref: AP-05
```

The exercise distinguishes a context-selection failure from a knowledge gap. Human sees FB-03 against rejected draft and context; rule is scoped to the RFP integration section, not automatically global. A diagnostic replay checks I2 and unrelated I1 before human decision in this case. E17 records outcome after effective promotion and accepted repair. This is a fixture check of rule applicability, not evidence that a real LLM would always generate a correct answer.

## 6. Delivery and commercial replay

All numbers are synthetic. Effective productivity is 4 person-days/FTE/week (5 paid working days × 80%). A role's available productive capacity is an indicative feasibility check only. No recurring or non-labour cost, taxation or discount is included; explicitly excluded from the price illustration. Human-authorized quantity estimates are fixture inputs; cost/price/duration/role demand are executed arithmetic.

Role rate card: BA €650, PO €750, architect €950, developer €700, QA €500, DevOps €800, PM €750 per estimated person-day. Policy: 10% contingency on labour cost, then target 20% gross margin, i.e. cost × 1.10 ÷ 0.80. Not a markup, and not a recommended commercial policy. One currency, EUR.

Initial case: two regions, four weeks discovery, regional build six weeks, integration four weeks, transition two weeks. Parallel regional build and integration start after the discovery approval gate, assuming required access by that point; transition after both. Discovery WP includes 20 BA days, 8 PO, 8 architect, 4 PM. Third-region scenario expands discovery to five weeks (25 BA, 10 PO, 10 architect, 5 PM using shared workshops, rather than fictitious proportional certainty). Per region WP-A: developer 20, QA 8, DevOps 5, architect 3, BA 4; WP-I: developer 10, QA 6, DevOps 3, architect 2, BA 2; WP-T: BA 3, QA 4, PO 2, PM 2, DevOps 1. These are reviewed conditional sizing assumptions, not facts about unperformed delivery. WP-I's original failed QA proposal was 4 days/region; repaired to 6 before accepted initial scenario.

| Canonical WP | Initial role effort (person-days) | Initial cost | Revised role effort (person-days) | Revised cost |
|---|---|---:|---|---:|
| WP-D | BA 20, PO 8, ARCH 8, PM 4 (**40**) | €29,600.00 | BA 25, PO 10, ARCH 10, PM 5 (**50**) | €37,000.00 |
| WP-A | DEV 40, QA 16, DEVOPS 10, ARCH 6, BA 8 (**80**) | €54,900.00 | DEV 60, QA 24, DEVOPS 15, ARCH 9, BA 12 (**120**) | €82,350.00 |
| WP-I | DEV 20, QA 12, DEVOPS 6, ARCH 4, BA 4 (**46**) | €31,200.00 | DEV 30, QA 18, DEVOPS 9, ARCH 6, BA 6 (**69**) | €46,800.00 |
| WP-T | BA 6, QA 8, PO 4, PM 4, DEVOPS 2 (**24**) | €15,500.00 | BA 9, QA 12, PO 6, PM 6, DEVOPS 3 (**36**) | €23,250.00 |
| Total | **190** | **€131,200.00** | **275** | **€189,400.00** |

| Scenario | Discovery price | Conditional implementation price | Combined indicative illustration | Duration | Peak DEV FTE / availability |
|---|---:|---:|---:|---:|---|
| initial | €40,700.00 | €139,700.00 | €180,400.00 | 12 weeks | 2.917 / 3  |
| after clarification | €50,875.00 | €209,550.00 | €260,425.00 | 17 weeks | 3.125 / 3 OVERLOAD |
| final | €50,875.00 | €209,550.00 | €260,425.00 | 17 weeks | 3.125 / 4  |

Weeks below are elapsed working-week boundaries, not exact calendar dates. 0–4 means start of week 1 to end of week 4. Third-region access start of week 9 = elapsed 8.

| WP | Initial start–finish | Revised start–finish | Rule |
|---|---:|---:|---|
| WP-D | 0–4 | 0–5 | Discovery/definition followed by client approval MS-D |
| WP-A | 4–10 | 5–13 | After MS-D; local regional workflow |
| WP-I | 4–8 | 8–14 | After MS-D and latest required environment access |
| WP-T | 10–12 | 14–17 | After both WP-A and WP-I |

| Role | Initial peak FTE | Revised peak FTE | Initial available | Final available |
|---|---:|---:|---:|---:|
| BA | 1.250 | 1.250 | 2 | 2 |
| PO | 0.500 | 0.500 | 1 | 1 |
| ARCH | 0.500 | 0.531 | 2 | 2 |
| DEV | 2.917 | 3.125 | 3 | 4 |
| QA | 1.417 | 1.500 | 2 | 2 |
| DEVOPS | 0.792 | 0.844 | 2 | 2 |
| PM | 0.500 | 0.500 | 1 | 1 |

The allocation checker assumes work spread uniformly over WP duration. At the overlap the revised developer demand exceeds cap 3; synthetic delivery owner confirms cap 4 during the overlap, with unchanged role-days and rates. Human selects an explicitly qualified 17-week alternative (one week beyond the preferred 16), as permitted by the clarification. No representation of confirmed client acceptance. The future-state business definition remains undecided. At proposal stage this is a coherent, conditionally estimable scenario, not a fixed-price implementation obligation. A different process complexity or approval date could rebaseline it.

### Final reconciliation

BASE-01@1 pins SOL-01@3, DEC-01@2, ASM-01@2, DEC-02@1, exact chosen WP versions D@2/A@3/I@3/T@2, PLAN-01@3, COST-01@2, CAP-01@2, source SRC-CL-01, and reviewed response revisions. Active rule CTX-01@1 used by I2. No duplicate WP billing. Final scopes B, A, I, D and S at reviewed=current; no recorded bid-time blockers in this fixture. Discovery decisions are explicitly deferred and commercial/technical qualifiers appear in summary. Human bid/delivery/commercial signoffs AP-21 are simulated distinct decisions, not actual external approval.

## 7. What the replay actually verifies

- One derived worklist per bid; no independent revision queue.
- Initial / reopened / unfinished scopes use the same membership predicate.
- FIFO among ready scopes; oldest blocked scope can stay listed while another is processed.
- New scope invalidation during a pass is not lost; same effective event replay does not duplicate work.
- Scope applicability plus out-of-scope explicit dependencies have effects; unchanged member outputs can be retained with disposition.
- A blocked nonempty list is distinct from convergence (also verified in independent fixture assertion).
- Initial scope drain followed by renewed work from client clarification and feasibility decision.
- Correct arithmetic for role cost, contingency plus margin, conditional dates, projected capacity warning and revised staffing allocation.
- Final convergence of the test fixture.

Not verified: model-generated accuracy, retrieval ranking/recall, token consumption, actual Git atomic publication, source ingestion, approval authorization, Dagu APIs, dynamic model routing or real subscription usage. The script asserts the state transitions and calculations, not production deliverable acceptance; approvals, change selectors, document revisions, eligibility decisions and no-effect dispositions are fixture values.

## 8. Findings — specific specification gaps, not proposals for a new subsystem

| Priority | Observed gap | Minimal specification decision |
|---|---|---|
| High | **Final narrative activation** (E20/E29): v0.5 includes consolidated narratives as processing scopes, while commercial calculations follow worklist drainage. If S is active from the start and blocked on those calculations, the list cannot drain. | Define activation state separately from blocked active work. Register final narrative scope initially as not-yet-active, with explicit prerequisite scenario; after primary worklist drains and scenario produced, activate it in same register/list. Subsequent scenario changes invalidate active S. Do not ignore required final outputs at final gate. Recompute scenarios only when their input versions change. |
| High | **Partial readiness inside a scope** (E12): here both D members require reviewed I; in reality one member may be ready while another is blocked. Whole-scope readiness could unnecessarily stop progress. | Scope ready iff there is at least one ready member or review operation; record per-member blockers, process ready items then yield; only all member dispositions permit scope acknowledgement. Keep one list, no individual-task scheduler. |
| High | **Selection failure diagnosis** (E10): a cheap validator examining selected material cannot reliably detect an unseen approved guideline. | Provide targeted review with source requirement, retrieved IDs and a bounded independent check for omitted relevant patterns; allow human evidence and diagnostic missing-knowledge search. Track false negatives. Do not assume context validation establishes perfect recall. |
| High | **Activation/evaluation lifecycle** (E11/E12/E17): v0.5 has human gate and later evaluation, but not a required safe trial for high-impact rules. | Allow candidate rule evaluation without making active; for material/global rules require small replay evidence or explicit authorized exception before activation; post-activation monitor original and unrelated questions. Same rule/manifest contracts. |
| High | **Review vs changes-in-pass** (E15–17): publishing a real WP input revision can immediately dirty current scope. This is legitimate, but a perpetual revision-on-output loop is not. | Specify the minimal decision record for no-effect versus material input change and store normalized content/semantic disposition, per-member reviewed generation, batch fingerprint; consume explicit new WP revision in review. Avoid mutating stable fields on every replay. Publish acknowledgment with output snapshot only after coverage. |
| Medium | **Materiality routing** (E07/E08/E26): candidate design change alone is not authoritative. Findings may require one immediate repair plus parallel reusable-rule proposal; v0.5 describes dispositions but not a minimal deterministic routing matrix. | Map issue classes to block/repair/clarify/replan/recalculate/learning actions, merge common targets, and assign owner/deadline. Only effective authorized changes increment scope generation; unresolved blockers stay visible. |
| Medium | **Bootstrap RFP profile** (E01/E02): profile is valuable for selecting consulting/design vs implementation guidance before tags exist. v0.5 lists metadata and seed tags but no compact RFP profile contract. | Formalize one structured profile field/document with business domains, objectives, workstream maturity, uncertainty, required capabilities and evaluation priorities. Human-correctable, versioned and used by later recipes. |
| Medium | **Scenario basis/uncertainty** (E20–29): count/access/capacity shift several WPs together. Independent low/high sums could misrepresent coherent scenario. | Pin one scenario-specific bundle of quantity bounds, shared assumptions, WP versions, access gates, capacity and price policy. Quantify partial or conditional prices; don't mix estimates from different scenarios. |
| Medium | **No ready work vs completion**: final graph and text distinguish blocked list, but prerequisite activation, scope-member closure and final-output existence need one explicit final gate checklist. | Require all planned required units (including not-yet-active required narratives) reviewed or authorized disposition, current scope revisions and calculations, source/compliance qualifiers, appropriate approvals and export checks. |
| Medium | **Model overhead not proven**: 31 logical events are not 31 LLM calls; new context validation + semantic review + learning can dominate token cost. | Instrument actual context input/output, reuse, model calls, retry and human correction effort in real pilot; compare against direct broad-context/manual baseline. Count all review/diagnosis/rework costs. Do not infer efficiency from this fixture. |

The most concrete architectural flaw is final narrative activation; it can deadlock an otherwise coherent single-list design. Fixing it does not require separate worklists. Treat scope activation as a planned dependency-controlled state and keep a final check that required dormant units cannot be overlooked. Partial readiness, feedback routing and generation acknowledgement likewise belong to the same small application state model.

## 9. Recommended next step

Do not expand general product scope again. Agree the small corrections above, then implement the minimum v0.5 scope register / context manifest / feedback schema and run the same fixture with actual Dagu plus authenticated Claude Code. Replace each scripted agent verdict, context omission and approval with observed outputs and human decisions. Run a second real-format RFP with a defined implementation to compare. Set numeric retrieval and correction-effort goals on representative examples and retain all traces. The executable fixture is a regression test skeleton, not a replacement for the real end-to-end pilot.

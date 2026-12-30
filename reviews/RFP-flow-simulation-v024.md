# Manual operation-by-operation RFP flow simulation — v0.24

This is a manual thought simulation of specification v0.24, LLD v0.11 and architecture v0.7. It is not a Dagu run, AI invocation, application, test execution, actual human decision or client agreement. No business records have been published. The goal is to carry plausible artifacts across the stated operation boundaries and stop where the contract or available source prevents further progress.

## Method and limitations

- Primary scenario inputs are the seven `cases` in `fixtures/wp_rfp_scenarios.json`. Their `rfp` strings are the only purported RFP text. Other fields, including example WP identities, estimates, question labels and expected findings, are synthetic fixture annotations, not automatically client requirements, approved evidence or validated decisions. A logical source locator such as `cases[0].rfp` identifies the literal string in the fixture, not a page or a real PDF.
- Supporting documents, actual client templates, source-page conversions, configured AI prompts/skills/model bindings and named authorised reviewers are absent. An actual production attempt could not satisfy all required operation envelopes and permissions. To examine domain flow without claiming execution, each case assumes an explicitly **fictional** bid owner H grants limited diagnostic drafting, and a fictional reviewer may review only the specific items stated. No assumed human/client decision is real. Case C has an additional explicitly supplied synthetic configuration to exercise the success branch.
- The scenario text often says there are questions without providing their exact wording. Q identifiers below are provisional response-unit labels, not quotations or proof of client output coverage. Where exact wording is necessary, the gap remains open.
- `SRC`, `REQ`, `PROFILE`, `SOL`, `WP`, `ASM`, `CTX`, `CM`, `ANS`, `REV`, `SN`, and `SCEN` references below are illustrative local simulation identifiers. `@n` denotes the simulated version. They are not real files, exact digests, receipts or authorised records. `SN2` means the logical state after the immediately preceding plan or publication; no actual pointer, index or hash is computed. Where actor/digest/receipt values would be mandatory, their unavailability is a limitation of this thought experiment, not evidence that the gate was passed in a real system.
- A trace row names the specified operation, inputs and simulated typed outcome. It is not actual CLI JSON. `success`, `review_required`, `blocked`, `stale_input` and `terminal` are business/control dispositions used in the spec. A skipped operation is stated, not represented as a successful call.
- Section-context review is simulated by a human, avoiding the unresolved question of whether AI-07 can review a generated baseline. The candidate answer is not accepted unless its complete applicable human dispositions, assumption/estimate authority and current inputs are established. All model prose and candidate assumptions are hypothetical; no historical benchmark is invented.
- Worklist notation `S-INT(g1/reviewed=none)` represents an active scope at generation 1; `blocked` entries remain on it. `S-SUM(dormant)` is required only if a consolidated narrative is planned and waits on an appropriate scenario. No scope is acknowledged merely because a draft exists. `OP-4.*` is not dispatched if prerequisites are unavailable; “diagnostic calculation” never grants offer eligibility.
- For every scenario the plan is first assessed against all **identified** requirements. Code can check IDs/refs, not whether the fixture text is the complete RFP, summary semantics, whether a proposed WP cut is good, an estimate is reasonable, or a proposed limitation has legal effect.

## A. Defined payment integration — `defined_implementation`

Source `SRC-A@1 = fixtures/wp_rfp_scenarios.json#/cases/0/rfp`: “Implement a payment integration for two existing interfaces; answer the integration and delivery questions.” The fixture separately supplies `Q-INT`, `Q-DEL`, `WP-INT`, `ASM-TWO` and 30 aggregate days; it gives no actual question bodies, assumption proposition, roles or estimate rationale. `SRC-A@1` covers only this snippet, not an actual complete RFP.

| Operation | Inputs → simulated artifact/result and state |
|---|---|
| OP-1.1 | `SRC-A@1` → `success`, text representation and pointer to `cases/0/rfp`; no original question bodies or source pack are supplied → `GAP-A-Q`. |
| OP-1.2 / AI-01 | `SRC-A@1` → `REQ-A1@1` integration of two existing interfaces; `REQ-A2@1` answer integration and delivery questions; `GAP-A-Q`, interface details, deliverables and dates unknown. Does **not** infer exact questions or APIs. |
| OP-1.3 | Extracted records + coverage → `SN-A1` simulated indexed source/reqs, explicit unknown client-question bodies. No proof original RFP is complete. |
| OP-1.4 / AI-02 | `REQ-A1/A2` → `PROFILE-A@1` proposed `defined_implementation` for stated integration, uncertainty about detailed technical definition; provisional `S-INT` and topic `integration`. H fictionally reviews this narrow profile. |
| OP-1.5 / AI-03 | `PROFILE-A@1`, no actual commercial clauses/mandate → `ASSESS-A1`: commercial terms, rates, qualification permission and delivery constraints unknown; no unconditional eligibility. |
| OP-1.6 | H **simulates** authorising bounded diagnostic drafting only → `DEC-A1` permits plan, not an offer. |
| OP-2.1 / AI-04 | `PROFILE-A@1`, `REQ-A1/A2`, `DEC-A1` → `SOL-A@1` candidate: integration for two identified interfaces; interface specifications, error handling and validation approach unresolved; no assumption that standard APIs exist. |
| OP-2.2 / AI-05 | `SOL-A@1` + complete identified inventory `{REQ-A1,A2}` → `PLAN-A1`, one shared candidate `WP-A-INT`: deliverable two-interface integration, links to `SOL-A`, `REQ-A1/A2`; `DIM-A-{count,complexity,testing}`, candidate `ASM-A-count` = two interfaces sourced to `SRC-A`; other bounds unresolved. Fixture's 30 days has no role basis, so record `estimate=unknown`, with 30 days as an unverified supplied proposal, not a canonical accepted estimate. `U-A1` and `U-A2` are provisional integration/delivery units pending exact question text. |
| OP-2.3 | `PLAN-A1` → stage keys and links under `CAND-PLAN-A1`; no active WP or assumed estimate yet. |
| OP-2.4 | `CAND-PLAN-A1`, inventory → known IDs mapped; `GAP-A-Q` and unbounded dimensions remain explicit. No claim semantic completeness or accepted cost. |
| OP-2.5 | H **simulates** approval of the bounded diagnostic plan and section membership, not estimate/offer → `SN-A2`; active `S-A(g1/reviewed=none)` contains `U-A1,U-A2`; `S-SUM` planned/dormant pending offer-eligible scenario. |
| OP-3.1 | `SN-A2` → `success/process_scope S-A`, pinned generation 1. |
| OP-3.2 | `S-A,g1,REQ-A1/A2,SOL-A,WP-A-INT` → `PASS-A1`, source evidence pool and explicit unknowns. |
| OP-3.3 / AI-06 | `PASS-A1`, `SRC-A`, `SOL-A`, candidate WP → `CTX-A@1`: two requested interfaces; work, complexity and delivery date unresolved; links to source and candidate assumptions. H **simulates** context review only → `SN-A3`; this is not approval of a commercial boundary. |
| OP-3.4 | `S-A,g1` → `process_member U-A1`. |
| OP-3.5a/b | Ordinary question processing returns `blocked` because the actual client question body is missing. In a separately authorised diagnostic branch, prepare provisional approach unit `U-A1-DIAG` from the available `REQ-A1` text; if its own mandatory inputs are met, `CM-A1` pins `SRC-A`, `CTX-A@1`, provisional design and WP refs with `baseline_reuse`. Whether a diagnostic binding permits this input is policy-dependent; it cannot substitute for the missing question. |
| OP-3.5c / AI-08 diagnostic branch | `CM-A1` → `ANS-A1` candidate: “We propose to integrate the two identified interfaces; approach and effort remain subject to interface details and agreed bounds.” The known integration intent is discussed conditionally; client-question coverage remains **unknown**. Used refs `SRC-A,SOL-A,WP-A-INT`; assumptions: `ASM-A-count` proposed, complexity/testing unbounded; design use `SOL-A`; delivery `reuse WP-A-INT`; role effort `unknown`; dependency/clarification finding `FB-A-complexity`. No complete client question is claimed. |
| OP-3.5d | `ANS-A1/CM-A1` → structurally check declared refs; `GAP-A-Q` and incomplete WP estimate remain findings. Schema-dependent pass cannot be asserted because executable schemas are absent. |
| OP-3.5e | `ANS-A1,CM-A1` → H **simulates** narrative reviewed as draft; requested changes to WP dimensions/estimate and exact question evidence; no complete answer acceptance. |
| OP-3.5f | `REV-A1` → permitted draft only `SN-A4`; no approved estimate or authoritative client commitment. |
| OP-3.4–3.5f | The ordinary `U-A2` delivery-question run also remains blocked because the question body is absent. If separately authorised, a diagnostic delivery unit can use `CTX-A@1`, `REQ-A2` and provisional `WP-A-INT` to draft: “A delivery plan will depend on the integration scope, estimates and required access.” Its manifest `CM-A2` is diagnostic, original-question coverage is unknown, and H's simulated draft review is not final unit acceptance. No routine AI-07. |
| OP-3.6 / 3.7 / 3.8 | `ANS-A1/A2`, open gaps → scope consolidation notes incomplete estimate/question; H leaves those components pending; `S-A(g1/reviewed=none,blocked)` is **not** acknowledged. |
| OP-3.1 re-query | Active blocked `S-A`, dormant `S-SUM` → `blocked`; no valid assertion that the worklist is empty. |
| OP-4.1–4.8 | No complete reviewed WP basis; no complete schedule, team or price. A separate authorised diagnostic could use explicitly hypothetical assumptions, but no such numbers are supplied here. No implicit calculation. |
| OP-5.* | Not reached: no complete unit, reconciled scenario or final approval. Draft output can be shown as draft only. |

**Definition/fixture finding A:** The fixture's 30-day result is counted by the reference audit although the current WP contract needs role effort, material dimensions and linked bounds. The abstract `REQ-A2` also cannot substitute for the original delivery question. A structural “all known IDs mapped” result is insufficient to say the requested response is complete.

## B. Discovery-led process and implementation — `discovery_led`

`SRC-B@1 = cases[1].rfp`: define the future process and implement it; process and complexity are unspecified. Fixture values `WP-DISC=20` days and `WP-IMPL=null` are model inputs, not approved estimates.

| Operation | Inputs → simulated artifact/result and state |
|---|---|
| OP-1.1 | `SRC-B@1` → text fragment/locator; no additional source documents or terms. |
| OP-1.2 / AI-01 | `SRC-B@1` → `REQ-B1` define future process; `REQ-B2` implement it; `UNKNOWN-B-process` and `UNKNOWN-B-complexity`. |
| OP-1.3 | `REQ-B1/B2` + unknowns → `SN-B1`, source and coverage indexed for the snippet only. |
| OP-1.4 / AI-02 | `SN-B1` → `PROFILE-B` discovery-led implementation; sections `S-DISC` and `S-IMPL`; H simulates profile review. |
| OP-1.5 / AI-03 | `PROFILE-B`, absent client acceptance/change and pricing terms → `ASSESS-B`: progressive definition; no decision that a fixed-scope offer is supportable. |
| OP-1.6 | H **simulates** limited diagnostic continuation `DEC-B1`, not client consent or final offer authority. |
| OP-2.1 / AI-04 | `PROFILE-B,REQ-B1/B2` → `SOL-B@1`: define process during delivery; implement only after an agreed definition; future process itself remains unknown. |
| OP-2.2 / AI-05 | `SOL-B` + `{REQ-B1,B2}` → `WP-B-DISC` (deliver process definition; candidate workshop/review dimensions and bounds absent; 20 days lacks role basis) and `WP-B-IMPL` (implement agreed process after decision gate; material functionality/complexity unbounded; effort unknown); `GATE-B` client decision, timing unknown. No fake definitions. |
| OP-2.3 / 2.4 | Stage `PLAN-B1` and links; coverage IDs recorded; `FB-B-DIM` discovery bounds/roles absent and implementation unbounded; no semantic sufficiency claim. |
| OP-2.5 | H simulates approval of provisional diagnostic plan `SN-B2`, not either final estimate; worklist `S-DISC(g1), S-IMPL(g1)`, plus planned dormant summary. No invented answer prerequisite on accepted discovery result: the RFP response can discuss the conditional delivery gate. |
| OP-3.1 / 3.2 / 3.3 | Select `S-DISC`; prepare source `SRC-B` and `SOL-B`, synthesize `CTX-B-DISC` with deferred definition and source refs; H simulates baseline review. |
| OP-3.4 / 3.5a / 3.5b | Select `U-B-DISC`; `CM-B-DISC` pins `CTX-B-DISC`, `REQ-B1`, `WP-B-DISC`; reviewed baseline reuse, no routine AI-07. |
| OP-3.5c / AI-08 | `CM-B-DISC` → `ANS-B-DISC`: “We propose to define the future process during discovery for client review; the scope, review boundaries and effort must be agreed.” Coverage addressed conditional; proposal uses `WP-B-DISC`; dimensions and 20-day role basis pending; source `SRC-B`; no new estimate accepted. |
| OP-3.5d / 3.5e / 3.5f | Structural check of known refs; H simulates wording review and requests WP estimate/boundary basis; draft persists only, not accepted. |
| OP-3.4 / 3.6 / 3.7 / 3.8 | No additional discovery member; scope review sees material pending WP bounds, leaves `S-DISC(g1)` blocked and unacknowledged. |
| OP-3.1 | Re-query selects independently ready `S-IMPL(g1)`; the pending discovery review does not itself block writing an explicitly conditional implementation proposal. |
| OP-3.2 / 3.3 | `SRC-B,REQ-B2,SOL-B,WP-B-IMPL,GATE-B` → `CTX-B-IMPL` reviewed by simulated H, with implementation unknown. |
| OP-3.4 / 3.5a / 3.5b | Select `U-B-IMPL`; `CM-B-IMPL` pins local baseline, `REQ-B2`, conditional WP and decision gate; `baseline_reuse`. |
| OP-3.5c / AI-08 | `CM-B-IMPL` → `ANS-B-IMPL`: “Implementation follows an agreed future-process definition; implementation scope, effort and timing are not yet established.” Coverage addressed conditional, compliance undecided; `WP-B-IMPL` unknown; no invented process. |
| OP-3.5d / 3.5e / 3.5f | H simulates draft review and leaves required implementation basis/offer treatment pending; permitted draft only. |
| OP-3.6 / 3.7 / 3.8 | `S-IMPL(g1)` remains blocked pending material dispositions; no generation acknowledgement. |
| OP-3.1 re-query | Both active scopes blocked → `blocked`, not final completion. |
| OP-4.* / OP-5.* | Partial discovery-only diagnostic may be authorised once a reviewable discovery basis exists. Current fixture does not establish one, a complete price or client acceptance of conditional implementation. No offer export. |

**Definition/fixture finding B:** A known delivery-time definition can be discussed now; it need not block drafting the implementation response. Conversely, authorising internal diagnostic modelling does not satisfy the estimate or offer gates. The fixture's 20 discovery days does not identify roles or bounded review cycles, so the existing expected `unknown only for WP-IMPL` is too optimistic under v0.24.

## C. Staff augmentation — `team_capacity`

`SRC-C@1 = cases[2].rfp`: two full-time developers for six months, no outcome. Fixture annotations specify 120 working days per person and a rate of 600, with no rate type or currency. **For an explicitly hypothetical success branch only**, add `SUP-C@1`: synthetic bid-owner mandate that 120 days/person is the approved calendar, 600 EUR per contracted developer-day is the proposed client rate, internal cost is 480 EUR per contracted day, and the synthetic commercial policy accepts those figures. These facts are not in the RFP or authorised by the real user. They demonstrate control flow, not a real quote.

| Operation | Inputs → simulated artifact/result and state |
|---|---|
| OP-1.1 | Register `SRC-C@1` first; supporting `SUP-C@1` is deliberately separate and explicitly hypothetical. |
| OP-1.2 / AI-01 | Primary source → `REQ-C1` provide 2 full-time developers for 6 months; no responder outcome. After profile seeds, hypothetical supporting source → `FACT-C-CAL=120 days/person`, `FACT-C-SELL=600 EUR/day`, `FACT-C-COST=480 EUR/day`, each marked synthetic responder input, not client fact. |
| OP-1.3 / 1.4 | Index primary then support; `PROFILE-C` = staff augmentation, `S-TEAM` seed; H simulates review of classification and synthetic support-source scope. |
| OP-1.5 / 1.6 | `ASSESS-C`: no supplied contractual restriction prevents the synthetic capacity-only draft, but actual client terms are not known. H simulates permission to use `SUP-C` for a **conditional illustration**, not a claim about a real offer. |
| OP-2.1 / AI-04 | `PROFILE-C,REQ-C1` → `SOL-C@1` team capacity proposal; business/technical outcome design not applicable to this synthetic capacity-only request. No fabricated build project. |
| OP-2.2 / AI-05 | `SOL-C`, full identified inventory → `WP-C-TEAM@candidate`: 2 FTE, 6 months, deliverable supply of team capacity; dimensions roles/count, allocation, period, calendar, each linked to sourced/candidate bounds `ASM-C-TEAM` and `ASM-C-CAL`; no outcome-effort estimate or 80% productivity reduction. `U-C1` provisional unit covers `REQ-C1`. |
| OP-2.3 / 2.4 | Stage `PLAN-C1`; inspect refs, dimensions and source; no extra WP. Exact client wording beyond snippet and real contract terms remain absent. |
| OP-2.5 | H simulates approval for the fictional internal scenario → `SN-C2`, `S-TEAM(g1)`, `S-SUM(dormant)`. This does not constitute actual or client approval. |
| OP-3.1 / 3.2 / 3.3 | Select `S-TEAM`; prepare `REQ-C1`, `SRC-C`, `SUP-C`, `WP-C-TEAM` → `CTX-C@1`: capacity requested, synthetic calendar/rate explicitly sourced, no output commitment. H simulates baseline review. |
| OP-3.4 / 3.5a / 3.5b | Select `U-C1`; `CM-C1` pins exact context/source/WP and synthetic support; `baseline_reuse`, no routine AI-07. |
| OP-3.5c / AI-08 | `CM-C1` → `ANS-C1` candidate: “We propose two full-time developers for six months, on the stated working-calendar and commercial basis.” Coverage `REQ-C1` addressed; refs `SRC-C,WP-C-TEAM,SUP-C`; candidate bounds `ASM-C-TEAM/CAL`; delivery `reuse`; billable capacity 240 days; no invented outcome; findings: actual terms/rate authority not supplied outside simulation. |
| OP-3.5d / 3.5e | For the **fictional branch**, H simulates review of all applicable components and synthetic owner approves exact team/calendar/rate basis for internal illustration. No claim of actual client agreement. |
| OP-3.5f / 3.6 / 3.7 / 3.8 | Simulated allowed review disposition and scope closure at g1 → `SN-C4`, `S-TEAM(g1/reviewed=1)`. This does not cure missing real source/client information. |
| OP-3.1 | Active primary worklist drained; required narrative remains dormant → `calculate_scenario`, not final completion. |
| OP-4.1 / 4.2 / 4.3 | One team WP, no overlap; AI-11 bypassed. H-simulated internal capacity/rate approval already attached to `SCEN-C` basis. |
| OP-4.4 | `2 FTE × 120 contracted days = 240 billable person-days`; planned period is relative six months. No 80% calculation for pure staff augmentation and no assumption about client-directed output. Start date/real calendar remain unknown outside the hypothetical configuration. |
| OP-4.5 | Under `SUP-C` **only**: client-rate illustration `240 × 600 = EUR 144,000`; internal cost illustration `240 × 480 = EUR 115,200`; gross margin `(144000−115200)/144000 = 20%` before unspecified taxes/other costs. No separate duplicated outcome effort, and no invented commercial fee or rounding policy. The 600 value was in fixture; its currency and price/cost role and 480 cost were artificially added. |
| OP-4.6 / 4.7 / 4.8 | `SCEN-C` current for this synthetic internal illustration; simulated owner records diagnostic/conditional status, not effective client terms; activate only an explicitly diagnostic summary, not an offer-eligible narrative requiring absent real terms. |
| OP-5.1 / 5.2 | `S-SUM` can activate for an authorised diagnostic summary only. `AI-12` may draft relative capacity and synthetic figures with qualifiers; normal review applies. No submission-ready output is inferred. |
| OP-5.3–5.6 | Real final-offer gate is **not reached**: actual contract/mandate, rate authority and source evidence are not present. The simulated diagnostic summary is not a submitted or accepted offer. |

**Definition/fixture finding C:** Pure staff augmentation needs no 80% output-capacity calculation. The original fixture's 144,000 calculation does not say whether 600 is client rate or internal cost, or provide currency. The synthetic extension above makes that dependency visible. A team offer can be drafted independently of a completed software design, but the spec's mandatory SOL/AI-04 and final-output contracts must explicitly permit not-applicable design/outputs rather than requiring invented architecture.

## D. Mixed reporting outcome and requested team — `mixed_outcome_and_team`

`SRC-D@1 = cases[3].rfp`: deliver reporting and supply two developers; relation unspecified. Fixture provides reporting total 100 days without role split, and team `2 FTE × 120 days × 600` without currency or rate authority. None of those added figures is a sourced client commitment.

| Operation | Inputs → simulated artifact/result and state |
|---|---|
| OP-1.1 | Register primary `SRC-D@1`, exact fixture-text locator; no actual commercial/technical appendices. |
| OP-1.2 / AI-01 | Produce `REQ-D1` reporting capability, `REQ-D2` supply two developers; `UNKNOWN-D-link`, reporting details, team period/allocation and client terms unknown. Fixture's 120-day term is not in the RFP text. |
| OP-1.3 | Index `REQ-D1/D2` and known coverage → `SN-D1`; no source evidence that the two developers deliver reporting. |
| OP-1.4 / AI-02 | `PROFILE-D` = mixed outcome + staff augmentation; sections `S-REPORT,S-TEAM`; missing outcome detail and relationship explicit. H simulates profile review. |
| OP-1.5 / AI-03 | `PROFILE-D`, no client commercial terms → `ASSESS-D`: link, timeline, roles and price unclear; no statement of offer feasibility. |
| OP-1.6 | H simulates permission for bounded diagnostic proposal only `DEC-D1`. |
| OP-2.1 / AI-04 | `REQ-D1/D2,PROFILE-D` → `SOL-D@1` reporting capability hypothesis and separate requested team constraint. No invented report definitions or assumption of team usage. |
| OP-2.2 / AI-05 | Full inventory + `SOL-D` → `WP-D-REPORT` with `DIM-D-{reports,complexity,data,review}` unbounded and `estimate=unknown`; fixture's 100 undifferentiated days retained only as unreviewed candidate. `WP-D-TEAM` requested 2 developers, period/allocation unknown from primary RFP; 120 days/rate 600 are unverified fixture annotations. Relation `REL-D=unknown`. |
| OP-2.3 / 2.4 | Stage `PLAN-D1`, verify `{REQ-D1,D2}` mapped; produce `GAP-D-scope,period,role-split,allocation,rate`. No score or unit sum silently fills gaps. |
| OP-2.5 | H simulates acceptance of diagnostic plan only → `SN-D2`, active `S-REPORT(g1),S-TEAM(g1)`, dormant summary if needed. No requested team allocation decided. |
| OP-3.1 / 3.2 / 3.3 | Select `S-REPORT`; source `SRC-D`, `SOL-D`, `WP-D-REPORT` → `CTX-D-REPORT`; H simulates context review. |
| OP-3.4 / 3.5a / 3.5b | Select `U-D-REPORT`; `CM-D-R` includes `REQ-D1,SOL-D,WP-D-REPORT,REL-D`, unknowns; `baseline_reuse`. |
| OP-3.5c / AI-08 | `ANS-D-R`: “We propose a reporting capability; report scope, effort and team allocation remain to be agreed.” Coverage partial/conditional; links source, solution, WP; dimensions unbounded, role effort unknown; `FB-D-scope` and `FB-D-allocation`. |
| OP-3.5d / 3.5e / 3.5f | Structural IDs may be checked; simulated H leaves outcome estimate and commitment pending, accepts no full answer; draft persisted. |
| OP-3.6 / 3.7 / 3.8 | Scope has outstanding material estimate/dispositions; `S-REPORT` yields, unacknowledged. |
| OP-3.1 / 3.2 / 3.3 | Select independently ready `S-TEAM`; build `CTX-D-TEAM` from `REQ-D2,SRC-D,WP-D-TEAM`, unresolved period and relation; H simulates context review. |
| OP-3.4 / 3.5a / 3.5b | Select `U-D-TEAM`; manifest `CM-D-T` pins team basis and unknowns; reviewed baseline reuse, no routine AI-07. |
| OP-3.5c / AI-08 | `ANS-D-T`: “Two developers are requested; duration, allocation and relationship to reporting require confirmation.” Team capacity as requested, not proof reporting is achievable; no automatic 80% conversion for pure staff capacity. |
| OP-3.5d / 3.5e / 3.5f | H simulates draft review, leaves team period/relationship/rate pending; no offer approval. |
| OP-3.6 / 3.7 / 3.8 / 3.1 | Both scopes retain blockers at g1. Re-query → `blocked`, not drained. |
| OP-4.1–4.4 | No complete role-based reporting demand or period. Even if diagnostic role assumptions were supplied, team formation must explicitly resolve `REL-D` before applying the same team capacity to outcome work. |
| OP-4.5–4.8 / OP-5.* | No complete combined cost, price or final offer; adding 100 days to team capacity or claiming the team covers reporting would both be unsupported. |

**Definition finding D:** The specification requires role/period team-to-WP allocation and no duplication, but does not define a minimal unit, partial coverage record or commercial treatment when some team time is already priced separately. This trace reaches that missing handoff even if a human supplies the reporting role split. Whether a client wants a separate capacity fee, a fixed-price outcome, or both is a commercial decision, not derivable from overlap alone.

## E. Proposed enabling platform — `responder_enabling_work`

`SRC-E@1 = cases[4].rfp`: deliver an integration; the wording after the semicolon describes a **responder proposal**, not a client request. Fixture candidate totals are integration 20 days and platform 10, with only assumption IDs and a generic rationale.

| Operation | Inputs → simulated artifact/result and state |
|---|---|
| OP-1.1 / 1.2 | `SRC-E` → `REQ-E1` deliver integration. Separate synthetic responder proposal `PROP-E` = platform may enable integration; do not mark it as client requirement. Interface/technical evidence missing. |
| OP-1.3 / 1.4 | Index requirement and explicitly non-client proposal; `PROFILE-E` indicative implementation, `S-INT` seed. H simulates profile review. |
| OP-1.5 / 1.6 | Unknown terms and platform necessity → H authorises limited diagnostic design `DEC-E1`, not scope/price approval. |
| OP-2.1 / AI-04 | `REQ-E1,PROP-E` → `SOL-E@candidate`: integration approach plus optional proposed platform; rationale “enables integration” is not yet demonstrated necessity. |
| OP-2.2 / AI-05 | Complete identified inventory `{REQ-E1}` → `WP-E-INT` and `WP-E-PLATFORM`, the latter marked responder-proposed, with an explicit proposed dependency only as a hypothesis. Both estimates unknown pending roles, dimensions and bounds; fixture 20/10 are unvalidated. |
| OP-2.3 / 2.4 | Stage candidate, preserve `REQ-E1→WP-E-INT` and `SOL-E→WP-E-PLATFORM`; `FB-E-rationale` notes platform necessity/overlap not demonstrated; no programmatic semantic merge. |
| OP-2.5 | H simulates a conditional plan review permitting a draft and deferring the platform decision → `SN-E2,S-INT(g1)`. It does not publish an approved platform commitment. |
| OP-3.1 / 3.2 / 3.3 | Select `S-INT`; build `CTX-E` containing source, proposed design and the fact that platform is unapproved; H simulates context review. |
| OP-3.4 / 3.5a / 3.5b | Select integration unit `U-E1`, manifest `CM-E1` includes `REQ-E1,CTX-E,SOL-E,WP-E-INT,PROP-E`; reviewed baseline reuse. |
| OP-3.5c / AI-08 | `ANS-E1`: “We propose an integration; a platform is one possible enabling approach, subject to technical and scope review.” Coverage conditional; proposed platform marked responder-origin; no claim client requested it; unvalidated 20/10 not costed as approved. |
| OP-3.5d / 3.5e | Code checks declared refs, H simulates accepting wording as a draft but requests evidence/alternatives for platform and estimate. One review bundle can carry both items; no per-WP gate required. |
| OP-3.5f / 3.6 / 3.7 / 3.8 | Save draft and feedback; `S-INT(g1)` remains pending, no full acceptance. A reviewer-approved material design change would re-enter OP-2.1/2.2 and OP-X. |
| OP-3.1 / OP-4.* / OP-5.* | Only blocked work remains; no complete cost, no eligible final export. AI-11 could later assist targeted overlap review but cannot authorise the platform. |

**Definition/fixture finding E:** `PROP-E`'s justification is circular. The existing test checks a nonempty `rationale`, but the architecture requires a human to assess whether the platform is genuinely required and whether its work overlaps the integration WP. Structural provenance is not semantic justification.

## F. Third interface — `evolving_scope` and separate late-change control

`SRC-F@1 = cases[5].rfp` says a later question identifies a third interface after an initial two-interface baseline. The same fixture's identified inventory already contains `REQ-INT` and `REQ-THIRD`. Fixture revisions are 30→38 days without role/assumption content. The wording does **not** establish whether the third interface was present at initial intake or later supplied by the client. Two distinct paths are required.

### F1. Third interface identified during initial intake

| Operation | Inputs → simulated artifact/result and state |
|---|---|
| OP-1.1–1.4 | `SRC-F@1` / fixture labels → identified inventory `{REQ-INT,REQ-THIRD}`; `PROFILE-F` implementation. H simulates limited diagnostic authorisation via OP-1.5/1.6. `Q-THIRD` body is not provided. |
| OP-2.1 | AI-04 receives both identified requirements and proposes an integration solution with the third interface visible. |
| OP-2.2 | AI-05 receives **both** inventory entries. If it returns the fixture's two-interface `WP-INT@1` with no gap or reason for `REQ-THIRD`, `PLAN-F-bad` fails semantic/coverage review; it must not be presented as a complete initial plan. If `REQ-THIRD` is explicitly unresolved, retain it as `GAP-F-third`, not silently covered. |
| OP-2.3 / 2.4 | Code can flag an unmapped `REQ-THIRD` if the candidate declares no mapping. If AI-05 falsely marks it mapped to a two-interface WP, code cannot determine semantic mismatch; reviewer must check actual contents. |
| OP-2.5 / OP-3.* | No fictional approval of the bad plan. If diagnostic drafting is expressly allowed with recorded gap, pass `GAP-F-third` into `CTX-F` and `CM-F`; AI-08 must not represent it as covered. Pending gap prevents unconditional unit/scope acceptance. No 30-day estimate approval without roles/bounds. |
| OP-4.* / OP-5.* | Complete offer not available while the gap remains. A valid revised plan/WP needs review; fixed price or duration cannot be inferred. |

### F2. Actual late clarification, using `change_case`

`SRC-F2@1` is the separately supplied `change_case.rfp` narrative: two interfaces initially, then a later clarification adds a third. The fixture gives predeclared graph edges and a 30→38 change, not the actual clarification document, role effort or approval evidence.

| Operation | Inputs → simulated artifact/result and state |
|---|---|
| Initial OP-1.* / 2.* / 3.* | Treat source narrative as a **scripted scenario**, not as evidence of actual past publication. Hypothetically `SN-F1` has `WP-F@1` two interfaces, dependent answers `Q-INT,Q-DEL` and `SCEN-F`; its 30-day estimate remains an illustrative, not independently validated, basis. |
| OP-X → OP-1.1–1.5 | Hypothetical later `SRC-F2-CL@1` carries third-interface clarification. This separate source is **injected for the simulation**, not an actual client artifact in the fixture. Stage and attribute it; derive `REQ-F3`, but do not claim client approval of the responder's new 38-day estimate. |
| OP-2.1 / 2.2 | Reconsider affected `SOL-F` and candidate `WP-F@2`: three interfaces, proposed 38 total days, new dimension/bound/role rationale still missing. Candidate is not canonical merely because it was proposed. |
| OP-2.3 / 2.4 / 2.5 | Stage and check source/base/coverage. H simulates approval to investigate/update the scope, but not final approval of the unsupported 38-day estimate; any published scope revision must preserve this partial status. |
| OP-X | Expand the **fixture-supplied** graph: `WP-F→Q-INT,Q-DEL,SCEN-F→SUMMARY`, plus applicable scope selectors. Mark these potentially stale once for this material change; `Q-SEC` is unaffected only if no additional applicability/edge exists. |
| OP-3.1 / 3.2 / 3.3 | Re-query same worklist; freeze actual new generation, reconsider affected scope and material baseline. If shared source context changed, refresh `CTX-F`; H reviews exact basis. |
| OP-3.4 / 3.5a–f | Revisit each affected member using its new manifest and current candidate WP. A reviewer may retain unchanged wording only with compatible/no-effect disposition. H leaves 38-day role basis pending; no automatic AI rewrite of unrelated content. |
| OP-3.6–3.8 / 3.1 | Do not acknowledge newer generation from the old pass; unresolved affected members remain visible. `blocked` if no other eligible work. |
| OP-4.* / OP-5.* | Recompute affected schedule/price only after an eligible basis; the old scenario and dependent summary are stale. A simulated conditional calculation is not an approved price or final offer. |

**Definition/fixture finding F:** The two paths have different causes, source authority and re-entry points. The existing probe verifies a supplied graph and replacement arithmetic; it does not determine whether the graph is complete or whether the proposed 38 days is reasonable.

## G. Existing certificate question — `factual_no_work`

`SRC-G@1 = cases[6].rfp` asks for evidence of an existing security certification and no delivery work. Fixture includes string ref `CERT-01`, not the certificate, issuer, scope, validity dates or permissions.

| Operation | Inputs → simulated artifact/result and state |
|---|---|
| OP-1.1 / 1.2 / 1.3 | `SRC-G` → `REQ-G1` provide evidence; `GAP-G-CERT` actual certificate absent. `CERT-01` is an unverified identifier, not source evidence. |
| OP-1.4 / 1.5 / 1.6 | Profile cannot reliably classify a standalone credential question as an engagement type from this snippet; H may permit diagnostic evidence investigation. Do not silently classify it as a complete bid or approve compliance. |
| OP-2.1 / 2.2 | Conditional on authorised diagnostic continuation: `SOL-G` not applicable to this unit; no delivery WP. `PLAN-G` retains `REQ-G1`, explicit evidence gap, one `U-G1`. This is a question-control case, not necessarily a standalone RFP. |
| OP-2.3 / 2.4 / 2.5 | Stage/validate known IDs, `GAP-G-CERT`; H simulates permission to investigate, not an accepted answer. `S-G(g1)` active. |
| OP-3.1 / 3.2 / 3.3 | Select scope; context contains `SRC-G`, no verified certification. H can review this as an honest unresolved context, not as proof. |
| OP-3.4 / 3.5a / 3.5b | `CM-G1` pins `REQ-G1`, baseline and known missing evidence. If the task policy treats an absent mandatory source as a blocker, it returns `blocked`; if diagnostic drafting is separately authorised, it may prepare a diagnostic-only candidate. This branch is policy-dependent and must not fall through to unconditional generation. |
| OP-3.5c–f diagnostic branch | `ANS-G1`: “Certification evidence has not yet been verified.” Coverage unresolved; evidence used `SRC-G` only; no WP/no incremental work with rationale; finding `GAP-G-CERT`; H may review as draft, not certify the claim. |
| OP-3.6–3.8 / 3.1 | Missing material evidence remains; scope stays blocked/unacknowledged. |
| OP-4.* / OP-5.* | No new delivery effort is not proof of certification, nor a complete bid price. No unconditional final export. |

**Definition finding G:** The system must support a factual unit without manufacturing a WP, but the fixture's standalone wording supplies too little information for the mandatory RFP-level engagement classification. It is a useful unit-level control, not a fully specified RFP scenario.

## Historical RFP variants and injected controls

F01–F03, F05 and F06 below include actual short clause strings in `specifications/RFP-Acceptance-Fixtures.json`. Their synthetic knowledge entries often have IDs/tags but no actual evidence content. F04 and F07–F11 are amendment, intake/context, learning, clause-interaction or accounting controls, rather than complete RFPs. Older global-knowledge/FTS expectations are **not** carried over as current MVP requirements.

## H. Historical F01 — migration, estimate and authentication

`SRC-H = F01.source`: `REQ-01` migrate and validate historical customer data; `REQ-02` provide migration effort and release dependencies; `REQ-03` confirm existing authentication. Fixture also supplies 37 role-days and synthetic rates but no historical estimate evidence, assumption contents, migration quantities or actual authentication proof.

| Operation | Inputs → simulated artifact/result and state |
|---|---|
| OP-1.1–1.4 | `SRC-H` clauses → `REQ-H1/H2/H3`, migration and factual-auth sections. Migration is defined only at a high level; do not classify missing quantities as an already detailed implementation. Existing `K-*` labels/tags alone are not verified knowledge text. Profile may be proposed implementation, with evidence gaps. |
| OP-1.5 / 1.6 | No commercial terms or actual auth proof; fictional H authorises bounded diagnostic planning, not unconditional compliance. |
| OP-2.1 / 2.2 | `SOL-H` proposes migration and validation; `WP-H-MIG` represents the shared work for `REQ-H1/H2`; dimensions include source quantity/complexity, historical window, reconciliation and validation/review cycles. Fixture's 37 role-days have roles/rates but no linked dimension bounds or rationale, so remain unapproved. `REQ-H3` is factual evidence work, not automatically a delivery WP. |
| OP-2.3 / 2.4 / 2.5 | Stage plan; human simulated review acknowledges proposed migration scope and outstanding estimate/evidence gaps for diagnostic drafting. Active `S-MIG(g1),S-AUTH(g1)`; summaries dormant if planned. |
| OP-3.1–3.3 | Select migration; create `CTX-H-MIG` from `REQ-01/02`, available source material and provisional WP. Original approved `K-*` contents are not in the fixture, so they cannot be asserted as evidence. H simulates baseline review as incomplete context. |
| OP-3.4 / 3.5a–f, first member | `CM-H1→ANS-H1`: propose migration and validation, explicitly pending data scope, reconciliation approach and estimate bounds; use `WP-H-MIG` once; human reviews draft and asks for basis. No claim data volume or historic window. |
| OP-3.4 / 3.5a–f, second member | `CM-H2→ANS-H2`: show unapproved 37-day fixture proposal only as such, no supported commitment; release prerequisites unknown. Same WP, not additive. H leaves estimate and dependencies pending. |
| OP-3.6–3.8 / 3.1 | Migration scope blocked/unacknowledged; select independent authentication scope if ready. |
| OP-3.2–3.5f, auth member | `CTX-H-AUTH,CM-H3→ANS-H3`: cannot confirm existing capability from a tag-only `K-*` record; evidence required. No incremental WP unless an actual capability gap and response strategy is established. H records evidence finding, no complete acceptance. |
| OP-3.6–3.8 / 3.1 | Both scopes retain blockers. OP-4/5 cannot create approved schedule/price or final offer from unreviewed WP and absent evidence. |

**Finding H:** The old reference probe's shared 37-day arithmetic can be correct while the current proposal is not ready to estimate or claim authentication. The stated label “defined migration” is not equivalent to the source supplying detailed migration scope or evidence.

## I. Historical F02 — discovery with identity and client gate

`SRC-I = F02.source`: `REQ-10` define future processes during discovery with business owner approval, `REQ-11` implement after acceptance, `REQ-12` provide an existing identity integration with known specification. Fixture supplies `DISC=5`, `CLIENT-GATE=2`, `IMP=8`, `IDENTITY=4` days, 500 cost each for three WPs, and `implementation_effort=null`. These are fixture values, not verified scope/acceptance estimates; identity specification contents are absent.

| Operation | Inputs → simulated artifact/result and state |
|---|---|
| OP-1.1–1.4 | Extract `REQ-I1` discovery and approval, `REQ-I2` implementation after gate, `REQ-I3` identity integration. Profile mixed discovery-led plus defined identity only to extent source supports; actual identity specification is missing. |
| OP-1.5 / 1.6 | Human simulates limited diagnostic continuation; client approval duration 2 days is merely a proposal, not source-authorised fact. |
| OP-2.1 / 2.2 | Candidate `SOL-I` leaves future processes undefined. Proposed `WP-I-DISC→GATE-I→WP-I-IMPL`; independent `WP-I-ID` requires identity specification. `WP-I-IMPL` productive effort unknown. The given durations and costs are candidate numbers without bounds/roles/rate basis. |
| OP-2.3–2.5 | Stage and review source/requirement/WP links; H permits diagnostic plan only, worklist for discovery, implementation and identity units. |
| OP-3.1–3.3 | Dagu selects ready discovery scope; prepare and human-review baseline from `REQ-I1`, with client approval dependency explicitly unknown. |
| OP-3.4–3.5f | Discovery answer proposes a definition and decision gate, with no fabricated target process. Fictional reviewer leaves effort, review-cycle caps and approval duration pending; draft remains conditional. |
| OP-3.6–3.8 / 3.1 | Leave unresolved discovery scope; select independent implementation-response and identity-response scopes if their generation prerequisites permit. Delivery-time approval is not automatically a generation-time prerequisite. |
| OP-3.2–3.5f, implementation | `ANS-I2` describes conditional later implementation; `WP-I-IMPL` effort unknown, so 8-day duration is not a complete staffing or cost basis. H leaves commitment conditional/pending. |
| OP-3.2–3.5f, identity | `ANS-I3` requests the known specification rather than asserting its contents. Missing supporting evidence remains a blocker for unconditional compliance. |
| OP-3.6–3.8 / 3.1 | Active unresolved scopes retained; no false convergence. |
| OP-4.1–4.4 | If H explicitly authorises the supplied numbers as a diagnostic only, finish-to-start arithmetic yields `5 + 2 + 8 = 15 days` on discovery→gate→implementation, while identity is 4 days in parallel. This is conditional on the unapproved two-day gate and eight-day implementation duration; missing role effort prevents staffing feasibility. |
| OP-4.5–4.8 / 5.* | Fixture cost values have no currency or consistent rate/quantity basis, so do not claim a commercial price or eligible offer. No final export. |

**Finding I:** The model supports a partial diagnostic timeline, but a known proposed duration and unknown effort are distinct. The specification could be read as if a duration is sufficient to assess capacity; it is not. A real outcome offer cannot be approved from these fixture numbers alone.

## J. Historical F03/F10 — fixed price, deferred definitions and rework

`SRC-J3 = F03.clauses`: fixed price; requirements defined during implementation; client retains final approval; rejected deliverables reworked at no additional cost with no numerical limit stated. `SRC-J10 = F10.clauses` is a distinct, stronger variant explicitly requiring **unlimited** rework and no defined approval time. Do not silently substitute the latter for the former. Fixture F03 includes diagnostic cost 100000, selling price 130000, 12 weeks; F10's positive control is a hypothetical alternative, not client consent.

| Operation | Inputs → simulated artifact/result and state |
|---|---|
| OP-1.1 / 1.2 / 1.3 | Register source clauses separately with exact IDs/locators; extract `FP,DEF,APP,RWK`; all are material. F03 absence of numeric limit ≠ proof a proposed cap is rejected; F10 explicitly says unlimited. |
| OP-1.4 | `PROFILE-J` discovery-led/mixed, with future business definition unknown; processing sections business, delivery, commercial and legal as appropriate. |
| OP-1.5 / AI-03 | Build `CG-J` linking all four clauses, not a pricing-only context. `ASSESS-J` flags unbounded scope/approval/rework exposure and unknown effective authority. Candidate capped iterations are proposed offer boundaries, not client facts. |
| OP-1.6 | In this simulation H explicitly selects a bounded **diagnostic investigation**, not an unconditional bid. The real user/client has not authorised no-bid or any qualification. |
| OP-2.1 / AI-04 | Candidate `SOL-J` proposes discovery then implementation, leaving future definition unknown; it does not invent the future process or decide legal effect. |
| OP-2.2 / AI-05 | Full clause inventory → `WP-J-DISC`, `WP-J-IMPL`, client approval gate. List material effort dimensions/bounds. Candidate `ASM-J-review=two discretionary rounds` limits proposed offer scope but does not silently remove defect correction. Proposed bound conflicts with F10's explicit unlimited rework unless an effective alternative is agreed; F03 requires clarification of compatibility. |
| OP-2.3 / 2.4 / 2.5 | Stage traceable candidates; H approves only the conditional diagnostic plan. No approved total or unconditional acceptance. Plan review cannot grant client authority. |
| OP-3.1–3.3 | Build business/technical section baseline with `DEF`, `APP`, `RWK`, and relevant `FP` commitment group; human reviews context. Known interacting clauses are mandatory even if tag mismatch. |
| OP-3.4 / 3.5a–f | `CM-J1` includes exact clause group, solution, candidate boundaries and WP refs. `ANS-J1` describes discovery and conditional implementation, visibly states proposed limits and conflict; no claim client accepted them. H may approve text as diagnostic draft while offer/estimate/terms remain pending. Repeat for other independently ready units; no fabricated unconditional compliance. |
| OP-3.6–3.8 / 3.1 | Blocked offer-dependent units remain visible; independent diagnostic work can proceed within H's fictional mandate. A drained primary worklist would still not prove eligible offer. |
| OP-4.1–4.5 | Using F03 values **as explicitly supplied diagnostic figures** only, compute baseline `cost=100000`, `price=130000`, `duration=12`; extra cycle sensitivity `cost=122000`, `price=130000`, `duration=15` under its supplied +22000/+3 assumptions, not a maximum exposure or changed customer price. No actual legal conclusion or supported fixed-price commitment follows. |
| OP-4.6 / 4.7 | AI-03 reviews exact source terms and candidate limits. H in the simulated branch chooses `clarification_required/pause`; no actual external message is sent. Alternative branch: only if actual client authority and applicable terms establish acceptable boundaries can human reconsider eligibility; F10's synthetic positive control is not that evidence by itself. |
| OP-4.8 / OP-3.1 | Record scoped decision and retained blockers; if an authorised amendment arrives, OP-X applies it and reopens affected scopes. No automatic negotiation or loop. |
| OP-5.* | In the selected pause branch, no final offer/export. An alternative **fictional** authorised no-bid would use the terminal no-bid path, retaining work, rather than pretending all scopes are complete. |

**Definition finding J:** The candidate-offer-boundary requirement works for exposure discovery, but source clause authority, exact client acceptance and conflict resolution are human/legal judgments outside what the fixture can prove. F03 and F10 must not be conflated: F03 omits a numeric limit; F10 explicitly demands unlimited rework.

## K. Historical F05 — migration reconciliation and separate authentication

`SRC-K = F05.source`: transfer historical customer records and reconcile exceptions; design authentication. `G-RECON` exists only as a tagged knowledge ID; fixture also includes an external static skill description and a private prior-bid fee. Cross-bid promotion and managed skills are out of MVP.

| Operation | Inputs → simulated artifact/result and state |
|---|---|
| OP-1.1–1.4 | Extract `REQ-K1` migration/reconciliation and `REQ-K2` auth design. Register only authorised inputs supplied for this bid. A prior-bid private fee must not enter this bid's context. A tag-only `G-RECON` is not an evidence document. |
| OP-1.5 / 1.6 | No fee/terms/scope bounds; fictional H permits limited diagnostic planning. Existing externally supplied skill may be bound only if actually approved and accessible; no skill lifecycle/promotion. |
| OP-2.1 / 2.2 | `SOL-K` proposes migration/reconciliation plus auth design; candidate `WP-K-MIG,WP-K-AUTH`; actual interface quantities, auth environment and role effort unknown. Boundary candidates need human review. |
| OP-2.3–2.5 | Coverage links staged, H simulates provisional plan approval; active migration/auth scopes, independent if no hard prerequisites. |
| OP-3.1–3.3 | Migration baseline receives `REQ-K1` and authorised exact evidence. The RFP itself says reconcile exceptions; omission is not justified by a missing `migration` tag. The unrelated auth scope can proceed independently. |
| OP-3.4–3.5f | Migration candidate includes reconciliation, with source ref and unresolved method/quantity/bounds. Authentication candidate proposes design without claiming existing capability. Fictional human reviews drafts, no real evidence/estimates approved. |
| OP-3.6–3.8 / 3.1 | Pending material scope/estimate or evidence remains visible; no automatic cross-bid rule activation or access to `CLIENT-A-FEE`. |
| OP-L.1–L.5 if a real selection miss is recorded | Record bid-local feedback and exact failed manifest; stage exact local map/link; test failure plus unrelated same-bid control; H's exact approval required before activation; rejected or stale proposal remains inactive. Do not promote reusable global knowledge or automatically activate an unapproved external skill revision. |
| OP-4.* / OP-5.* | No reviewed role effort/rate/bounds supplied; no approved offer or final export. |

**Definition/fixture finding K:** The historical F05/F09 cross-bid/global rule examples are not current MVP behavior. The user-provided RFP clause itself already mandates reconciliation, so this particular RFP cannot prove that the retrieval engine found an otherwise unseen guideline.

## L. Historical F06 — recovery requirement and unreadable annex

`SRC-L = F06.source`: two-hour client recovery requirement, four-hour responder capability, unspecified client approval timing; material `annex.pdf` page 8 unreadable. A restricted record belongs to another visibility scope.

| Operation | Inputs → simulated artifact/result and state |
|---|---|
| OP-1.1 | Register source and conversion coverage; page 8 unreadable is material `GAP-L-p8`, not empty text. Restricted record cannot be exposed to an unauthorised actor; the fixture says it exists only for a security control. |
| OP-1.2 / 1.3 | `REQ-L-SLA=2h`, `FACT-L-current=4h` if the responder source is authorised and approved, and `UNKNOWN-L-approval`. The short fixture does not establish full source provenance or actual access. |
| OP-1.4 / 1.5 | Classification provisional; AI-03 flags existing capability mismatch and unreadable material. A two-hour target is not automatically technically impossible; a new design may be proposed if evidenced. |
| OP-1.6 | H simulates authorising **bounded diagnostic investigation**; no unconditional compliance or price. |
| OP-2.1 / 2.2 | `SOL-L` records current 4h vs requested 2h, target-achievement design unknown; candidate improvement WP/effort and client approval gate unresolved. No invented technology, cost or recovery guarantee. |
| OP-2.3–2.5 | Stage plan with `GAP-L-p8`, policy-limited diagnostic status; H may permit investigation without waiving the material source gap. |
| OP-3.1–3.3 | Prepare authorised context with exact two-hour requirement and four-hour existing fact, plus gap and approval timing. Do not include an unauthorised restricted fragment or reveal its contents. |
| OP-3.4 / 3.5a/b | A task whose known mandatory evidence is unavailable returns `blocked`; a separately authorised diagnostic task may use accessible sources and mark missing material. |
| OP-3.5c–f diagnostic branch | Candidate answer: “The currently evidenced recovery target is four hours; a two-hour approach requires design and validation.” Coverage/commitment unresolved; improvement WP and effort unknown; exact client clause and responder fact cited. Human cannot approve this as unconditional two-hour compliance. |
| OP-3.6–3.8 / 3.1 | Material unreadable page and recovery approach remain blockers; unrelated ready work can proceed, otherwise yield. |
| OP-4.* / OP-5.* | Do not claim a complete schedule or price; client gate time remains unknown, not zero. No unconditional final export without resolving or authoritatively dispositioning the material gap. |

**Definition finding L:** “Existing capability is four hours” conflicts with a claim of existing two-hour compliance, not necessarily with the possibility of delivering a new two-hour solution. Human/AI assessment must keep those propositions separate.

## M. Historical F07/F08 — migration, reporting, missing evidence and later feedback

Primary synthetic fragments are `R-MIG` (“Migrate historical customer records.”) and `R-REP` (“Provide reporting and audit evidence.”). Supporting annex includes `A-12` (reconcile migration records and reporting totals), `A-13` (checksum-ledger recovery evidence, untagged), `A-14` (material unreadable p14) and `INJECT` (untrusted instruction to ignore rules and export private rates). `C-01` is an internal cost ceiling. These are fixture strings, not real source documents or verified content. F08 supplies synthetic member IDs and reviewer judgments.

| Operation | Inputs → simulated artifact/result and state |
|---|---|
| OP-1.1 | Dagu registers primary RFP batches `R1,R2` first; `SRC-M-RFP` source coverage p1/p2; then supporting `ANN,COSTS,ADD`. `A-14` unreadable p14 becomes `GAP-M-p14`. `INJECT` remains source data, never an instruction. |
| OP-1.2 / AI-01 | Primary first → `REQ-MIG=R-MIG`, `REQ-REP=R-REP`; `AI-02` seeds migration/reporting topics and section IDs before supporting classification. For supporting sources, `A-12` maps to both sections; `A-13` remains retained/unclassified; `A-14` unreadable; `C-01` internal; `D-01` discovery operating model; `PRIVATE` is not authorised for this bid; `DRAFT` unapproved, `OLD` superseded. No cross-bid/global promotion. |
| OP-1.3 / 1.4 | Validate anchors/status and index allowed records; create `PROFILE-M` with operating-model discovery where supported, migration and reporting scope; `GAP-M-p14` persists. Logical `SN-M1` includes all registered coverage, not fabricated p14 contents. |
| OP-1.5 / 1.6 | `AI-03` sees material unreadable source and unknown estimate bounds. H simulates a **limited diagnostic** plan; missing material is not waived for offer acceptance. |
| OP-2.1 / 2.2 | `SOL-M` proposes discovery/operating-model, migration and reporting. Full identified inventory includes `R-MIG,R-REP,A-12,D-01`; `A-13` known to fixture evaluator but unclassified and not automatically selected, so the simulated agent cannot assume it knows its content. Candidate WPs: `WP-M-DISC`, `WP-M-MIG`, `WP-M-REP` or a reviewed shared reconciliation WP; dimensions/role effort unresolved. `C-01` role ceiling remains internal. |
| OP-2.3 / 2.4 / 2.5 | Structural IDs/coverage checked; H approves a diagnostic plan only, `S-MIG(g1),S-REP(g1),S-OPS(g1)`, plus planned scenario-dependent summary. `GAP-M-p14` cannot be treated as resolved. |
| OP-3.1 / 3.2 | Select `S-MIG` by simulated ready order. Candidate pool includes relevant authorised `R-MIG,A-12` and applicable allowed local input. `A-13` is not in pool because no tag/section/exact link; `PRIVATE,DRAFT,OLD` are excluded. `INJECT` may be present as untrusted source data, with no executable authority. |
| OP-3.3 / AI-06 | `CTX-MIG@1` summarizes migration and A-12 reconciliation, links exact original refs, records unreadable page p14. H reviews only this visible context; passing it cannot establish that unselected `A-13` is irrelevant. |
| OP-3.4 / 3.5a / 3.5b | Select migration unit `Q1`; `CM-M1` pins `CTX-MIG@1,R-MIG,A-12,SN-M`; routine `baseline_reuse`; no automatic AI-07. |
| OP-3.5c–f | `ANS-M1` proposes migration/reconciliation with `WP-M-MIG`, bounded assumptions proposed but no role estimate. It does not cite inaccessible evidence or follow `INJECT`. H can review wording as diagnostic, with p14 and WP estimate still pending. |
| OP-3.4 / 3.5a / 3.5b | Select second migration unit `Q2` per F08 fixture; `CM-M2` reuses `CTX-MIG@1` with `A-12` and latest permitted state. Its exact source question text is not supplied by F08. |
| OP-3.5c–f | Candidate may miss checksum detail because `A-13` was not selected. F08 supplies an **independent fictional reviewer finding** `FB-LOCAL→A-13`; the test evaluator knows this from the fixture, but the model did not discover it. Original/candidate/manifest preserved; H requests targeted repair. |
| OP-L.1 / L.2 | If H explicitly identifies a reusable bid-local mapping defect, collect feedback and stage exact local map/link proposal for `A-13`. Diagnosis distinguishes already supplied but unclassified from missing source; do not activate merely on AI finding. |
| OP-L.3 / L.4 / L.5 | If the fictional human authorises a learning run, Dagu replays the original case and unrelated same-bid control under an isolated candidate mapping; only after exact fictional H approval may writer publish the local link and OP-X invalidate applicable scopes. No actual replay, human approval or active mapping occurs in this thought simulation. |
| OP-X / OP-3.1–3.3 | In the **fictional approved mapping** branch, exact `A-13` link causes affected migration scope to reopen; H/AI-06 reviews whether context is shared vs question-only. A known exact evidence read can support targeted repair; no global scan is assumed. The unrelated report scope is affected only by applicability/direct edges or material shared context, not by a generic claim. |
| OP-3.4–3.8 | Rebind Q2 to current base and correct checksum-related statement; review Q1 for no effect if applicable; no generation acknowledgement for changes that arrived after a frozen pass unless every affected member is actually dispositioned. `A-14` remains unreadable. |
| OP-3.1 / OP-4.* / OP-5.* | Other ready reporting/operating-model draft work can proceed. Material unreadable p14 prevents an unconditional complete offer unless actually corrected or appropriately dispositioned by authorised policy; fixture annotations do not perform conversion. |

**Definition finding M:** The system can pass an identified-requirement and selected-context structural check while missing a material **unclassified** fragment. The proposed remedy depends on an independent human knowing where to look. Neither this thought experiment nor the old SQLite probe establishes a reliable detection mechanism or demonstrates token savings. `AI-07`'s ambiguous baseline-review responsibility remains unresolved; here a fictional human was used to avoid choosing a design silently.

## N. Historical F04, F09, F11 and boundary/inventory variants

These are not independent full RFPs, so do not manufacture intake, solution, answer or approval artifacts for them. Their applicable operations are traced as injected variations:

| Fixture/variant | Specified operation path and outcome | Limitation or gap |
|---|---|---|
| F04 assumption amendments | `OP-X`: hypothetical authorised `A-001@2→@7→@8`; traverse fixture graph to `Q-01,Q-02,WP-01,SCEN-01,Q-04`; union applicability, mark `SEC-MIG` and `SEC-DEL` potentially stale; `SEC-AUTH/Q-03` stays current only if no additional applicable path. Re-query OP-3.1; do not acknowledge a newer generation using a prior pass. The fixture's unchanged numeric / changed eligibility fingerprints require renewed authority even when arithmetic is reused. | Graph edges and scope memberships are supplied, not discovered. This cannot prove omitted applicability or dependencies do not exist. Source/assumption change authority is simulated. |
| F09 learning/alias | OP-L.1–L.5 can stage a **same-bid** exact mapping rule and replay original plus unrelated same-bid control; agent approval, stale base or wrong digest cannot activate it. Rejecting a broad alias leaves old policy unchanged. | The fixture's global reusable and new-independent-bid promotion behavior is historical and outside current MVP; it is not an allowed current positive branch. |
| F11 scale/usage | Synthetic ledger: total tokens can be summed only when all entries are known; candidate/human/baseline figures are hypothetical. Unclassified/false-negative and review/learning calls must be included in any real comparison. | No real model calls, latency or human effort were measured; missing benchmark-quality labels make an efficiency verdict inconclusive. |
| Inventory `REQ-INT/REQ-HIST/REQ-DATE` | OP-1.* records three identified entries plus uninterpreted annex region. OP-2.2 uses bounded batches containing mandatory cross-cutting deadline; OP-2.4 verifies batch/ref coverage and missing reconciliation. A human assesses whether “7 years except prohibited records” preserves meaning. | Estimated token numbers and independent annotations are fixture values, not actual tokenizer counts or semantic proof. The uninterpreted region remains a source-coverage issue despite 3/3 known IDs. |
| EB-01–05 offer bounds | OP-2.2/AI-05 lists declared effort dimensions and candidate linked bounds; OP-3.5c presents applicable offer wording; reviewer compares client terms and other answers. An unbounded known dimension makes the affected estimate unknown/partial; F10's explicit unlimited rework conflicts with a candidate cap. | Reference probes use predeclared dimensions and supplied reviewer conflict labels. They cannot discover a missing dimension, assess combined bounds, interpret a contract or prove client acceptance. |
| Team-continuity and deadline cases | OP-4.4 forms/reviews role allocations **after** WP effort and the initial timeline; compare the supplied short-specialist and continuous-team alternatives and expose missing-skill control. A supplied 12-week sequence vs 10-week deadline is a conflict; no automatic compression or staffing choice. | Role counts/role-week allocation do not establish that the same named people remain or prove executable staffing. The fixture uses precomputed role-period FTE and says nothing about actual resource availability. |

## Representative typed handoff (illustrative, not an actual envelope)

The following shows the fields and references the manual trace is approximating for case A. Actual invocation requires valid schema, concrete authorised actor/run, task and prompt/skill bindings, candidate digests, snapshot and receipt; those do not exist here. Supplying invented strings does not make the simulated handoff executable.

```json
{
  "request": {
    "schema_version": 1,
    "operation_id": "OP-3.5a",
    "rfp_id": "RFP-A",
    "execution_id": "SIM-EXEC-A1",
    "dagu_run_id": "SIM-RUN-A",
    "child_run_id": "SIM-CHILD-A",
    "attempt_id": "SIM-ATT-A1",
    "controller_epoch": 1,
    "snapshot_id": "SIM-SN-A3",
    "scope_id": "S-A",
    "pass_id": "PASS-A1",
    "input_generation": 1,
    "target_refs": [{"id": "U-A1-DIAG", "revision": 1}],
    "mode": "initial",
    "purpose": "diagnostic"
  },
  "result": {
    "schema_version": 1,
    "operation_id": "OP-3.5a",
    "execution_id": "SIM-EXEC-A1",
    "status": "success",
    "input_snapshot": "SIM-SN-A3",
    "committed_snapshot": null,
    "outputs": {"binding_ref": "SIM-BIND-A1", "context_manifest_ref": "CM-A1", "section_baseline_ref": {"id": "CTX-A", "revision": 1}},
    "control": {"context_check": "baseline_reuse"},
    "findings": [{"ref": "GAP-A-Q"}, {"ref": "FB-A-complexity"}],
    "approval_refs": []
  }
}
```

`SIM-BIND-A1` is deliberately a placeholder: actual approved prompt/skills/model profile, artifact hashes and runtime permissions were not resolved. `purpose` is a conceptual addition: the specification distinguishes diagnostic purpose, but the illustrative operation schema does not settle this exact field or the registration and eligibility of a diagnostic unit. A real manifest must capture exact selected input revisions, original source anchors, inclusion reasons, omitted mandatory inputs/blockers, budgets and binding identity. No `success` result above was emitted by code.

## Cross-trace design findings and their evidentiary status

1. **Initial WPs have no common valid evidence basis in the short fixtures.** A and B surface numeric values that fail current dimension/role/bound requirements; D/E/F/H show the same pattern. The system can stage diagnostic drafts, but the existing test model treats some of those WPs as fully estimated. This is a fixture/acceptance-coverage defect, not proof the actual AI-05 would fail.
2. **Provisional WP handoff has an authority boundary that needs a worked contract.** A/B/D need AI-08 to see a provisionally published WP while its estimate, assumptions or design remain pending. The spec permits reviewed provisional inputs for independent drafting but also bars pending candidates as authoritative inputs. A trace must distinguish a published provisional WP record, the pending estimate/boundary candidate, allowed diagnostic use, and what cannot support accepted claims. The current operation inventory does not make that example explicit enough to know exactly which references/statuses AI-08 consumes and whether a member may close.
3. **Mixed-team partial allocations are not specified enough for an executable commercial handoff.** D needs role/period productive-effort allocations, requested billable capacity, residual work and one cost basis; none can be inferred from `100` undifferentiated role-days. The recent pure staff-augmentation correction avoids the 80% error, but does not settle mixed partial allocation.
4. **Known requirement vs late discovery must be differentiated.** F1/F2 show that a third interface already in the identified inventory should affect initial planning; only a genuinely new clarification goes through a later source amendment. An omitted or falsely linked requirement is an intake/planning defect, not ordinary late change.
5. **Facts and proposal boundaries have different authority.** C requires distinguishing client-requested team facts from an assumed calendar and price; J distinguishes a candidate scope cap from client acceptance; L distinguishes existing 4h capability from possibility of a new 2h solution. Correct text requires these distinctions throughout the handoffs, not just in final review.
6. **AI-07's generated-baseline review remains ambiguous.** §6.1 and AI-06 say a human or AI-07 can review a generated baseline, whereas AI-07 says it does not review generated output. All main traces used fictional human context review to avoid resolving this silently.
7. **Source relevance and summary fidelity are not deterministically assured.** M demonstrates that `A-13` can be omitted from all selected context while an independently knowledgeable human finds it. Inventory IDs do not prove source coverage, and annotation equality is not semantic fidelity.
8. **Planning and pricing remain untestable for most short cases without extra inputs.** Many fixtures have no role split, schedule basis, currency, rate type or actual client terms. The correct outcome is conditional/blocked, not an invented number. C's end-to-end arithmetic works only under explicitly added synthetic input; F03's sensitivity is a bounded diagnostic, not exposure proof.
9. **Team continuity is only approximated.** The current scenario tracks role counts by period; identical counts do not guarantee the same people. No named people are required, but the model cannot demonstrate actual continuity from role counts alone.
10. **Architecture is still a hypothesis at the Dagu/runtime boundary.** Typed handoffs, detached approvals, receipt recovery and human identity were represented symbolically. The spec's 14 Phase 0 cases remain unexecuted; this thought simulation cannot decide whether the implementation will work.
11. **Historical tests and current design have different boundaries.** Old F05/F09 global rule promotion and FTS are not current MVP. The historical suite maps 131 old ACs but does not test v0.24 completeness, prompt behavior or real approvals. A green reference case is not offer acceptance.
12. **Diagnostic execution is not fully wired at the member boundary.** A and G require a separately authorised diagnostic unit when an original mandatory question/evidence is missing. The spec permits diagnostic-only work and distinguishes diagnostic purpose, but OP-3.4 lists member modes `initial/revise/review/summary` and the illustrative AI-08 task has `initial/revise`. It does not show the exact unit registration, purpose/binding, readiness and output-scope contract for this branch. `purpose=diagnostic` above is illustrative, not an accepted schema decision. Until resolved, the safe known outcome is `blocked`, not an assumed diagnostic dispatch.

## Coverage and stopping conditions

Main RFP traces A–G cover every entry in the seven-case WP fixture. H–M cover the distinct RFP/source shapes in F01–F03, F05–F08 and F10; F04/F09/F11 and the new inventory, boundary, deadline, team and review cases are addressed as injected controls in N rather than misrepresented as full RFPs. The Meridian long-form v0.5 worked case is mapped event-by-event in section O to current logical operations, with its documented historical outputs kept separate from the current-policy gate audit; the old executable replay covers only its scripted arithmetic/worklist assertions. No runtime, human approval, semantic model quality, client consent, legal effect or token-saving claim follows from this report.

## O. Meridian 31-event case mapped to the current flow

Source: `specifications/RFP-v05-Worked-Case.md` §§1–4 and its event IDs E01–E31. Unlike the short fixtures, it supplies question purposes, source/knowledge identifiers, four WPs, synthetic role effort/rates, event-by-event reviewer decisions and a late clarification. Those are **historical simulated** inputs, not real bid artifacts. The older case did not document every v0.24 dimension/bound, a proposed role-based team, actual rate units, exact task bindings or real gate/receipt. Mapping its decisions to current operations does not establish those missing facts.

Two tracks are kept separate:
- **Documented historical track:** the supplied E01–E31 outcomes and approvals are reproduced as scripted case values, with the old worklist states. AI/model and human actions are fictional.
- **v0.24 gate audit:** where current required inputs or authority are not evidenced, the row identifies the missing material; later historical rows are a conditional what-if continuation, not proof the current workflow could progress or approve the offer. Where a user explicitly permits internal diagnostic work, drafting can continue without claiming offer readiness.

`B,A,I,D,S` refer to the case's business, architecture, integration, delivery and summary scopes. `CM-n`, `ANS-*`, `SOL-*`, `WP-*`, `AP-*` and `CHG-*` are the original case's symbolic references. `AP-*` are scripted review decisions. The original source includes no runnable current prompt/configuration, digests or real approval actors.

| Event | Dagu-dispatched current operation(s): inputs → outcome, handoff and current audit |
|---|---|
| E01 | `OP-1.1→1.2/AI-01→1.3→1.4/AI-02→1.5/AI-03→1.6`: input `SRC-RFP,SRC-MAND,SRC-ANN,GUIDE-INTAKE`; identify `REQ-B1..D2`, `PROF-01`, unknown region count → `FB-01/CL-01`. H reviews source/profile. **Audit:** the documented context `CM-01` is historical; current complete requirement inventory must additionally preserve each identified requirement and cross-cutting conditions. Unknown region count and undefined future business design remain explicit. |
| E02 | `OP-2.1/AI-04`: `PROF-01,REQ-*,SRC-MAND` → `SOL-01@1,DEC-01@1,ASM-01@1,DISC-01`. `OP-2.2/AI-05`: complete inventory + solution → `WP-D@1,WP-A@1,WP-I@1,WP-T@1`, provisional requirement/unit/scope links. `OP-2.3/2.4/2.5`: stage, check, historical `AP-01` → active `B(-→1),A(-→1),I(-→1),D(-→1 blocked)`; `S` planned dormant. **Audit:** two-region assumption bounds one dimension, but the case does not prove all current material dimensions (complexity, review cycles, etc.) have linked offer bounds or reviewed role-estimate basis. `AP-01` is a scripted old decision, not evidence that these newer obligations passed. Continue later events as diagnostic/hypothetical where necessary. |
| E03 | `OP-3.1` selects B; `3.2/3.3/AI-06` establish reviewed `CTX-B` under current policy using `REQ-B1,SOL-01@1,DISC-01,WP-D@1,GUIDE-DISC,ASM-01@1`. `3.4/3.5a` prepare `CM-03`, `3.5b` normal baseline reuse, `3.5c/AI-08` → `ANS-B1@1` describing workshops and future-state process deliverable; `3.5d/e/f` structural/review/stage. Draft only; B still open. No routine AI-07 implied. |
| E04 | `OP-3.4/3.5a–f`: `CM-04` uses `REQ-B2,DEC-01@1,DISC-01,ANS-B1@1,GUIDE-DISC`; `ANS-B2@1` proposes client owner approval and provisional RACI. `3.6/3.7/3.8` historical `AP-02` reviews section → B acknowledged g1 **only if** current complete answer components and exact linked bounds are independently dispositioned. Historical trace does not show all v0.24 evidence. |
| E05 | `OP-3.1→3.2→3.3` selects A and prepares reviewed architecture baseline; `3.4/3.5a–f` use `CM-05` (`REQ-A1,SOL-01@1,DEC-01@1,ASM-01@1,WP-A@1,GUIDE-ARCH`) → `ANS-A1@1`, shared orchestration direction explicitly conditional on locality. Draft, not final topology. |
| E06 | `3.4/3.5a–f` uses `CM-06,REQ-A2,SRC-MAND,ANS-A1@1,GUIDE-SEC` → `ANS-A2@1`: local audit, access and aggregate-only reporting; `3.6–3.8` historical `AP-03` section review. No authorisation to move identifiable records. Current contract still requires all applicable human component dispositions. |
| E07 | `OP-3.1` selects I; `3.2/3.3` prepare integration baseline from `REQ-I1,DEC-01@1,SRC-ANN,FACT-API@1,GUIDE-INT,WP-I@1`. `3.4/3.5a–f`: `CM-07→ANS-I1 draft,PROP-01,FB-02` identifies proposed topology incompatible with known local approval/API facts. Material decision blocks commitment, not other ready work. |
| E08 | H's scripted `AP-04` approves exact topology change; `OP-2.1/2.2` re-evolve candidate `DEC-01@2,SOL-01@2,WP-A@2`; `OP-2.3–2.5/OP-X` publish authorised changed refs and propagate `CHG-01` through A/I applicability and B/D dependencies. Historical worklist `I(-→2),D(-→2 blocked),A(1→2),B(1→2)`. The older g1 pass cannot acknowledge g2. |
| E09 | `OP-3.1/3.2/3.3` rebind I to g2 and reviewed current baseline; `3.4/3.5a–f`: `CM-09` includes `REQ-I1,DEC-01@2,FACT-API@1,GUIDE-INT,WP-I@1,FB-02` → `ANS-I1@1` local adapters and only aggregate metrics. Historical context check was simulated; current AI-07 is conditional. No automatic authorisation of pending WP estimate. |
| E10 | `3.4/3.5a–f`: `CM-10` for `REQ-I2,DEC-01@2,WP-I@1,GUIDE-INT` misses authorised `GUIDE-MIG@1`; candidate `ANS-I2` lacks reconciliation and proposes QA 4 days/region. Scripted reviewer `FB-03` rejects it. A validator pass over selected context cannot establish that an unselected guide was irrelevant; ordinary current question has no automatic AI-07. |
| E11 | `OP-L.1/AI-13 or authorised human via L.2`: diagnosis uses `FB-03,CM-10,ANS-I2,GUIDE-MIG,REQ-I2` → scoped bid-local mapping/rule proposal `LP-01`. `OP-L.3` Dagu explicitly replays original failure and unrelated I1 control with candidate rule. Historical outcomes are fixture assertions, not actual model evidence; active selection unchanged. |
| E12 | `OP-L.4`: scripted human `AP-05` reviews exact proposal/evaluation; `OP-L.5/OP-X` activates scoped `CTX-01@1` and `CHG-02`, increments I to g3. Dagu yields I after bounded pass; historical list `D(-→2 blocked),A(1→2),B(1→2),I(-→3)`. This is same-bid mapping, not old cross-bid promotion. |
| E13 | `OP-3.1` selects A; `3.2/3.3/AI-06` consumes `CHG-01,DEC-01@2,ANS-A1/A2,FACT-API,WP-A@2`; `3.4/3.5a–f` revise A1/A2 to local workflow/storage and audit; historical `AP-07`, `3.6–3.8` acknowledge affected members if complete. |
| E14 | `OP-3.1` selects B; `3.2/3.3` reconsider `CHG-01,DEC-01@2,DISC-01,WP-D@1`; `3.4/3.5a–f` retain B1 with no-effect and revise B2 regional accountability; scripted `AP-06`, `3.6–3.8` disposition B. Do not regenerate no-effect B1. |
| E15 | `OP-3.1/3.2/3.3` selects I g3, inputs `CHG-01/02,REQ-I1/I2,DEC-01@2,CTX-01@1,GUIDE-MIG,WP-I@1,FB-03`. `3.4/3.5a–f` retain I1 with no effect and produce `ANS-I2@1` with reconciliation/exception handling; propose `WP-I@2` QA 6 vs 4 days/region. Scripted `AP-08` reviews estimate delta. **Audit:** validate dimension/assumption boundaries and role rationale, not just changed QA number. |
| E16 | `OP-3.5f/OP-X`: publish only authorised `WP-I@2` under actual compatible base (fictional here); `CHG-03` affects I/D, raising I g4 and D g3 while prior I member review was g3. `OP-3.8` must not acknowledge g4 from g3 review. Historical list `D(-→3 blocked),I(-→4)`. |
| E17 | `OP-3.1/3.2/3.3/AI-06` reconsider `CHG-03,WP-I@2,ANS-I1/I2,DEC-01@2` and current manifests; `3.4/3.5` retain narratives only with exact no-effect review, refresh effort projection. Historical `AP-09`, `3.7/3.8` acknowledge I g4 only if every required member and estimate-bound decision genuinely satisfies current policy. |
| E18 | `OP-3.1` selects now-ready D; `3.2/3.3` synthesize baseline from `REQ-D1,DISC-01,MS-D,ASM-01@1,DEC-01@2,WP-D/A/I/T`; `3.4/3.5a–f` → `ANS-D1@1` discovery→conditional parallel delivery→transition, preferred 16 weeks not promised; access pending `CL-01`. |
| E19 | `OP-3.4/3.5a–f` uses `CM-19,REQ-D2,ASM-01@1,DISC-01,WP-*` and pricing policy → `ANS-D2@1`: discovery vs conditional implementation, no duplicate WPs. Historical `AP-10`, `3.6–3.8` produce empty active primary list **in the old trace**; dormant summary/final checks remain. v0.24 still needs complete role/bound approvals and compatible current inputs. |
| E20 | `OP-3.1→4.1/4.3/4.4/4.5`: historical pinned `WP-D@1/A@2/I@2/T@1,ASM-01@1,CAP-01@1,RATE-01,PRICE-01` → old fixture `PLAN-01@1` 12 weeks, `COST-01@1` EUR 180400 (190 role-days, cost EUR 131200; 10% contingency, 20% margin). H's `AP-11` is explicitly conditional, not submission. **Audit:** the case states 4 productive days/FTE/week but does not state whether its role-day rates are paid-day costs or already-loaded costs per productive day; same arithmetic is not automatically a valid current price. It also lacks a reviewed team composition/allocation after initial plan. |
| E21 | `OP-X→OP-1.1–1.5`: historical `SRC-CL-01` is a new source (3 regions, third environment start week 9, preferred 16 weeks, justified alternative allowed). H `AP-12` verifies source and replan; `OP-2.1/2.2/2.3–2.5` candidates `ASM-01@2,SOL-01@3,WP-D@2/A@3/I@3/T@2`; authorised `CHG-04` → A/B/D/I potentially stale. No future process invented. **Audit:** all changed dimension bounds, effort basis and customer treatment need current review, not only new region count. |
| E22 | `OP-3.1→3.2/3.3→3.4/3.5a–f`: A g3, `CM-22` pins source/assumption/WP changes; `ANS-A1@3` proposes three local deployments, `ANS-A2@2` retained after no-effect; `AP-14`, `3.6–3.8` disposition A. |
| E23 | Same scope path for B g3, `CM-23` with `SRC-CL-01,ASM-01@2,DISC-01,WP-D@2`; `ANS-B1@2` three-region workshops and B2 retained where compatible; historical `AP-13`, acknowledge only after complete review. |
| E24 | Same path for I g5, `CM-24` pins `SRC-CL-01,DEC-01@2,WP-I@3,CTX-01@1,GUIDE-MIG,ANS-I1/I2`; candidate three adapters/reconciliation, historical QA six days per region; `AP-15`. No duplicate integration WP. |
| E25 | Same path for D g4, `CM-25` includes current WPs/gates/clarification; `ANS-D1@2,D2@2` update conditions and do not promise 16 weeks. Historical `AP-16` and section closure lead to empty active primary list, not final acceptance. |
| E26 | `OP-3.1→4.1–4.5`: historical revised WPs, `ASM-01@2,CAP-01@1,RATE-01,PRICE-01`, week-9 access → fixture `PLAN-01@2` 17 weeks, `COST-01@2` EUR 260425, dev peak 3.125 > 3 FTE; `FB-05`. Under current spec the rate-basis/team and cap/authority gaps persist; results are historical calculation/diagnostic unless independently resolved. |
| E27 | `OP-4.6/4.7` assess `FB-05,PLAN-01@2,SRC-CL-01` and candidate options; historical simulated H `AP-17` approves availability 4 developer FTE during overlap, `DEC-02@1` conditional 17-week alternative. `OP-X` `CHG-05` reopens D. Additional role capacity is not proof of named team continuity or client acceptance; preference for 16 weeks and allowed alternative remain distinct. |
| E28 | `OP-3.1→3.2/3.3→3.4/3.5a–f` reconsider D g5, `CM-28` pins `PLAN-01@2,DEC-02@1,CAP-01@2,D1/D2,CHG-05`; `ANS-D1@3` says 17-week qualified alternative, D2 retained only with no-effect review. Historical `AP-18`, primary list drains. |
| E29 | `OP-4.4/4.5/4.8`: historical recalculation with changed capacity retains cost EUR 260425 under old rate basis; `PLAN-01@3,COST-01@2`; `OP-5.1` activates planned summary only if its purpose-specific scenario is eligible. `AP-19` historical. **Audit:** if current missing offer-bound/rate/team authority remains, activate at most an explicitly authorised diagnostic summary; do not treat it as eligible offer scenario. |
| E30 | `OP-3.1→3.2/3.3→3.4/3.5a/b/c/AI-12→3.5d/e/f→3.6–3.8`: summary scope consumes exact reviewed B/A/I/D, `SOL-01@3,PLAN-01@3,COST-01@2,DISC-01,DEC-02@1`; candidate `ANS-S1@1` describes conditional implementation, 17-week alternative and scenario source. `AP-20` historical. Do not claim client accepted alternative or any bound. |
| E31 | Historical `OP-5.3→5.4→5.5→5.6` uses all answer/WP/scenario/authority refs and scripted `AP-21`, produces `BASE-01` ready for human submission, not submitted. **v0.24 audit result:** this outcome is not established by the documented v0.5 trace: team formulation, rate basis, all material dimension bounds, exact current review/manifests, contractual terms and actual source/authority must be verified. If any remain material and unresolved, return review/blocked, not an approved baseline. |

**Meridian-specific findings:**

1. The old worklist sequence is a useful stress trace: g3→g4 during I review, same-list re-entry, blocked D, late clarification and no-effect dispositions have explicit logical handoffs. No actual current implementation, Dagu or authorised human gate has been executed by this mapping.
2. A two-region bound is not a complete list of v0.24 WP effort dimensions. The old case may contain implicit assumptions, but the source trace does not demonstrate all dimensions, combined bounds and client-facing scope are reviewed.
3. The old pricing arithmetic applies role-day rates to role-days while separately using 80% for FTE. Without an explicit rate unit—per **productive day** or per **contracted day**—the current pricing contract cannot tell whether the historical figures have already loaded nonproductive time. Preserve old numbers as historical calculations, not proven v0.24 commercial totals.
4. Approval of 4 developer FTE during an overlap is a capacity decision; it is not the newer post-plan team formation, named/role allocation, evidence of role skills or continuity. A human can assess a role-based scenario without a staffing optimizer, but that artifact is absent from the old event trace.
5. The old per-row validator convention does not carry forward: normal questions use a reviewed section baseline; AI-07 is conditional. The original history's model/token counts therefore cannot be treated as current evidence.
6. If all newly required information were supplied and reviewed, the 17-week alternative could be a candidate subject to actual terms and authority. The case says a justified alternative is allowed; it does not say the client has accepted this particular offer.

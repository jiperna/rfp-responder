from pathlib import Path
import re, os
p=Path('RFP-Responder-Specification.md')
s=p.read_text()
def r(a,b):
 global s
 assert a in s,a[:130]
 s=s.replace(a,b,1)
r('0.4 — iterative, uncertainty-aware MVP and task context contracts, proposed for stakeholder sign-off','0.5 — single scope worklist and convergence-based MVP, proposed for stakeholder sign-off')
r('Iterative design, discovery-led engagements and task/feedback contracts incorporated; for stakeholder sign-off','Scope-based convergence and single worklist incorporated; for stakeholder sign-off')
r('Only affected content requires targeted review or regeneration.','One derived list of scopes requiring work drives initial processing and reconsideration alike. Applicable changes conservatively mark the affected scopes potentially stale; explicit dependencies also catch impacts outside them. Only content requiring revision is regenerated; every affected scope receives a recorded disposition.')
r('One application/CLI, one active bid run, sequential dependency-ready execution and a controlled writer are the MVP deployment defaults; future concurrency must not change domain contracts.','One application/CLI, one active bid run, a single derived worklist of scopes requiring work, sequential readiness-filtered FIFO processing and a controlled writer are MVP defaults. No separate initial/revision schedulers, bespoke task prioritizer or second queue. Future finer scopes/concurrency must preserve domain contracts.')
r('v0.4 retains the lean v0.3 architecture','v0.5 replaces task-oriented replanning with the scope convergence contract in §§5.2, 9.4 and 13.1. All unprocessed, incompletely processed and potentially stale scopes enter one derived worklist; changes aggregate by scope, and only reviewed current inputs are acknowledged. Applicability scope and explicit dependency impact are complementary. Blocked work stays visible; convergence and final bid approval are distinct. v0.4 retained the lean v0.3 architecture')
r('**Section:** container for related units that share a context pool and operational state.','**Section:** client/content container for related units that share a context pool and operational state.\n- **Applicability scope:** boundary within which a definition, unknown, assumption, component, decision, guideline, lesson or other record may affect content; independent of physical document structure. MVP selectors cover one RFP or one/list of sections, plus existing authorized domain/global rules resolved to matching sections.\n- **Processing scope:** canonical unit of scope reconsideration and worklist membership; MVP one stable processing scope per section, including consolidated narrative sections where relevant. A selector spanning several sections expands to their processing scope IDs; no duplicate execution from overlapping selectors. Finer sets of questions are a later extension.\n- **Scopes requiring work:** a single derived set/list of active processing scopes with incomplete work or unreviewed applicable changes, including blocked scopes. Work may be initial generation or selective review/revision.')
r('| Section | objectives, member units, output ordering, engagement characteristics, explicit generation prerequisites, pool criteria and section state revision, review/closure status |','| Section | objectives, member units, output ordering, engagement characteristics, explicit generation prerequisites, pool criteria and section state revision, review/closure status, processing scope ID |\n| Processing scope | stable ID, member section(s)/unit resolution, input revision, last reviewed input revision (nullable), pending change references/dispositions, incomplete member statuses, first-needs-work order, blockers, attempt/review reference; derived worklist membership |')
r('- explicit relationships with target IDs and, for actual consumption, target revisions.','- explicit relationships with target IDs and, for actual consumption, target revisions; applicability selector identifying RFP/section IDs (or approved global/domain rule predicate), independent of storage location. Every potentially influential business definition, discovery objective, deferred decision, assumption, architecture component, guideline/lesson and WP has a recorded applicability boundary; use a conservative RFP-wide selector when unknown.')
r('4. **Process ready work:** sequentially choose a ready section/question; select and validate context from current published envelope and section state; generate structured answer, assumptions/WP changes, evidence and design findings; validate and publish permitted draft changes atomically. Review significant findings immediately and batch routine reviews at section boundaries.','4. **Process scopes requiring work:** initially all active processing scopes qualify; derive one worklist from the scope register, select oldest ready scope, and process its incomplete or potentially stale units using initial/resume/reconsider context as applicable. Select and validate context from current published envelope, section state and outstanding changes; publish permitted draft bundles atomically. Review significant findings immediately and batch routine reviews at scope checkpoints. Disposition every affected member before acknowledging the reviewed scope revision.')
r('5. **Evolve design and plan:** material findings may require changes to the envelope, requirements interpretation, scope, section membership, generation priorities, WP register, estimates or decision gates. Stage affected change set; authorized human resolves material changes and decisions. Compute index impact, replan and enqueue affected earlier units as well as future work. Preserve stable IDs (supersede/replace retired units), unaffected accepted content and client-facing ordering. Independent ready work may continue on clearly labeled compatible inputs. Newly affected sections reopen. Continue until ready work is exhausted and unresolved bid-time blockers are resolved or expressly allowed as qualifications.','5. **Evolve design and plan:** material findings may require changes to envelope, interpretation, scope membership, WP register, estimates or decision gates. Stage affected change set; authorized human resolves material changes. On authorized publication, expand applicable selectors and explicit dependency impacts into processing scopes, aggregate change refs, mark them potentially stale and keep/add them on the same worklist (§9.4). Unprocessed scopes naturally use current inputs; previously processed scopes reconsider only affected content. Preserve stable IDs and client output order. Independent ready work may proceed using permitted provisional inputs. No separate revision queue. Continue until the worklist is empty; if it is nonempty but no scope is ready, pause/escalate blockers or prerequisite cycles, never report convergence.')
r('6. **Consolidate and test feasibility:** review cross-section assumptions, WPs, estimate ranges, dependencies, discovery gates, delivery and commercials; if infeasible/unjustified, return to step 5.','6. **Consolidate and test feasibility:** when the worklist drains, review cross-section assumptions, WPs, estimate ranges, dependencies, discovery gates, delivery and commercials; changes invalidate affected scopes and return to the same loop in step 5. An empty list means the current inputs are synchronized, not a feasible or approved bid.')
r('Each stage has named owner, readiness checks, draft/approved status, visible blockers and linked feedback.','Each stage has named owner, readiness checks, draft/approved status, visible blockers and linked feedback. Final closure additionally requires an empty worklist on the current indexed snapshot, reconciled derived outputs, all bid-time blocker dispositions and required human approvals. Authorized discovery/deferred decisions can remain unknown within explicit bounds.')
r('Context layers:','For scope work, prepare context from its current membership, applicable record revisions, latest section state and the unresolved change/disposition set. Initial, resume and reconsideration are modes of the same scope workflow; previously reviewed artifacts and change evidence are mandatory for reconsideration. Context layers:')
r('### 6.4 Governed declarative context selection rules','''**Scope reconsideration contract.** The review recipe receives scope ID/member coverage, current target input revision, last reviewed revision, all outstanding change refs (old/new revisions and reasons), previous section summary/unit outputs and their manifests, explicit dependency paths, affected solution/WP records and blockers. Code enumerates all in-scope member units and out-of-scope explicit dependents through their own processing scope; use compact records and bounded targeted reviews to disposition possible effects. An unchanged answer can be retained with recorded reviewer/evidence or deterministic no-effect justification. Direct changed dependencies require disposition, not automatic rewriting. Never silently treat absence of a reverse edge as proof of no effect. Any substantive revision receives the normal validated question context; no need to re-run the main model for every unaffected answer. Store per-member review/disposition evidence and exact revision considered.

### 6.4 Governed declarative context selection rules''')
r('Section review occurs when all current ready units have outputs or explicit blockers, and whenever a material finding affects the workstream.','Section review occurs at scope checkpoints and whenever a material finding affects the workstream. Readiness is distinct from completion: all members, not merely the currently ready subset, must have a disposition. Member states include unprocessed, draft/pending review, reviewed acceptable, reviewed conditional (authorized qualification), blocked, potentially stale/review required, explicitly excluded (authorized), and retired/superseded. Only reviewed acceptable/authorized conditional, justified no-effect or authorized exclusion/retirement can discharge required member work. Blocked or unresolved members retain worklist membership; a delivery-time unknown accepted as conditional is not automatically a bid blocker.')
r('MVP executes one active bid run with sequential dependency-ready sections/questions and one controlled writer.','MVP executes one active bid run with sequential ready scope processing from the single worklist and one controlled writer. Write member disposition, scope revision/change refs and affected-scope invalidation together with artifact changes in the same validated snapshot; restore the derived index/worklist before subsequent consumption.')
r('Approved learning becomes available to next compatible tasks, invalidates relevant validation results and flags prior potentially affected units.','Approved learning becomes available to next compatible tasks, invalidates relevant validation results and marks all matching previously processed scopes potentially stale; unprocessed scopes already on the list use the latest inputs. Coalesce approved rule/knowledge changes and explicit dependency hits per scope. Rejection or unapproved durable proposals do not change active inputs or trigger a durable-knowledge invalidation (the underlying bid problem can still generate its own feedback/impact).')
r('### 9.3 Change impact rules','''### 9.3 Change impact rules

For every effective material input change resolve the union of (a) applicable scopes, conservatively including all matching members, and (b) processing scopes containing recorded direct or transitive dependent units, including those outside the declared applicability. Separately flag deterministic recalculation dependencies. Scope coverage detects newly introduced knowledge/requirements even if no previous usage edge exists. Reverse lookup remains necessary for explicitly observed dependencies and derived outputs. Do not equate every candidate with a requirement to regenerate. Where scope is uncertain, widen conservatively to the RFP or escalate; do not silently narrow. Scope membership/selector changes affect the union of old and new membership. Global/domain approval affects only authorized matching bids/scopes; a bid-local change cannot leak to unrelated customers.

''')
r('4. Assign a disposition to each impact:','4. Mark affected processing scopes as requiring work and aggregate change references using §9.4; during reconsideration assign a disposition to each member/impact:')
r('5. Route ordered/ready units through the same question workflow using revision recipe (previous approved answer, changed information, feedback, previous estimates, context dependencies).','5. Select the affected scopes from the same worklist; route only member units requiring generation/revision through the same question workflow and appropriate context recipe (previous artifact, changed information, feedback, previous estimates, context dependencies).')
a=s.index('## 10. Estimation and work breakdown')
s=s[:a]+'''### 9.4 Single scope worklist and convergence contract (normative MVP)

**One list: scopes requiring work.** Scope is applicability, not the physical location of an artifact. For MVP, one canonical processing scope per active section; an applicability selector may name one section, several sections, or the whole RFP. Normalize selectors to stable processing-scope IDs. Approved global/domain retrieval rules use authorized applicability matching; future arbitrary question sets/overlapping workstreams can use the same selector/impact contract without duplicate work. Do not build a parallel scheduler or a second queue for stale vs initial work.

The authoritative scope register may be stored in a small YAML register or section metadata; the worklist is a derived view (SQLite or deterministic application code), not a separate source of truth. Example record (illustrative):

```yaml
id: SCOPE-INTEGRATION
rfp_id: RFP-001
section_id: SEC-INTEGRATION
input_revision: 7
last_reviewed_input_revision: 6
first_requires_work_sequence: 18
pending_changes:
  - {change_id: CHG-041, ref: ASM-012, old_revision: 1, new_revision: 2, scope_input_revision: 7}
member_work:
  - {unit: Q-023, status: review_required}
blockers: []
```

Fields and semantics:
- Scope input revision is a local monotonic invalidation generation, not a Git commit number or count of answers. Increment when a new effective material change affects its applicable inputs/member work (including published permitted provisional inputs actually relevant to later work, revoked assumptions, authorized membership changes or learning promotion). Record unique change ID, cause and old/new versions, affected scope selector or dependency path and input generation. Preserve history; deduplicate same effective change per scope, aggregate several changes rather than enqueue duplicates. Do not increment for identical replays, cosmetic/administrative changes with no impact, or a scope's output publication simply because a file changed. If that publication changes applicable input/decision/estimate evidence for itself or other scopes, invalidate the actual affected consumers, including the current scope.
- last_reviewed_input_revision is null for never-reviewed scope, otherwise the exact acknowledged generation with dispositions covering all required members and changes up to it. Scope requires work iff active and (never reviewed OR applicable generation differs from last reviewed OR incomplete/blocked/stale/member review remains). It is one logical row per active scope. The deterministic FIFO selection key is when it first entered the worklist (stable ID tiebreaker); new changes while listed merge reasons and preserve position, and an item that finishes a pass but still needs work rotates to the tail if other ready scopes exist. Do not reorder client document outputs. Blocked scopes retain position and reason but are skipped by the readiness filter.
- A scope can be processed initially, resumed after an interrupted/blocked pass, or reconsidered. Freeze its selected input generation, current member map and input snapshot at pass start. Scope preparation brings outstanding changes and previous artifacts for reconsideration; perform deterministic disposition of direct/no-effect cases, bounded AI/human review of remaining candidates, full response generation only for unanswered or affected members. Record each member's result, evidence and input generation.
- At pass completion, acknowledge only the generation actually reviewed and all member work covered. If an effective change arrives during the pass, either explicitly incorporate and review it with an updated manifest and member dispositions, or leave the later generation pending. Never blindly set last_reviewed equal to current generation or drop newly added change refs. The same row remains/re-enters the worklist; an interrupted run resumes from the last published snapshot, not an in-memory queue.
- Readiness is separate from worklist membership: mandatory generation prerequisites may be earlier scopes/units, or human decisions; distinguish bid-time blocking vs authorized conditional paths and optional learning. Select next ready item, not an optimal task ranking. At planning/replan validate prerequisite references and find cycles; route to human for ordering/conditional design resolution. Delivery dependencies are not generation prerequisites unless explicitly declared. If no ready scopes exist but list is nonempty, show owner, blocker, prerequisite cycle if any and pending decisions; pause/resume on valid new input, or escalate at deadline. Never call this completion.
- Worklist drains only when every required member of every active scope has been reviewed/dispositioned at the applicable generation, or legitimately excluded/retired under policy. An empty list indicates synchronization, not absence of uncertainty or final bid approval. After drainage run consolidation, deterministic feasibility/price recalculation and final narrative/reconciliation. Material changes from these activities invalidate scopes through the same mechanism; return to drain the list again. Final approval/export requires a current index, no outstanding recalculations, empty worklist, resolved/authorized bid-time qualifiers and exact baseline sign-offs.
- Bound convergence with agreed bid deadline, max attempts/replanning passes and feedback on oscillating changes. If a scope repeatedly reopens with incompatible assumptions or duplicated ineffective revisions, stop that cycle and ask its owner; do not force closure or treat unknown delivery definitions as bid blockers merely to end the loop.

Illustrative propagation: Business and Architecture sections have been reviewed; Integration identifies a new country-specific process. Its published authorized assumption applies to Business and Integration, and an explicit dependency links Delivery. Mark those three scopes potentially stale; Architecture is unchanged unless an actual applicable architectural change or dependency is found. If Delivery is already unprocessed, merge the change into its existing row. A subsequent integration finding changes a security component applicable to Architecture: enqueue/reopen Architecture on the same list. Reconsider all affected scope members and retain unaffected outputs with justification. Iterate until synchronized. This scope-level conservative invalidation complements, not replaces, exact dependency indexing.

'''+s[a:]
# replace architecture diagram with scope worklist version
a=s.index('```mermaid\nflowchart TD',s.index('## 3.')); b=s.index('```',a+3)+3
s=s[:a]+'''```mermaid
flowchart TD
    A[Ingest and extract requirements] --> B[Propose initial envelope and scope plan]
    B --> C{Human reviews material direction}
    C -->|Revise| B
    C -->|Approve bounded direction| D[Publish documents and derive single scope worklist]
    D --> E{Worklist empty?}
    E -->|No| F{Ready scope exists?}
    F -->|No| P[Pause for blockers or prerequisite cycle]
    P -->|Authorized change or resumption| D
    F -->|Yes| G[Prepare context for initial or reconsidered scope]
    G --> H[Process member units and review changes]
    H --> I[Publish validated bundle and acknowledge reviewed generation]
    I --> J[Invalidate applicable and explicitly dependent scopes]
    J --> D
    E -->|Yes| K[Consolidate delivery and commercial scenarios]
    K --> L{Material change required?}
    L -->|Yes| M[Review and approve proposed change]
    M --> J
    L -->|No| N[Final narratives and reconciliation]
    N -->|Corrections| M
    N -->|All acceptance conditions satisfied| O[Approve export and human submission]
    H -. feedback .-> Q[Stage learning proposal]
    Q --> R{Human approval}
    R -->|Approved| J
    R -->|Rejected| S[Record disposition]
    T[Client clarification or authorized source change] --> J
```'''+s[b:]
r('| Generate | Ingest and bootstrap → propose/review initial envelope and plan → process ready sections/questions → review findings and replan affected envelope/units/WPs as needed → consolidate scenarios, delivery and price → feasibility review and targeted rework → reconcile and assemble baseline |','| Generate | Ingest/bootstrap → approve initial envelope/scope plan → drain single derived scopes-requiring-work list → consolidate scenarios, delivery and price → any approved changes invalidate scopes on that same list → drain again → reconcile and assemble baseline |')
r('| Revise | Detect document changes → index impact and dispositions → rerun selected question/stage operations → reconcile and obtain affected approvals → publish new baseline |','| Revise | Detect authorized changes → resolve applicability and explicit index impacts → merge into the single scope worklist → invoke the same scope-processing loop and reconsider affected members → reconcile and obtain affected approvals; no separate revision scheduler |')
r('Embedded child workflows preserve the RFP → section → question nested loop and independent retries.','Embedded child workflows preserve the RFP → processing scope (section in MVP) → member question nested loop and independent retries. The outer loop reads the current derived list from the application after each published pass. Never freeze the outer scope list at initial planning; re-read it to allow new/invalidated scopes. FIFO among ready scopes; no work-priority optimizer. Within a scope perform only incomplete/member review work and respect explicit prerequisite checks.')
r('A shared application readiness check selects dependency-ready items; do not rely on a concurrency limit as proof of strict ordering, or on partial-success status as permission to publish.','A shared application readiness check selects the next ready scope from the single list; it may report empty, ready or blocked. Dagu repeats until empty, pauses when blocked with no ready scopes, and re-enters after consolidation or approved changes. No separate list of unprocessed/stale tasks. Do not rely on a concurrency limit as proof of strict ordering, or on partial-success status as permission to publish.')
r('### 13.2 Workflow contract example','''### 13.2 Workflow contract example

Outer orchestration is conceptually:

```text
initialize planned section scopes (or resume published snapshot)
repeat:
    derive single scopes_requiring_work view from current register
    if view is nonempty:
        select oldest ready scope
        if none ready: pause with blockers; resume on authorized change
        process/reconsider scope at selected input generation
        publish atomic artifact + member disposition + invalidation bundle
        verify index and acknowledge only reviewed generation
        continue
    consolidate WPs, schedule, price and final narratives
    apply only authorized material changes and invalidate affected scopes
    if any scopes require work: continue
    verify current calculations, no unaccepted blockers and approvals
    if final acceptance incomplete: request review or pause
    else publish approved baseline and export; exit
```

This is application control-flow pseudocode, not a claim about exact Dagu syntax or support for a given deployed feature. Implement using supported command/child-run/resume mechanisms as verified in Phase 0. Learn and client inputs update the same register through the controlled writer; if blocked during a pass, release execution to other ready scopes and persist the attempt. No additional job broker, mutable secondary queue or separate revision engine is necessary.

''')
r('Publish one snapshot (or pause for review), then update/rebuild index before subsequent consumption.','Publish one snapshot including scope/member progress and effective invalidation references (or pause for review), then update/rebuild index before subsequent consumption.')
r('| AC-61 | Discovery approval gate precedes conditional implementation | Dependencies reflect future decision, not completed business definition; indicative schedule and price visibly conditional |','''| AC-61 | Discovery approval gate precedes conditional implementation | Dependencies reflect future decision, not completed business definition; indicative schedule and price visibly conditional |
| AC-62 | Initialize scopes; change applies to one/list/all sections | One canonical worklist row per required scope; selector expansion marks all affected members for disposition; unprocessed scopes use latest inputs |
| AC-63 | New applicable fact/rule has no prior usage; explicit dependent outside scope | New relevance invalidates full applicable scope; index adds out-of-scope consumer; no unconditional no-effect from missing edge |
| AC-64 | Multiple changes hit already listed scope, including retried event and cosmetic edit | Aggregate unique effective changes, no duplicate worklist entries or invalidation loops; unchanged formatting does not force regeneration |
| AC-65 | Change arrives while scope is being reviewed | Acknowledge only actually reviewed generation; later change remains outstanding; no lost invalidation on resume |
| AC-66 | Scope reconsideration includes unaffected and materially affected questions | All affected members receive documented disposition; only necessary content regenerated; deterministically derived outputs recalculated |
| AC-67 | Blocked scope alongside ready scopes, then all remaining work blocked | FIFO among ready scopes; blocked scope remains listed; pause/report owners or prerequisite cycle rather than falsely converge |
| AC-68 | Worklist drains; feasibility/summary review finds material change | Same worklist reopens affected scopes; final export blocked until synchronized with resolved/authorized blockers and approvals |
| AC-69 | Approved vs rejected lesson/rule and selector narrowed/expanded | Only effective authorized changes invalidate; union of old/new applicability and exact dependency impacts; no cross-client leakage |
| AC-70 | Interrupted run or recurring incompatible changes | Rebuild worklist from published register, no duplicate rows/lost refs; bounded convergence escalates non-stabilizing scopes |''')
r('explicit dependency readiness; publish validated immutable snapshots;','explicit dependency readiness and one derived scopes-requiring-work list; publish validated immutable snapshots;')
r('| Parallel or distributed execution | Explicit generation prerequisites, execution IDs, immutable inputs, controlled writer and base revisions |','| Finer-grained/overlapping question scopes or parallel execution | Stable processing scope identity and applicability selectors, deduplicated impact expansion, local input/reviewed generations, explicit prerequisites, execution IDs and snapshots, controlled writer/base revisions |')
r('The evolving solution envelope anchors every answer at the justified definition maturity.','The single derived list of scopes requiring work is the convergence mechanism for both initial and revised work. Applicable input changes and exact dependency impacts add/retain affected scopes, all affected members are reviewed and only necessary answers regenerated. Final reconciliation may reopen the same list; blocked scopes never disappear merely because no task is ready. The evolving solution envelope anchors every answer at the justified definition maturity.')
p.write_text(s)
assert len(re.findall(r'^## \d+\.',s,re.M))==20
assert re.findall(r'^\| AC-(\d+) \|',s,re.M)==[str(i).zfill(2) for i in range(1,71)]
assert len(re.findall(r'^\x60\x60\x60',s,re.M))%2==0
assert os.getxattr(p,'user.library-file-version')==b'3'
print(p.resolve(), p.stat().st_size, 'validated 20 sections and 70 criteria')

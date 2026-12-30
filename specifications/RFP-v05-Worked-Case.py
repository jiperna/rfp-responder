"""Deterministic fixture replay for RFP specification v0.5.
No model/API/Dagu calls. Human approvals and AI outputs are scripted test inputs.
Run: python RFP-v05-Worked-Case.py > trace.json
"""
from dataclasses import dataclass, field, asdict
from decimal import Decimal as D
import json

@dataclass
class Scope:
    gen:int=1
    reviewed:int=0
    order:int=0
    members:dict=field(default_factory=dict)
    changes:list=field(default_factory=list)
    active:bool=True
    prereq:list=field(default_factory=list)
    def needs(self):
        return self.active and (self.reviewed!=self.gen or any(g!=self.gen for g in self.members.values()))

class Replay:
    def __init__(self):
        self.scopes={}
        self.sequence=0
        self.applied=set()
        self.rows=[]
    def add(self,id,members,prereq=()):
        self.sequence+=1
        self.scopes[id]=Scope(order=self.sequence,members={q:0 for q in members},prereq=list(prereq))
    def pending(self):
        return sorted((k for k,v in self.scopes.items() if v.needs()), key=lambda k:(self.scopes[k].order,k))
    def ready(self,k):
        return all(not self.scopes[x].needs() for x in self.scopes[k].prereq)
    def next(self):
        return next((k for k in self.pending() if self.ready(k)),None)
    def queue(self):
        return [f"{k}({self.scopes[k].reviewed or '-'}→{self.scopes[k].gen}{'; blocked' if not self.ready(k) else ''})" for k in self.pending()]
    def change(self,id,applicable=(),dependents=()):
        if id in self.applied:return
        self.applied.add(id)
        self.sequence+=1
        for k in sorted(set(applicable)|set(dependents)):
            sc=self.scopes[k]
            if not sc.needs():
                sc.order=self.sequence
            sc.gen+=1
            sc.changes.append({'id':id,'gen':sc.gen})
    def review(self,k,q,gen=None):
        sc=self.scopes[k]
        reviewed_gen=sc.gen if gen is None else gen
        assert reviewed_gen<=sc.gen and q in sc.members
        sc.members[q]=reviewed_gen
    def close(self,k,gen=None):
        sc=self.scopes[k]; g=sc.gen if gen is None else gen
        assert all(v>=g for v in sc.members.values()), (k,sc)
        sc.reviewed=g
        sc.changes=[c for c in sc.changes if c['gen']>g]
        if sc.needs():self.yield_scope(k)
    def yield_scope(self,k):
        assert self.scopes[k].needs()
        self.sequence+=1;self.scopes[k].order=self.sequence
    def event(self,id,action,ctx,output,feedback,approval,scope=None,kind='AI',mutate=lambda:None):
        before=self.queue()
        if scope is not None:assert self.next()==scope,(id,self.next(),scope,before)
        mutate()
        self.rows.append(dict(event=id,kind=kind,action=action,context=ctx,output=output,feedback=feedback,approval=approval,before=before,after=self.queue(),next=self.next()))

R=Replay()
def ev(id,act,ctx,out,fb='None',approval='None',scope=None,kind='AI',mutate=lambda:None):
    R.event(id,act,ctx,out,fb,approval,scope,kind,mutate)
def chk(k,q):
    R.review(k,q)
def finish(k,q):
    R.review(k,q);R.close(k)
ev('E01','Extract and profile','CM-01: SRC-RFP §§1–8, SRC-MAND, SRC-ANN; GUIDE-INTAKE','REQ-B1..D2@1, PROF-01@1; future business definitions unknown','FB-01: region count unspecified; clarify','Human verifies extraction and scope tags')
ev('E02','Initial solution and work breakdown','CM-02: PROF-01, REQ-B1..D2, SRC-MAND, GUIDE-DISC, GUIDE-ARCH, GUIDE-EST','SOL-01@1; DEC-01@1 provisional shared orchestration direction; ASM-01@1=2 regions for estimate; DISC-01; WP-D@1, WP-A@1, WP-I@1, WP-T@1','CL-01 region count/access; no business design invented','AP-01 approves bounded direction, plan and provisional estimate; human authorizes client query',
   mutate=lambda:[R.add('B',['B1','B2']),R.add('A',['A1','A2']),R.add('I',['I1','I2']),R.add('D',['D1','D2'],['I'])])
ev('E03','Business section: future-state design','CM-03: REQ-B1, SOL-01@1, DISC-01, WP-D@1, GUIDE-DISC, ASM-01@1','ANS-B1@1 describes workshops and future-state approved process deliverable; WP-D reuse','Unknown target-process definition recorded as delivery objective; not blocker','Draft only; AI semantic check', 'B',mutate=lambda:chk('B','B1'))
ev('E04','Business section: responsibility model','CM-04: REQ-B2, DEC-01@1, DISC-01, ANS-B1@1, GUIDE-DISC','ANS-B2@1 client process owner approves future model; shared-direction RACI provisional','No unsupported commitment','AP-02 section review (bounded scope)','B',mutate=lambda:finish('B','B2'))
ev('E05','Architecture: target pattern','CM-05: REQ-A1, SOL-01@1, DEC-01@1, GUIDE-ARCH, ASM-01@1, WP-A@1','ANS-A1@1 shared orchestration proposal; placement conditional on regional constraints','No final data-location decision','Draft; semantic review','A',mutate=lambda:chk('A','A1'))
ev('E06','Architecture: control objectives','CM-06: REQ-A2, SOL-01@1, SRC-MAND, GUIDE-SEC, ANS-A1@1','ANS-A2@1 least privilege, local audit evidence, aggregate reporting; no cross-region identifiable export','None','AP-03 section review; topology still indicative','A',mutate=lambda:finish('A','A2'))
ev('E07','Integration answer exposes topology change','CM-07: REQ-I1, DEC-01@1, SRC-ANN, FACT-API@1, GUIDE-INT, WP-I@1','ANS-I1 draft; PROP-01 proposes local workflow/adapters, central aggregate metrics only','FB-02: regional approvals/API locality incompatible with central orchestration as proposed','Material design decision awaiting human; draft cannot commit','I')
ev('E08','Approve material solution change','PROP-01, FB-02, REQ-I1, DEC-01@1, ANS-B2@1, ANS-A1@1, related WPs','AP-04; DEC-01@2 and SOL-01@2, WP-A@2; CHG-01 applies A/I; explicit dependent scopes B/D','Update RACI, architecture, integration and delivery; I pass started at gen1','Human bid + architect approves exact change','I','Human',lambda:R.change('CHG-01',['A','I'],['B','D']))
ev('E09','Reprepare integration topology answer','CM-09: REQ-I1, DEC-01@2, FACT-API@1, GUIDE-INT, WP-I@1, FB-02','ANS-I1@1 local adapters and data processing; shared aggregates only','Context revalidated; output review passes','Conditional WP estimate; no binding design detail','I',mutate=lambda:chk('I','I1'))
ev('E10','Historical case transfer answer fails','CM-10: REQ-I2, DEC-01@2, WP-I@1, GUIDE-INT; GUIDE-MIG@1 not selected (tag mismatch)','ANS-I2 draft with transfer/test but no reconciliation; proposed QA 4 days/region','FB-03: lightweight validator missed omitted existing GUIDE-MIG; human reviewer catches absent reconciliation','Reject draft; required member remains unfinished','I')
ev('E11','Diagnose retrieval failure and test proposed rule','CM-11: FB-03, CM-10, ANS-I2 draft, GUIDE-MIG@1, REQ-I2, GUIDE-INT','LP-01 proposes CTX-01@1 matching data-transfer/history in I; fixture candidate replay finds GUIDE-MIG; unrelated I1 not matched','Classified existing knowledge omitted, not new knowledge needed','Proposal only; test-before-activation chosen for case','I')
def promote():
    R.change('CHG-02',['I'])
    R.yield_scope('I')
ev('E12','Approve context selection improvement and yield unfinished scope','LP-01, exact rule diff, replay cases, FB-03','AP-05; CTX-01@1 active, CHG-02 increments I; I1 already reviewed at gen2, I2 unfinished; no gen2 acknowledgement','D blocked pending reviewed integration; other ready scopes proceed','Human curator approves; approved rule only','I','Human',promote)
ev('E13','Reconsider architecture scope','CM-13: CHG-01, DEC-01@2, ANS-A1@1, ANS-A2@1, FACT-API, GUIDE-SEC, WP-A@2','ANS-A1@2 local workflow/storage; ANS-A2@2 explicitly local operational audit, aggregate metrics only','Both materially affected; review confirms no cross-region identifiers','AP-07 architecture review','A',mutate=lambda:(chk('A','A1'),finish('A','A2')))
ev('E14','Reconsider business scope','CM-14: CHG-01, DEC-01@2, ANS-B1@1, ANS-B2@1, GUIDE-DISC, DISC-01, WP-D@1','ANS-B1@1 retained: discovery deliverable unchanged; ANS-B2@2 specifies regional accountability + aggregate governance','Recorded no-effect B1, direct revision B2','AP-06 business owner confirms role split','B',mutate=lambda:(chk('B','B1'),finish('B','B2')))
ev('E15','Reconsider I1 and retry I2','CM-15: CHG-01/02, REQ-I1/I2, DEC-01@2, CTX-01@1, GUIDE-MIG@1 via approved rule, WP-I@1, FB-03','ANS-I1@1 retained (no-effect); ANS-I2@1 reconciliation + exception handling; propose WP-I@2 QA 6 instead of 4 days/region','FB-03 repaired; rule inclusion verified, no new guideline','AP-08 delivery reviewer accepts WP estimate change; answer reviewed against gen3','I',mutate=lambda:(chk('I','I1'),chk('I','I2')))
ev('E16','Publish WP update and acknowledge only reviewed input','AP-08, WP-I@1→2, ANS-I2@1, scope I gen3','CHG-03: material WP change applies I/D; gen4 I and gen3 D; I members were reviewed at gen3','Updated WP is a real input to I projections; must recheck, cannot blindly acknowledge gen4','Approved scoped effort update, not final commercial signoff','I','Code',lambda:R.change('CHG-03',['I'],['D']))
ev('E17','Review I member dispositions against current WP','CM-17: CHG-03, WP-I@2, earlier review manifests, ANS-I1@1/I2@1, DEC-01@2','Both narratives retained; projected WP QA days refreshed; I acknowledges gen4; LP-01 outcome recorded','New and held-out case verified as fixture; real quality benchmark still required','AP-09 scoped human reviewer verifies projections/feedback closure','I',mutate=lambda:(chk('I','I1'),finish('I','I2')))
ev('E18','Delivery and commercial framing','CM-18: REQ-D1, DISC-01, decision gate MS-D, ASM-01@1, DEC-01@2, WP-D@1/A@2/I@2/T@1','ANS-D1@1 discovery → parallel conditional build/integration → transition; preferred 16 weeks not promised','External access pending CL-01; conditional dates','Delivery draft; semantic review','D',mutate=lambda:chk('D','D1'))
ev('E19','Commercial boundaries','CM-19: REQ-D2, ASM-01@1, DISC-01, canonical WPs, GUIDE-EST, pricing policy PRICE-01','ANS-D2@1 discovery price vs conditional implementation; no duplicate WPs or invented future business design','No unconditional total; scope reviewed','AP-10 delivery/commercial framing','D',mutate=lambda:finish('D','D2'))

rates={'BA':650,'PO':750,'ARCH':950,'DEV':700,'QA':500,'DEVOPS':800,'PM':750}
def calc(n,access,dev_capacity):
    wp={'WP-D':{'BA':10*n,'PO':4*n,'ARCH':4*n,'PM':2*n},
        'WP-A':{'DEV':20*n,'QA':8*n,'DEVOPS':5*n,'ARCH':3*n,'BA':4*n},
        'WP-I':{'DEV':10*n,'QA':6*n,'DEVOPS':3*n,'ARCH':2*n,'BA':2*n},
        'WP-T':{'BA':3*n,'QA':4*n,'PO':2*n,'PM':2*n,'DEVOPS':n}}
    # third region discovery uses pooled workshops, not a fully linear model; reviewer-approved basis
    if n==3:wp['WP-D']={'BA':25,'PO':10,'ARCH':10,'PM':5}
    dur={'WP-D':4 if n==2 else 5,'WP-A':6 if n==2 else 8,'WP-I':4 if n==2 else 6,'WP-T':n}
    start={'WP-D':0,'WP-A':dur['WP-D'],'WP-I':max(dur['WP-D'],access)}
    start['WP-T']=max(start['WP-A']+dur['WP-A'],start['WP-I']+dur['WP-I'])
    end={k:start[k]+dur[k] for k in wp}
    cost={k:sum(rates[role]*days for role,days in effort.items()) for k,effort in wp.items()}
    avg={k:{role:str(D(days)/(D(4)*dur[k])) for role,days in effort.items()} for k,effort in wp.items()}
    peak={role:max(sum(D(wp[k].get(role,0))/(4*dur[k]) for k in wp if start[k]<=w<end[k]) for w in range(end['WP-T'])) for role in rates}
    price=lambda x: str(D(x)*D('1.10')/D('0.80'))
    return dict(regions=n,access_elapsed_week=access,wp=wp,duration_weeks=dur,start_elapsed=start,end_elapsed=end,role_average_fte=avg,role_peak_fte={k:str(v) for k,v in peak.items()},dev_capacity=dev_capacity,dev_overload=peak['DEV']>dev_capacity,total_days=sum(sum(v.values()) for v in wp.values()),cost=cost,labour_cost=sum(cost.values()),discovery_price=price(cost['WP-D']),conditional_implementation_price=price(sum(cost.values())-cost['WP-D']),indicative_combined_price=price(sum(cost.values())),duration_total=end['WP-T'])
base=calc(2,0,3)
assert not R.pending() and base['duration_total']==12 and base['labour_cost']==131200 and not base['dev_overload']
ev('E20','First worklist drain: calculate initial scenario','WP-D@1/A@2/I@2/T@1, ASM-01@1, CAP-01@1, RATE-01, PRICE-01, schedule constraints','PLAN-01@1, COST-01@1: 12 weeks; EUR 180400 indicative combined','CL-01 remains pending; authorized conditional planning only','AP-11 delivery/commercial reviewer accepts draft scenario, not submission',kind='Code')
ev('E21','Late client clarification and authorized replan','SRC-CL-01: 3 regions; third integration environment available start week 9; 16 weeks preferred, alternative allowed; CL-01, current envelope and WP drivers','ASM-01@2, SOL-01@3, WP-D@2/A@3/I@3/T@2; CHG-04 all four scopes; CL-01 resolved','FB-04: new volume/access changes previous scope and effort; no future processes asserted','AP-12 validates source authority, quantity change and scaled WP candidates; figures still indicative',kind='Human',mutate=lambda:R.change('CHG-04',['B','A','I','D']))
ev('E22','Revisit architecture for third region','CM-22: SOL-01@3, DEC-01@2, ASM-01@2, WP-A@3, ANS-A1/A2, CHG-04','ANS-A1@3 three local deployments under same envelope; A2@2 retained: controls scope independently applicable','No new material design decision; all members dispositioned','AP-14 architecture review','A',mutate=lambda:(chk('A','A1'),finish('A','A2')))
ev('E23','Revisit business for third region','CM-23: SRC-CL-01, ASM-01@2, CHG-04, DISC-01, WP-D@2, ANS-B1/B2','ANS-B1@2 three-region workshops; B2@2 updated coverage but same accountability pattern','Future-state design remains delivery deliverable','AP-13 scope review','B',mutate=lambda:(chk('B','B1'),finish('B','B2')))
ev('E24','Revisit integration for third region','CM-24: SRC-CL-01, DEC-01@2, WP-I@3, CTX-01@1, GUIDE-MIG, ANS-I1/I2, CHG-04','ANS-I1@2 three adapters with access gate; I2@2 three-region reconciliation; QA six days per region','Verified rule remains applied; no extra duplicate WP','AP-15 integration review','I',mutate=lambda:(chk('I','I1'),finish('I','I2')))
ev('E25','Revisit delivery conditions','CM-25: CHG-04, SRC-CL-01, WP-D@2/A@3/I@3/T@2, DISC-01, prior D answers','ANS-D1@2 updated gates; D2@2 three-region commercial scope; no unconditional 16-week promise','Await calculated feasibility','AP-16 delivery scope review','D',mutate=lambda:(chk('D','D1'),finish('D','D2')))
trial=calc(3,8,3)
assert not R.pending() and trial['duration_total']==17 and trial['dev_overload'] and trial['labour_cost']==189400
ev('E26','Recalculate scenario after clarification','WP-D@2/A@3/I@3/T@2, ASM-01@2, CAP-01@1, RATE-01, PRICE-01, week 9 access','PLAN-01@2, COST-01@2: 17 weeks; EUR 260425 indicative combined; developer peak 3.125 > 3 FTE','FB-05: preferred 16 weeks missed by one, capacity overloaded; unconditional approval blocked','Code flags; AI explains, human must choose',kind='Code')
ev('E27','Authorize qualified alternative and capacity','CM-27: FB-05, PLAN-01@2, COST-01@2, SRC-CL-01 permits alternative, CAP-01@1','CAP-01@2=4 DEV FTE during overlap; DEC-02@1=17-week conditional alternative; CHG-05 D only','No claim of client acceptance; effort and rates unchanged; extra available allocation confirmed by synthetic delivery owner','AP-17 delivery owner + bid owner approve exact qualification and capacity',kind='Human',mutate=lambda:R.change('CHG-05',['D']))
ev('E28','Revisit final delivery wording','CM-28: PLAN-01@2, DEC-02@1, CAP-01@2, D1@2/D2@2, CHG-05','ANS-D1@3 17-week indicative alternative and staffing bound; D2@2 retained (price basis unaffected)','Code recomputation required; no material change elsewhere','AP-18 delivery review','D',mutate=lambda:(chk('D','D1'),finish('D','D2')))
final=calc(3,8,4)
assert not R.pending() and not final['dev_overload'] and final['duration_total']==17 and D(final['indicative_combined_price'])==D(260425)
ev('E29','Reconcile revised scenario, activate final narrative scope','WP-D@2/A@3/I@3/T@2, CAP-01@2, DEC-02@1, PRICE-01/RATE-01','PLAN-01@3, COST-01@2 unchanged price; SUMMARY scope activated on defined scenario after drain (case interpretation)','FB-06: v0.5 must specify deferred activation of scenario-dependent narrative scopes to avoid blocked-list deadlock','AP-19 human reviews 17-week conditional plan and price basis',kind='Code',mutate=lambda:R.add('S',['S1']))
ev('E30','Executive summary and reconciliation','CM-30: reviewed ANS-B1/B2 A1/A2 I1/I2 D1/D2, SOL-01@3, PLAN-01@3, COST-01@2, DISC-01, DEC-02@1','ANS-S1@1; references all selected versions, conditional implementation and alternative delivery; S reviewed','No unsupported fixed implementation or client agreement','AP-20 final narrative review','S',mutate=lambda:finish('S','S1'))
assert not R.pending()
ev('E31','Final sign-off and export','All reviewed scope revisions, SOL-01@3, requirement dispositions, decision gates, PLAN-01@3/COST-01@2, approvals and qualification','BASE-01@1 immutable; synthetic technical, delivery, price and compliance outputs; ready for human submission, not submitted','No bid-time blockers in fixture; discovery decisions remain deferred','AP-21 distinct bid/delivery/commercial approvals simulated',kind='Human')
# Independent checks of event idempotency, interruption, acknowledgement and blocked-cycle pause
probe=Replay(); probe.add('X',['x']);probe.add('Y',['y'],['X'])
probe.review('X','x'); probe.change('C',['X']); probe.change('C',['X'])
assert probe.scopes['X'].gen==2 and probe.pending()==['X','Y'] and not probe.ready('Y')
probe.close('X',1); assert probe.scopes['X'].needs()
probe.review('X','x');probe.close('X');assert probe.next()=='Y'
probe.scopes['Y'].prereq=['Y'];assert probe.next() is None and probe.pending()==['Y'] # Pause, not convergence
print(json.dumps(dict(trace=R.rows,scope_final={k:asdict(v) for k,v in R.scopes.items()},scenarios={'initial':base,'after_clarification':trial,'final':final},checks=['FIFO among ready scopes','generation acknowledgements','dedupe event','blocked list is not completion','worklist drains','pricing and scheduling arithmetic'],rates=rates),indent=2))

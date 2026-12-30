"""Contract-level replay, NOT Dagu/Claude integration. DaguDriver is a sequential
test stand-in; all model outputs, reviewer outcomes, source/authority decisions
and human approvals are scripted. This fixture asserts routing and handoff
invariants, not full production schemas, persistence or real concurrency.
Run: python RFP-v09-Execution-Boundary-Replay.py
"""
from dataclasses import dataclass, field
from decimal import Decimal as D
import json
from copy import deepcopy

@dataclass
class Scope:
    gen:int=1
    reviewed:int=0
    order:int=0
    active:bool=True
    members:dict=field(default_factory=dict)
    waits:dict=field(default_factory=dict) # member -> prerequisite scope or scenario key
    def needs(self):
        return self.active and (self.reviewed!=self.gen or any(g!=self.gen for g in self.members.values()))

class Conflict(Exception): pass

class Application:
    """Bounded domain commands only: no Dagu client, model calls, waits or loops
    to launch other operations. Selection method is read-only business readiness.
    """
    def __init__(self):
        self.scopes={}; self.seq=0; self.snapshot=0; self.epoch=1
        self.disposition='continue'; self.scenario=None; self.applied=set()
        self.pending={}; self.commits={}; self.candidates={}; self.approvals={}
    def change_snapshot(self): self.snapshot+=1
    def add(self,k,members,waits=None,active=True):
        self.seq+=1
        self.scopes[k]=Scope(order=self.seq,active=active,members={m:0 for m in members},waits=waits or {})
        self.change_snapshot()
    def queue(self):
        return sorted([k for k,s in self.scopes.items() if s.needs()],key=lambda k:(self.scopes[k].order,k))
    def ready_member(self,k):
        s=self.scopes[k]
        for m,g in s.members.items():
            if g==s.gen: continue
            if (k,m) in self.pending: continue
            wait=s.waits.get(m)
            if wait=='scenario' and not self.scenario: continue
            if wait=='offer' and (not self.scenario or not self.scenario['eligible']): continue
            if wait in self.scopes and self.scopes[wait].needs(): continue
            return m
        return None
    def next(self,upstream):
        if self.disposition in ('no_bid','approved_offer'): return {'action':'terminal','epoch':self.epoch}
        if self.disposition=='paused': return {'action':'blocked','epoch':self.epoch}
        # In the fixture only relevant upstream scopes make scenario inputs ready.
        if upstream and all(not self.scopes[k].needs() for k in upstream) and self.scenario is None:
            return {'action':'calculate_scenario','base':self.snapshot,'epoch':self.epoch}
        for k in self.queue():
            m=self.ready_member(k)
            if m: return {'action':'process_scope','scope':k,'member':m,'gen':self.scopes[k].gen,'base':self.snapshot,'epoch':self.epoch}
        return {'action':'blocked' if self.queue() else 'empty','epoch':self.epoch}
    def select_member(self,k):
        if self.disposition!='continue': raise Conflict('opportunity not executable')
        m=self.ready_member(k)
        return {'scope':k,'member':m,'gen':self.scopes[k].gen,'base':self.snapshot,'epoch':self.epoch} if m else None
    def stage(self,ticket,candidate):
        self.check(ticket)
        self.candidates[candidate]=dict(ticket) # candidate only
    def check(self,ticket):
        if self.disposition!='continue' or ticket['epoch']!=self.epoch: raise Conflict('disposition/controller epoch changed')
        if self.scopes[ticket['scope']].gen!=ticket['gen']: raise Conflict('stale applicable generation')
    def request(self,k,m,request):
        self.pending[k,m]=request
        self.approvals[request]={'scope':k,'member':m,'gen':self.scopes[k].gen,'status':'pending'}
        self.change_snapshot()
    def approve(self,request):
        a=self.approvals[request]
        if a['status']!='pending' or a['gen']!=self.scopes[a['scope']].gen or self.disposition!='continue':
            raise Conflict('approval stale or closed')
        a['status']='approved'
        del self.pending[a['scope'],a['member']]
        self.change_snapshot()
    def invalidate(self,change,keys,scenario_stale=True):
        if change in self.applied: return
        self.applied.add(change); self.seq+=1
        for k in sorted(set(keys)):
            s=self.scopes[k]
            if not s.needs(): s.order=self.seq
            s.gen+=1
        if scenario_stale: self.scenario=None
        self.change_snapshot()
    def publish(self,ticket,candidate,key,disposition='reviewed'):
        # Exact retry retrieves same historical receipt; never repeats side effects.
        if key in self.commits:
            receipt=self.commits[key]
            if receipt['candidate']!=candidate or receipt['ticket']!=ticket: raise Conflict('idempotency key collision')
            return receipt
        self.check(ticket)
        if ticket['base']!=self.snapshot: raise Conflict('stale publication base: re-read/re-stage')
        if candidate not in self.candidates or self.candidates[candidate]!=ticket: raise Conflict('candidate binding mismatch')
        k,m=ticket['scope'],ticket['member']
        if (k,m) in self.pending: raise Conflict('approval pending')
        if disposition=='reviewed': self.scopes[k].members[m]=ticket['gen']
        self.change_snapshot()
        receipt={'candidate':candidate,'ticket':dict(ticket),'committed_snapshot':self.snapshot}
        self.commits[key]=receipt; return receipt
    def close(self,k,gen):
        if self.disposition!='continue': raise Conflict('opportunity not executable')
        s=self.scopes[k]
        if not all(g>=gen for g in s.members.values()): raise Conflict('incomplete generation')
        if gen>s.gen: raise Conflict('future generation')
        s.reviewed=gen
        self.change_snapshot()
    def yield_scope(self,k):
        self.seq+=1;self.scopes[k].order=self.seq;self.change_snapshot()
    def activate(self,k):
        self.scopes[k].active=True;self.seq+=1;self.scopes[k].order=self.seq;self.change_snapshot()
    def calculate(self,base,epoch,upstream,effort,weeks,cost,eligible):
        if self.disposition!='continue' or epoch!=self.epoch or base!=self.snapshot or any(self.scopes[k].needs() for k in upstream):
            raise Conflict('stale/ineligible scenario inputs')
        price=D(cost)*D('1.1')/D('.8')
        self.scenario={'effort':effort,'weeks':weeks,'cost':cost,'price':str(price.quantize(D('1'))),'eligible':eligible}
        self.change_snapshot()
    def resume_controller(self):
        self.epoch+=1;self.change_snapshot()
    def terminate(self):
        self.disposition='no_bid';self.epoch+=1;self.change_snapshot()
    def approve_offer(self):
        if self.disposition!='continue' or self.queue() or not all(s.active for s in self.scopes.values()) or not self.scenario or not self.scenario['eligible']:
            raise Conflict('no eligible complete offer')
        self.disposition='approved_offer';self.epoch+=1;self.change_snapshot()

class DaguDriver:
    """Test stand-in owns ALL invocation order. No real Dagu process."""
    def __init__(self,name):
        self.app=Application();self.name=name;self.trace=[];self.n=0;self.denials=[]
    def record(self,actor,op,result=None):
        self.trace.append({'actor':actor,'operation':op,'result':result,'queue':self.app.queue(),'snapshot':self.app.snapshot})
    def command(self,op,fn,*args,**kwargs):
        # Driver dispatches exactly one bounded command; application returns.
        self.record('Dagu-driver','dispatch '+op)
        r=fn(*args,**kwargs);self.record('Application',op,r);return r
    def model(self,op,task,output):
        self.record('Dagu-driver','invoke '+op,task)
        self.record('Scripted AI',task,output)
        return output
    def human(self,ref,decision):
        self.record('Dagu-driver','request decision',ref);self.record('Scripted human',ref,decision)
    def next(self,expected,upstream=()):
        r=self.command('OP-3.1',self.app.next,upstream)
        assert r['action']==expected or r.get('scope')==expected,(expected,r)
        return r
    def ticket(self,k,m):
        t=self.command('OP-3.4',self.app.select_member,k)
        assert t and t['member']==m,(k,m,t)
        return t
    def reviewed(self,k,m,task='AI-08',ticket=None,duplicate=False):
        t=ticket or self.ticket(k,m);self.n+=1; c=f'{k}-{m}-candidate-{self.n}'
        self.record('Dagu-driver','OP-3.5a prepare',t)
        self.model('OP-3.5b','AI-07','valid (scripted)')
        self.model('OP-3.5c',task,c)
        self.record('Dagu-driver','OP-3.5d structural check','pass (scripted)')
        self.model('OP-3.5e','AI-09','pass (scripted)')
        self.command('stage',self.app.stage,t,c)
        r=self.command('OP-3.5f publish',self.app.publish,t,c,c)
        if duplicate:
            before=self.app.snapshot
            assert self.command('OP-3.5f retry same idempotency key',self.app.publish,t,c,c)==r
            assert before==self.app.snapshot
        return t,c
    def close(self,k,gen=None):
        self.command('OP-3.8 acknowledge',self.app.close,k,gen if gen is not None else self.app.scopes[k].gen)
    def complete(self,k):
        while True:
            t=self.command("OP-3.4",self.app.select_member,k)
            if t is None: break
            self.reviewed(k,t["member"],ticket=t)
        self.close(k)
    def deny(self,label,fn,*args):
        try:fn(*args)
        except Conflict as e:
            self.denials.append(label)
            self.record('Application','reject '+label,str(e))
        else: raise AssertionError('expected rejection: '+label)
    def calc(self,upstream,effort,weeks,cost,eligible):
        t=self.next('calculate_scenario',upstream)
        self.command('OP-4.4/4.5 staged calculation + publish',self.app.calculate,t['base'],t['epoch'],upstream,effort,weeks,cost,eligible)
        return dict(self.app.scenario)
    def result(self,scenarios):
        return {'case':self.name,'scenarios':scenarios,'rejected_attempts':self.denials,
                'trace':self.trace,'remaining':self.app.queue(),'disposition':self.app.disposition}

def meridian():
    d=DaguDriver('Meridian regional transformation');a=d.app
    for k,ms,w,active in [('B',['B1','B2'],{},True),('A',['A1','A2'],{},True),('I',['I1','I2'],{},True),('D',['D1','D2'],{'D1':'I','D2':'I'},True),('S',['S1'],{'S1':'offer'},False)]:
        d.command('OP-2.5 register',a.add,k,ms,w,active)
    for k in ['B','A']:
        d.next(k);d.complete(k)
    d.next('I'); old=d.ticket('I','I1')
    # Simulate controller replacement; old tickets cannot write under new epoch.
    d.command('resume controller with new epoch',a.resume_controller)
    d.deny('stale controller epoch',a.stage,old,'obsolete-controller')
    d.next('I'); old=d.ticket('I','I1')
    d.model('OP-3.5c','AI-08','FB-02 topology incompatible')
    d.human('AP-04','approve design change')
    d.command('OP-X CHG-01',a.invalidate,'CHG-01',['A','B','I','D'])
    d.deny('stale pre-change candidate',a.stage,old,'obsolete')
    # Explicit pass rebind by driver; I retains FIFO position until it yields.
    d.next('I');d.reviewed('I','I1')
    old2=d.ticket('I','I2')
    d.model('OP-3.5b','AI-07','valid (false negative scripted)')
    d.model('OP-3.5c','AI-08','missing reconciliation')
    d.human('FB-03','reject; existing GUIDE-MIG omitted')
    d.command('persist pending curator gate',a.request,'I','I2','AP-05')
    d.command('OP-3.8 yield',a.yield_scope,'I')
    d.model('OP-L.2','AI-13','candidate retrieval rule CTX-01')
    d.model('OP-L.3 isolated original','AI-08','fixture corrected')
    d.model('OP-L.3 held-out','AI-08','unrelated unchanged')
    d.model('OP-L.3 evaluation','AI-14','candidate comparison')
    # No Dagu blocking approval in the scope parent: A/B may run while AP-05 waits.
    for k in ['A','B']:
        d.next(k);d.complete(k)
    d.next('blocked') # I2 awaiting, D requires I; I1 already reviewed.
    d.human('AP-05','approve exact tested rule')
    d.command('record approval',a.approve,'AP-05')
    d.command('OP-L.5 CHG-02',a.invalidate,'CHG-02',['I'])
    d.deny('old context after rule promotion',a.stage,old2,'obsolete')
    d.next('I');d.reviewed('I','I1',task='AI-06');
    stale=d.ticket('I','I2');d.command('stage before base change',a.stage,stale,'staged-old-base')
    d.command('unrelated reviewed metadata publication',a.change_snapshot)
    d.deny('stale publication base',a.publish,stale,'staged-old-base','stale-base-key')
    d.reviewed('I','I2',duplicate=True)
    oldgen=a.scopes['I'].gen
    d.human('AP-08','approve revised QA effort')
    d.command('OP-X CHG-03',a.invalidate,'CHG-03',['I','D'])
    # Old pass can acknowledge only old generation.
    d.close('I',oldgen);assert a.scopes['I'].needs() and a.scopes['I'].gen==4
    d.next('I');d.reviewed('I','I1',task='AI-06');d.reviewed('I','I2',task='AI-06');d.close('I')
    d.next('D');d.complete('D')
    s1=d.calc(['A','B','I','D'],190,12,131200,True);assert s1['price']=='180400'
    # Activate S early to exercise v0.6 downstream-blocked recalculation edge.
    d.command('OP-5.1 activate',a.activate,'S')
    stale_s=d.ticket('S','S1')
    d.human('AP-12','three regions, later access')
    d.command('OP-X CHG-04',a.invalidate,'CHG-04',['A','B','I','D','S'])
    d.deny('old narrative after clarification',a.stage,stale_s,'obsolete')
    for k in ['A','B','I','D']:
        d.next(k);d.complete(k)
    assert a.queue()==['S'] and a.ready_member('S') is None
    s2=d.calc(['A','B','I','D'],275,17,189400,False);assert s2['price']=='260425'
    d.model('OP-4.6','AI-03','3.125 developer FTE > 3; 17 weeks vs preferred 16')
    d.human('AP-17','4 developers, qualified 17-week alternative')
    d.command('OP-X CHG-05',a.invalidate,'CHG-05',['D','S'])
    d.next('D');d.complete('D')
    s3=d.calc(['A','B','I','D'],275,17,189400,True)
    d.next('S');d.reviewed('S','S1','AI-12');d.close('S')
    d.next('empty');d.human('AP-21','approve eligible qualified proposal')
    assert not a.queue() and a.scenario['eligible']
    d.command('OP-5.5/5.6 authorised eligible offer',a.approve_offer);d.next('terminal')
    return d.result([s1,s2,s3])

def fixed():
    d=DaguDriver('Fixed-price operating-model transformation');a=d.app
    for k,ms,w,active in [('B',['B1','B2'],{},True),('A',['A1','A2'],{},True),('D',['D1','D2'],{},True),('C',['C1','C2'],{'C2':'scenario'},True),('S',['S1'],{'S1':'scenario'},False)]:
        d.command('OP-2.5 register',a.add,k,ms,w,active)
    d.next('B');d.complete('B');d.next('A');d.complete('A')
    d.human('AP-03','approve conditional bounds only')
    d.command('OP-X CHG-01',a.invalidate,'CHG-01',['A','B','C','D'])
    d.next('D');d.complete('D')
    d.next('C');d.reviewed('C','C1')
    assert a.ready_member('C') is None # partial scope. Not close.
    d.deny('premature C closure',a.close,'C',a.scopes['C'].gen)
    for k in ['A','B']:
        d.next(k);d.complete(k)
    s1=d.calc(['A','B','D'],310,18,223000,False);assert s1['price']=='306625'
    d.command('OP-5.1 activate diagnostic summary',a.activate,'S')
    d.next('C');d.reviewed('C','C2');d.close('C')
    d.next('S');d.reviewed('S','S1','AI-12');d.close('S')
    d.next('empty');assert not a.scenario['eligible'] # empty is not eligible offer
    d.deny('empty diagnostic scenario cannot approve offer',a.approve_offer)
    d.model('OP-4.6','AI-03','open-ended exposure; seek clarification')
    d.human('AP-05','client explicitly rejects proposed commercial limits')
    d.command('OP-X CHG-02',a.invalidate,'CHG-02',['A','B','C','D','S'])
    for k in ['A','B']:
        d.next(k);d.complete(k)
    d.next('C');t=d.ticket('C','C1')
    d.model('OP-3.5c','AI-08','wrongly declares compliant under rejected qualifications')
    d.record('Application','OP-3.5d structural check','reject compliance against rejected boundaries')
    d.human('FB-05','confirm issue and correction')
    d.reviewed('C','C1');assert a.ready_member('C') is None
    d.next('D');d.complete('D')
    s2=d.calc(['A','B','D'],310,18,223000,False)
    assert s1==s2 and not a.scenario['eligible']
    # Counterfactual branch: client now accepts effective boundaries.
    pos=deepcopy(d); pos.name='Fixed-price accepted-boundaries positive control'; pa=pos.app
    pos.human('AP-POS','authoritative acceptance of effective bounds; owner authorises revised scenario')
    pos.command('OP-X POS-01',pa.invalidate,'POS-01',['A','B','C','D','S'])
    # C was already pending; keeps its FIFO position after new material input.
    pos.next('C');pos.reviewed('C','C1');assert pa.ready_member('C') is None
    for k in ['A','B']:
        pos.next(k);pos.complete(k)
    pos.next('D');pos.complete('D')
    ps=pos.calc(['A','B','D'],310,18,223000,True);assert ps['price']==s1['price']
    pos.next('C');pos.reviewed('C','C2');pos.close('C')
    pos.next('S');pos.reviewed('S','S1','AI-12');pos.close('S')
    pos.next('empty');pos.human('AP-POS-FINAL','eligible bounded offer approved in fixture');assert pa.scenario['eligible']
    pos.command('OP-5.5/5.6 authorised eligible offer',pa.approve_offer);pos.next('terminal')
    # Unfinished C/S; not force convergence. Stage diagnostic candidate before no-bid.
    d.next('C');t=d.ticket('C','C2');d.command('stage diagnostic candidate',a.stage,t,'late-CP')
    d.model('OP-4.6','AI-03','unsupported unconditional commitment')
    d.human('AP-06','authorise no-bid')
    d.command('OP-X no-bid',a.terminate)
    d.deny('late publication after no-bid',a.publish,t,'late-CP','late-key')
    d.next('terminal');assert 'C' in a.queue() and 'S' in a.queue()
    before=a.snapshot
    d.model('OP-L.2 isolated only','AI-13','propose guidance on qualification authority')
    d.model('OP-L.3 original/held-out replay','AI-14','scripted positive/negative controls')
    d.human('AP-07','approve reusable improvement; no bid reopen')
    assert a.snapshot==before and a.disposition=='no_bid'
    return d.result([s1,s2]),pos.result([s1,s2,ps])

def contract_probes():
    d=DaguDriver('Small contract fault probes');a=d.app
    d.command('register',a.add,'X',['X1'])
    old=d.ticket('X','X1')
    d.command('request approval',a.request,'X','X1','P-OLD')
    d.human('change','material scope change while approval pending')
    d.command('OP-X',a.invalidate,'FX-1',['X'])
    d.deny('stale approval generation',a.approve,'P-OLD')
    d.deny('stale scenario selection base',a.calculate,old['base'],old['epoch'],[],37,4,25550,False)
    # Independent probe for exact same idempotency key with changed payload.
    d2=DaguDriver('Idempotency collision');b=d2.app
    d2.command('register',b.add,'Y',['Y1'])
    t,c=d2.reviewed('Y','Y1',duplicate=True)
    d2.deny('same key changed candidate',b.publish,t,'other-candidate',c)
    # Earlier illustrative arithmetic: 37 days, 80% productive capacity, 15% contingency, 25% margin.
    fte=D(37)/(D(4)*D(5)*D('.8'))
    price=D(25550)*D('1.15')/D('.75')
    assert fte==D('2.3125') and price.quantize(D('.01'))==D('39176.67')
    return {'rejections':d.denials+d2.denials,'small_estimate':{'fte':str(fte),'price':str(price.quantize(D('.01')))}}

if __name__=='__main__':
    out={'limitations':'Scripted controller and in-memory domain model; not live Dagu, Git, model, approval security or concurrent execution. No measured model costs.',
         'cases':[meridian(),*fixed()],'contract_probes':contract_probes()}
    print(json.dumps(out,indent=2))

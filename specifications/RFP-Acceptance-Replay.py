"""Specification reference probes only; not production code, not actual Dagu/AI.
Reads separately authored fixture inputs and expected values. Prior replay
programs are optional companion dependencies; absence is reported NOT_RUN.
Run: python RFP-Acceptance-Replay.py [path/to/RFP-Acceptance-Fixtures.json]
"""
import json, sys, hashlib, subprocess
from pathlib import Path
from decimal import Decimal as D
from collections import Counter
ROOT=Path(__file__).resolve().parent
fixtures_path=Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'RFP-Acceptance-Fixtures.json'
suite=json.loads(fixtures_path.read_text())
F=suite['fixtures']; tests={t['id']:t for t in suite['tests']}
results=[]
def report(t,actual,expected=None,note=''):
    expected=tests[t]['expected'] if expected is None else expected
    ok=actual==expected
    results.append({'id':t,'result':'PASS_REFERENCE_PROBE' if ok else 'FAIL_REFERENCE_PROBE','actual':actual,'expected':expected,'note':note})
    if not ok: raise AssertionError((t,actual,expected))
def money(n): return str(D(n).quantize(D('.01')))
def fp(value): return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def select(entries,tags,budget,tenant,rules=()):
    # Permission and approval precede candidate collection and mandatory checks.
    allowed=[e for e in entries if e['approved'] and e['visibility'] in ['global',tenant]]
    mandatory=[e for e in allowed if e.get('mandatory')]
    if any(e.get('mandatory') and e not in allowed for e in entries):
        return 'blocked_redacted'
    if sum(e['tokens'] for e in mandatory)>budget: return 'blocked'
    forced={r['include'] for r in rules if r['match'] in tags}
    eligible=[e for e in allowed if e not in mandatory and (set(e['tags'])&set(tags) or e['id'] in forced)]
    chosen=list(mandatory); used=sum(e['tokens'] for e in chosen)
    for e in sorted(eligible,key=lambda v:v['id']):
        if used+e['tokens']<=budget: chosen.append(e);used+=e['tokens']
    return sorted(e['id'] for e in chosen)

# Independent expected values are in JSON; these are tiny behavioral models,
# not the implementation. Semantic claims are not inferred from these probes.
f=F['F01']; entries=f['knowledge']+[{'id':f'NOISE-{i}','tags':['unrelated'],'tokens':100,'approved':True,'visibility':'global','revision':1} for i in range(100)]
normal=select(entries,f['scope_tags'],f['budget'],'F01')
report('AT-02',{'normal':normal,'overflow':select(entries,f['scope_tags'],20,'F01'),'excluded':[e['id'] for e in f['knowledge'] if e['id'] not in normal]},note='Tag/authority/budget probe only; production FTS/ranking and binding not tested.')
# Candidate fingerprint excludes observational/attempt identifiers. A changed
# policy or actual material retrieval must alter the accepted context input.
def validation_fp(package):
    return fp({k:package[k] for k in ('selected','policy','permission','task','purpose','index')})
f=F['F06']; pack={'selected':f['required'],'policy':'v1','permission':'F06','task':'AI-08','purpose':'offer','index':'S1','attempt':'A1'}
retry=dict(pack,attempt='A2'); changed=dict(pack,policy='v2')
late=dict(pack,selected=pack['selected']+['ALT-SLA'])
restricted=dict(f['mandatory_restricted'],mandatory=True,approved=True,tags=['all'],revision=1)
report('AT-03',{'same_fingerprint':validation_fp(pack)==validation_fp(retry),'changed_policy_reuse':validation_fp(pack)==validation_fp(changed),
    'conflict':'blocked' if len(set(f['conflict']))>1 else 'valid','restricted':select([restricted],['all'],100,'F06'),
    'late_material':'revalidate' if validation_fp(late)!=validation_fp(pack) else 'valid'},note='Authority, conflict, and exact input fingerprint logic; actual AI semantic validation not exercised.')
f=F['F04']
def impact(root,graph,membership,scopes):
    visited=set(); pending=[root]
    while pending:
        k=pending.pop()
        if k in visited: continue
        visited.add(k); pending+=graph.get(k,[])
    return sorted(set(scopes)|{membership[k] for k in visited if k in membership})
states={k:dict(v) for k,v in f['initial'].items()}; applied=set()
def change(event):
    targets=impact(event['record'],f['graph'],f['membership'],event['scope'])
    for target in targets:
        key=(event['id'],target)
        if key not in applied and event['from']!=event['to']:
            applied.add(key);states[target]['generation']+=1
    return targets
affected=change(f['changes'][0]);change(f['changes'][0])
duplicate=states['SEC-MIG']['generation']; reviewed=duplicate
change(f['changes'][1])
change({'id':'COSMETIC','record':'A-001','from':8,'to':8,'scope':['SEC-MIG']})
states['SEC-MIG']['reviewed']=reviewed
report('AT-05',{'affected':affected,'unaffected':next(k for k,v in states.items() if v['generation']==1),
    'generation_after_duplicate':duplicate,'final_generation':states['SEC-MIG']['generation'],'reviewed':reviewed,
    'still_pending':states['SEC-MIG']['generation']!=states['SEC-MIG']['reviewed']},note='Dependency closure + unique change and exact generation acknowledgement; not actual database.')
def eligibility(schedule_fp,price_fp,eligible,dormant=False):
    if schedule_fp is None or price_fp is None or schedule_fp!=price_fp:return 'blocked'
    if not eligible:return 'blocked_offer'
    if dormant:return 'blocked_final'
    return 'ready'
scenario=F['F04']['scenario_test']
numeric_same=scenario['old_numeric_fp']==scenario['new_numeric_fp']
new_eligibility=scenario['old_eligibility_fp']!=scenario['new_eligibility_fp']
report('AT-07',{'mixed':eligibility(scenario['schedule_fp'],scenario['price_fp'],scenario['old_eligible']),'same_numeric':'reuse_arithmetic' if numeric_same and new_eligibility else 'recalculate','ineligible':eligibility(scenario['new_numeric_fp'],scenario['new_numeric_fp'],scenario['new_eligible']),'dormant':eligibility(scenario['old_numeric_fp'],scenario['old_numeric_fp'],scenario['old_eligible'],scenario['required_dormant'])},note='Separate numeric identity and offer eligibility; actual scenario publication/activation needs runtime.')
f=F['F01']
# One canonical WP referenced twice; deduplicate by identity, not answer.
refs=['WP-01','WP-01']; canonical={'WP-01':f['effort']}
days=sum(v[0] for k in set(refs) for v in canonical[k].values())
labour=sum(D(v[0])*D(v[1]) for k in set(refs) for v in canonical[k].values())
fte=D(days)/(D(f['weeks'])*5*D(str(f['productive'])))
price=labour*(1+D(str(f['contingency'])))/(1-D(str(f['margin'])))
repriced=labour+D(f['effort']['Developer'][0])*(700-f['effort']['Developer'][1])
r=f['recurring']
report('AT-08',{'days':days,'labour':money(labour),'fte':str(fte),'price':money(price),
    'repriced_labour':money(repriced),'recurring':money(D(str(r['fte']))*r['paid_days']*r['rate']),'nonlabour':money(f['nonlabour'])},note='Decimal calculations, dedup and explicit paid capacity; not estimation quality.')
def schedule(items):
    finish={}; remaining={i['id']:i for i in items}
    while remaining:
        ready=[i for i in remaining.values() if all(p in finish for p in i['depends'])]
        if not ready:return 'blocked'
        for i in ready:
            finish[i['id']]=max([finish[p] for p in i['depends']] or [0])+i['duration'];del remaining[i['id']]
    return max(finish.values())
f=F['F02']; import copy
moved=copy.deepcopy(f['work']);next(i for i in moved if i['id']=='CLIENT-GATE')['duration']=4
cyclic=copy.deepcopy(f['work']);next(i for i in cyclic if i['id']=='DISC')['depends']=['IMP']
report('AT-09',{'end_days':schedule(f['work']),'changed_end_days':schedule(moved),'cycle':schedule(cyclic),'client_gate_cost':sum(i['cost'] or 0 for i in f['work'] if i['id']=='CLIENT-GATE' and i['responsibility']=='responder')},note='Finish-to-start arithmetic only; 2d/4d are hypothetical external gates, not actual client consent.')
f=F['F03']; b=f['internal_model'];delta=f['sensitivity']
def assess(control):return 'eligible_for_review' if all(control.values()) else 'blocked_offer'
unknown=F['F02']['implementation_effort']
report('AT-10',{'unbounded':assess(dict(f['control'],client_authority=False)),
    'sensitivity_cost':money(b['cost']+delta['extra_effort_cost']),'sensitivity_price':money(b['selling_price']),
    'sensitivity_weeks':b['duration']+delta['extra_weeks'],'accepted_control':assess(f['control']),
    'unknown_effort':'unpriced' if unknown is None else 'priced'},note='Control facts are supplied, not inferred from clauses by a real LLM or legal expert; arithmetic conditional only.')
ap=F['F04']['approval']
def gate(generation,relevant_digest,actor,snapshot,decision='approve'):
    if actor!=ap['actor']: return 'denied'
    if decision=='reject':return 'inactive'
    if generation!=ap['generation'] or relevant_digest!=ap['relevant_digest']:return 'obsolete'
    if snapshot!=ap['snapshot']:return 'compatible_rebase'
    return 'approved'
obs=gate(2,'base-B','human_owner',2)
# Stale pending gate is distinct from a decision on its replacement.
pending={ap['id']:ap['candidate']}
if obs=='obsolete':pending.pop(ap['id'])
report('AT-11',{'relevant_change':obs,'unrelated_change':gate(1,'base-A','human_owner',2),
    'agent':gate(1,'base-A','agent',1),'rejected':gate(1,'base-A','human_owner',1,'reject'),
    'obsolete_blocker':'removed_from_current_candidate' if ap['id'] not in pending else 'pending'},note='Simulated guard; no actual gate API or access enforcement.')
f=F['F05']; before=select(f['knowledge'],f['tags'],100,'F05'); rule=f['rule']
def effective_rules(approved):return [rule] if approved else []
portable=not any(s.startswith(('RFP','OP-','DAGU')) for s in f['portable_skill']['depends_on'])
report('AT-14',{'before':before,'matching_after':select(f['knowledge'],f['tags'],100,'F05',effective_rules(True)),
    'unrelated_after':select(f['knowledge'],['authentication'],100,'F05',effective_rules(True)),
    'rejected':select(f['knowledge'],f['tags'],100,'F05',effective_rules(False)),
    'external_unapproved':('active' if f['external_revision']['approved'] else 'staged') if f['external_revision']['base']==f['portable_skill']['revision'] else 'conflict',
    'portable':'no_rfp_dependency' if portable else 'coupled'},note='Selection and structural portability only; real execution/evaluation of external skill NOT performed.')
# v0.14 context contract probes. Classification outputs, materiality, authority
# and semantic review judgments are GIVEN by independent fixtures. The model
# checks deterministic consequences only; it is not an ingestion/agent runtime.
import sqlite3

class FragmentIndex:
    def __init__(self, fragments, actor, regions):
        self.db=sqlite3.connect(':memory:')
        self.db.executescript("""
          CREATE TABLE fragment(id TEXT, rev INT, doc TEXT, anchor TEXT, body TEXT,
             state TEXT, tokens INT, seq INT, PRIMARY KEY(id,rev));
          CREATE TABLE tag(id TEXT, rev INT, label TEXT, PRIMARY KEY(id,rev,label));
          CREATE TABLE section(id TEXT, rev INT, label TEXT, PRIMARY KEY(id,rev,label));
          CREATE VIRTUAL TABLE body_fts USING fts5(id UNINDEXED, rev UNINDEXED, body);
        """)
        self.regions=regions; self.actor=actor; self.source_history={}
        for frag in fragments:self.add(frag)
    def add(self,f):
        if f['doc'] in self.regions and f['anchor'] not in self.regions[f['doc']]:
            return 'rejected'
        if f['visibility'] not in ('global',self.actor):return 'not_visible'
        key=(f['id'],f['rev'])
        if key in self.source_history:
            return 'no_effect' if self.source_history[key]==f else 'conflict'
        self.source_history[key]=copy.deepcopy(f)
        self.db.execute('INSERT INTO fragment VALUES(?,?,?,?,?,?,?,?)',
            (f['id'], f['rev'], f['doc'], f['anchor'], f['text'], f['status'],f['tokens'],len(self.source_history)))
        if f['status']=='active':
            self.db.execute('INSERT INTO body_fts VALUES(?,?,?)',(f['id'],f['rev'],f['text']))
        for label in sorted(set(f['tags'])):
            self.db.execute('INSERT INTO tag VALUES(?,?,?)',(*key,label))
        for label in sorted(set(f['sections'])):
            self.db.execute('INSERT INTO section VALUES(?,?,?)',(*key,label))
        return 'added'
    def mapping(self,label):
        return sorted(f'{doc}@{rev}:{anchor}:{id}' for id,rev,doc,anchor in self.db.execute(
            "SELECT f.id,f.rev,f.doc,f.anchor FROM fragment f JOIN tag t USING(id,rev) WHERE f.state='active' AND t.label=?",(label,)))
    def unknown(self):
        return sorted(id for (id,) in self.db.execute("SELECT id FROM fragment f WHERE state='active' AND NOT EXISTS(SELECT 1 FROM tag t WHERE t.id=f.id AND t.rev=f.rev)"))
    def active_ids(self):
        return {id for (id,) in self.db.execute("SELECT id FROM fragment WHERE state='active'")}
    def search(self,term):
        if not term:return []
        # Search only this actor's authorised active corpus; no inaccessible
        # snippets/existence/ranking emitted. FTS behavior here is actual SQLite.
        return sorted(id for (id,) in self.db.execute('SELECT DISTINCT id FROM body_fts WHERE body_fts MATCH ?', (term,)))
    def candidates(self,tags,section):
        allids=set()
        for label in tags:
            allids.update(id for (id,) in self.db.execute("SELECT f.id FROM fragment f JOIN tag t USING(id,rev) WHERE f.state='active' AND t.label=?",(label,)))
        allids.update(id for (id,) in self.db.execute("SELECT f.id FROM fragment f JOIN section s USING(id,rev) WHERE f.state='active' AND s.label=?",(section,)))
        return [id for (id,) in self.db.execute("SELECT id FROM fragment WHERE state='active' ORDER BY seq") if id in allids]
    def prepare(self,tags,section,term,required,budget):
        active=self.active_ids()
        if not set(required)<=active:return 'blocked_redacted'
        costs=dict(self.db.execute("SELECT id,tokens FROM fragment WHERE state='active'"))
        if sum(costs[i] for i in set(required))>budget:return 'blocked'
        # Exact requirements, bounded FTS fallback, then a simple tagged pool.
        # Order is an illustrative deterministic strategy, not a normative ranker.
        chosen=list(dict.fromkeys(required)); used=sum(costs[i] for i in chosen)
        for id in self.search(term)+self.candidates(tags,section):
            if id not in chosen and used+costs[id]<=budget:
                chosen.append(id);used+=costs[id]
        return sorted(chosen)
    def supersede(self,new):
        old=[f for f in self.source_history.values() if f['id']==new['id'] and f['status']=='active']
        scopes=set(new['sections'])
        for f in old:
            scopes.update(f['sections']); self.db.execute("UPDATE fragment SET state='superseded' WHERE id=? AND rev=?",(f['id'],f['rev']))
            self.db.execute('DELETE FROM body_fts WHERE id=? AND rev=?',(f['id'],f['rev']))
        self.add(new)
        return sorted(scopes)
    def count_id(self,id):
        return self.db.execute('SELECT count(*) FROM fragment WHERE id=?',(id,)).fetchone()[0]

g=F['F07']; idx=FragmentIndex(g['fragments'],g['bid'],g['source_regions'])
# Primary bootstrap before any supporting interpretation, typed source/batch
# identities only; a duplicate result cannot multiply records.
done=[]; seeds=set(); tagseeds=set()
def ingest(batch):
    key=f"{batch['doc']}:{batch['batch']}"
    if key in done:return 'no_effect'
    primary_keys={f"{b['doc']}:{b['batch']}" for b in g['batches'] if b['doc']==g['primary']}
    if batch['doc']!=g['primary'] and not primary_keys<=set(done):return 'blocked'
    done.append(key); seeds.update(batch['proposed_sections']);tagseeds.update(batch['tags']);return 'indexed'
annex=next(b for b in g['batches'] if b['doc']=='ANN')
early=ingest(annex);ingest(g['batches'][0]);partial=ingest(annex)
for b in g['batches'][1:]:ingest(b)
duplicate=ingest(annex)
report('CT-01',{'early':early,'after_partial_primary':partial,'order':done,'duplicate':duplicate,'sections':sorted(seeds),'tags':sorted(tagseeds)},note='Mock reviewed bootstrap labels/typed batch receipts; no actual converter or Dagu.')
a12=next(f for f in g['fragments'] if f['id']==g['duplicate'])
idx.add(a12)
conflicting=idx.add(dict(a12,tags=['other']))
section_map={label:sorted(id for (id,) in idx.db.execute("SELECT f.id FROM fragment f JOIN section s USING(id,rev) WHERE f.state='active' AND s.label=?",(label,))) for label in ('MIG','REP')}
bad=idx.add(dict(a12,id='BAD',anchor=g['bad_anchor']))
report('CT-02',{'migration':idx.mapping('migration'),'reporting':idx.mapping('reporting'),'unknown':idx.unknown(),
  'unreadable':[f['id'] for f in g['fragments'] if f['status']=='unreadable'],
  'duplicate_rows':idx.count_id(g['duplicate']),'bad_anchor':bad,'section_map':section_map,'same_revision_conflict':conflicting},note='Real in-memory relational index + FTS, supplied tags/anchors, not semantic extraction.')
q=g['queries'][0]
def pick(required,budget):return idx.prepare(q['tags'],q['section'],q['query'],required,budget)
report('CT-03',{'selected':pick(q['required'],g['budget']),'fts':idx.search(q['query']),
  'missing_required':pick(['PRIVATE'],g['budget']),'budget_overflow':pick(q['required'],1),
  'private_metadata':'PRIVATE' in idx.active_ids() or 'PRIVATE' in idx.search('checksum')},note='Actual SQLite FTS fallback on authorised active corpus, explicit ID and budget checks; no general retrieval quality claim.')
affected=idx.supersede(g['late_revision'])
old=idx.source_history[(a12['id'],a12['rev'])]
historical=f"{old['doc']}@{old['rev']}:{old['anchor']}:{old['id']}"
section_names={id:id for id in seeds}; section_names[g['section_rename']['from']]=g['section_rename']['to_label']
report('CT-04',{'active':idx.mapping('reporting'),'historical':historical,'affected':affected,
  'rename_same_id':set(section_names)==seeds},note='Old/new tag and scope union, historic source anchor retained in source_history; actual authority decisions not evaluated.')

h=F['F08']
# Small state representation; no workflow scheduling or real model dispatch.
def check_route(case):
    if case.get('blocker'):return 'blocked'
    if case['baseline']=='missing':return 'baseline_required'
    if case['baseline']=='candidate':
        return 'exact_verdict_reuse' if case.get('exact_verdict') else 'check_required'
    if case.get('trigger'):
        return 'exact_verdict_reuse' if case.get('exact_verdict') else 'check_required'
    return 'baseline_reuse' if case['baseline']=='reviewed' else 'check_not_required'
manifests=[]
for i,q in enumerate(h['questions'],1):
    b=h['baseline'][q['scope']]
    manifests.append({'unit':q['id'],'baseline':f"{q['scope']}@{b['rev']}",'refs':q['refs'],'state':q['state'],
        'session':f'SESSION-{i}','check':check_route({'baseline':'reviewed','trigger':False})})
report('CT-05',{'baselines':[m['baseline'] for m in manifests],'states':[m['state'] for m in manifests],
  'fresh_sessions':len({m['session'] for m in manifests}),'distinct_manifests':len({fp(m) for m in manifests}),
  'routine_checks':sum(m['check']=='check_required' for m in manifests),'syntheses_after_initial':len({m['baseline'] for m in manifests}-{f"{k}@{v['rev']}" for k,v in h['baseline'].items()})},note='Synthetic session/manifest records test routing and state overlay only; actual fresh session and call counts not observed.')
report('CT-06',{c['id']:check_route(c) for c in h['check_cases']},note='Deterministic routing from explicit flags, not inferred semantic contradiction or truth.')
state=copy.deepcopy(h['baseline']); member_scope={q:s for s,ms in h['scopes'].items() for q in ms}
seen=set(); repairs=[]; shared=[]
def finding(f):
    if f['id'] in seen:return 'duplicate'
    seen.add(f['id']);scope=member_scope[f['target']]
    if f['impact']=='question' and f['material']:repairs.append(f['target'])
    elif f['impact']=='section' and f['material']:
        # after stipulated reviewed effective baseline change, not on raw finding
        shared.extend(h['scopes'][scope]);state[scope]['rev']+=1
        state[scope]['generation']+=1
    return 'recorded'
finding(h['feedback'][0]);local_rev=state['MIG']['rev']
state_before_none=state['MIG']['generation']; finding(h['feedback'][2]);no_gen=state['MIG']['generation']
finding(h['feedback'][1]); before=copy.deepcopy(state); finding(h['feedback'][1])
report('CT-07',{'local_scope_revision':local_rev,'local_repair':repairs,'shared_review':shared,
  'shared_baseline':state['MIG']['rev'],'unrelated_baseline':state['REP']['rev'],'nonmaterial_generation':no_gen,
  'duplicate_no_effect':state==before and state_before_none==no_gen},note='Supplied reviewer materiality and effective change. Raw feedback has no authority to alter facts.')
state=copy.deepcopy(h['baseline']); seen=set()
def scope_change(e):
    scopes=sorted(set(e['old_scopes']+e['new_scopes']+e['direct']))
    for scope in scopes:
        k=(e['id'],scope)
        if e['material'] and k not in seen:
            state[scope]['generation']+=1; seen.add(k)
    return scopes
affected=scope_change(h['changes'][0]);scope_change(h['changes'][0]);ack=state['MIG']['generation']
scope_change(h['changes'][1])
report('CT-08',{'affected':affected,'generations':{s:v['generation'] for s,v in state.items()},
  'ack_generation':ack,'pending':ack!=state['MIG']['generation'],'rebind':'required' if ack!=state['MIG']['generation'] else 'not_required'},note='Explicit old/new/direct applicability, idempotency and stale generation math only.')
read_routes={}; unresolved=set(); consumed=set()
for rd in h['reads']:
    consumed.add(rd['ref'])
    route='record_only'
    if rd['material']:
        route='refresh_review' if rd['impact']=='section' else 'targeted_review'
        unresolved.add(rd['ref'])
    key=('shared' if rd['impact']=='section' else rd['impact']) if rd['material'] else 'nonmaterial'
    read_routes[key]=route
report('CT-09',{**read_routes,'consumed':sorted(consumed),'accept_before_review':not unresolved},note='Observed-read and reviewer-provided impact contract; no actual evidence semantics.')
l=F['F09']; rule=l['candidate']; revision=rule['base']; active_rules=[]
before=select(l['entries'],l['cases'][0]['tags'],100,l['cases'][0]['bid'])
decisions=[]
for d in l['decisions']:
    if d['actor']!='human':res='denied'
    elif d['base']!=revision or d['digest']!=rule['digest']:res='obsolete'
    elif d['decision']=='reject':res='inactive'
    else:
        active_rules=[rule];revision+=1;res='approved'
    decisions.append(res)
def nextbid(i):
    c=l['cases'][i];return select(l['entries'],c['tags'],100,c['bid'],active_rules)
report('CT-10',{'before':before,'decisions':decisions,'active_revision':revision,
  'after':nextbid(0),'control':nextbid(1),'independent':nextbid(2)},note='Guard and selection model only; semantic alias evaluation and human approval not executed.')
u=F['F10'];tag_only=[c['id'] for c in u['clauses'] if c['tag'] in u['retrieval_tags']]
def expand(known,group):return sorted(group) if set(group)<=set(known) else 'blocked'
report('CT-11',{'tag_only':tag_only,'expanded':expand(u['known'],u['group']),
  'missing':expand(u['blocked_variant'],u['group']),'disposition':'human_review_required' if len(u['group'])>len(tag_only) else 'review'},note='Explicit group dependency expansion; does not discover clauses or assess feasibility.')
z=F['F11']; noise=[]
base=next(f for f in g['fragments'] if f['id']=='R-MIG')
for i in range(z['noise_count']):
    noise.append(dict(base,id=f'NOISE-{i:05}',tags=['unrelated'],sections=['OTHER'],text='unrelated inventory'))
scale=FragmentIndex([base]+noise,g['bid'],g['source_regions'])
scale_result=scale.prepare(['migration'],'MIG','migration',['R-MIG'],40)
scopes=[f'S-{i}' for i in range(z['sections'])]
sessions=[(s,i) for s in scopes for i in range(z['questions_per_section'])]
normal_routes=[check_route({'baseline':'reviewed','trigger':False}) for _ in sessions]
report('CT-12',{'noise_selected':sum(k.startswith('NOISE') for k in scale_result),'selected':scale_result,
  'sections':len(scopes),'questions':len(sessions),'section_synthesis':len(set(s for s,i in sessions)),
  'routine_prechecks':normal_routes.count('check_required'),'question_sessions':len(set(sessions))},note='Actual 10,001-row SQLite index; hypothetical routing cardinalities, not actual LLM calls/performance.')
def usage(rows):return sum(r['tokens'] for r in rows) if all(r.get('tokens') is not None for r in rows) else None
missing=copy.deepcopy(z['ledger']);missing[1]['tokens']=None
report('CT-13',{'total_tokens':usage(z['ledger']),'calls':sum(r['calls'] for r in z['ledger']),
  'missing_tokens_total':usage(missing),'candidate_human_minutes':z['human_minutes'],
  'efficiency_verdict':'not_evaluated' if any(v is None for v in z['benchmark_quality'].values()) else 'requires_rubric'},note='Synthetic accounting only. Unknown usage blocks total; no actual savings measured.')
known_regions={(f['doc'],f['anchor']) for f in g['fragments'] if f['doc'] in g['source_regions'] and f['rev']!=0}
all_regions={(d,a) for d,anchors in g['source_regions'].items() for a in anchors}
unreadable=[f"{f['doc']}:{f['anchor']}" for f in g['fragments'] if f['status']=='unreadable' and f.get('material')]
unclassified=[f"{f['doc']}:{f['anchor']}" for f in g['fragments'] if f['status']=='active' and not f['tags']]
extra=g['missing_region_variant']; expanded_regions=all_regions|{(extra['doc'],extra['anchor'])}
report('CT-14',{'missing_regions':sorted(f'{d}:{a}' for d,a in all_regions-known_regions),
 'missing_variant':sorted(f'{d}:{a}' for d,a in expanded_regions-known_regions),
 'unreadable_material':unreadable,'unclassified':unclassified,
 'completion':'blocked_pending_disposition' if unreadable or all_regions-known_regions else 'coverage_recorded'},note='Source region disposition only, NOT semantic extraction completeness.')
a=h['approval']; ticket=h['ticket']
def baseline_gate(actor,digest,base):
    if actor!=a['actor']:return 'denied'
    if digest!=a['digest'] or base!=a['base']:return 'obsolete'
    return 'approved'
report('CT-15',{'old_ticket':'rebind_required' if ticket['generation']!=state['MIG']['generation'] else 'current',
 'agent':baseline_gate('agent',a['digest'],a['base']),'wrong_digest':baseline_gate(a['actor'],'BAD',a['base']),
 'exact':baseline_gate(a['actor'],a['digest'],a['base']),
 'unreviewed_dispatch':'blocked' if check_route({'baseline':'candidate','trigger':True})=='check_required' else 'allowed'},note='Synthetic exact gate and stale-pass conditions; no real user identity/fencing enforcement.')
# Test structured input roles; this cannot establish injection resistance.
bound={'trusted':{'role':'approved_task_config','prompt':'answer-v2'},'retrieved':{'role':'evidence','refs':idx.candidates(['migration'],'MIG')}}
report('CT-16',{'source_role':bound['retrieved']['role'],'instruction_role':bound['trusted']['role'],
 'private_visible':'PRIVATE' in bound['retrieved']['refs']},note='Input role and access-filtered index representation only; adversarial actual-agent test NOT RUN.')


# Previous independent case replay is executable contract evidence, not proof
# of real Dagu or persistence. It includes assertions and emits a trace.
for name in ['RFP-v05-Worked-Case.py','RFP-v09-Execution-Boundary-Replay.py']:
    path=ROOT/name
    if not path.exists():results.append({'id':name,'result':'NOT_RUN','note':'Optional prior companion absent'});continue
    run=subprocess.run([sys.executable,str(path)],capture_output=True,text=True,check=True)
    parsed=json.loads(run.stdout)
    results.append({'id':name,'result':'PASS_EXISTING_SCRIPT','trace_sha256':fp(parsed),'note':'Prior scripted fixture assertions ran; not actual integration.'})
# Coverage integrity is checkable, not proof of test completeness.
counts=Counter(a for t in suite['tests'] for a in t['acs'])
assert set(counts)==set(range(1,132)) and all(v==1 for v in counts.values())
observed={r["id"] for r in results}
for t in tests.values():
    if t['id'] not in observed:
        results.append({'id':t['id'],'result':'NOT_RUN','note':t.get('remaining_acceptance','Requires walkthrough, actual model/human or runtime integration.')})
for r in results:
    t=tests.get(r['id'])
    if t and t.get('remaining_acceptance'):
        r['remaining_acceptance']=t['remaining_acceptance']
        r['semantic_runtime_verdict']='NOT_RUN'
print(json.dumps({'specification_version':suite['specification_version'],'coverage':len(counts),'fixture_count':len(F),'acceptance_groups':len(tests),'results':results,
    'limitations':'Reference probes are selected arithmetic/state/selection examples. Each group retains human/semantic/runtime acceptance obligations; no claim that 131 acceptance criteria passed. Hypothetical session/trigger counts are not measured model calls. All semantic/runtime tests remain open.'},indent=2))

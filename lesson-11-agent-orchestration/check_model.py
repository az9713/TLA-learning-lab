"""Independent explicit-state mirror of AgentOrchestration.tla, not a TLA+ interpreter.
Python 3.10+; standard library only. Check all reachable states, actual deadlocks,
non-stuttering cycles, and fair stuttering counterexamples for this finite graph.
"""
from dataclasses import dataclass, replace, asdict
from collections import deque, Counter
from pathlib import Path
import argparse, json

@dataclass(frozen=True)
class State:
    phase: str = 'queued'
    epoch: int = 0
    tickets: frozenset = frozenset()
    current: int = 0
    pending: frozenset = frozenset()
    passed: frozenset = frozenset()
    rejected: frozenset = frozenset()
    stale: bool = False
    sealed: int = 0
    sent: int = 0
    wire: bool = False
    ack: bool = False
    seen: bool = False
    effects: int = 0
    effectRev: int = 0

TERMINAL = {'done', 'failed', 'uncertain'}
ACTIVE = {'queued', 'running', 'review'}
GROUPS = {'ClaimAny','RunResolve','CheckAny','ReviewResolve','GiveUp','SendOrFinish','DeliverOrDrop','AckOrLose'}
WORKERS = ('A','B')

def successors(s, mode, a, b):
    def edge(group, label, **kw):
        return group, label, replace(s, **kw)
    nf = mode == 'nofault'
    if s.phase == 'queued':
        if s.epoch < a:
            for w in WORKERS:
                yield edge('ClaimAny', f'Claim({w})', phase='running', epoch=s.epoch+1, tickets=s.tickets|{(w,s.epoch+1)})
        else:
            yield edge('GiveUp','GiveUp',phase='failed')
    if s.phase == 'running':
        if not nf:
            yield edge('RunResolve','Expire',phase='queued')
        for t in sorted(s.tickets):
            auth = t[1] == s.epoch
            if mode == 'stale' or auth:
                yield edge('RunResolve',f'Submit({t[0]},{t[1]})', phase='review',current=t[1],tickets=s.tickets-{t},pending=s.pending|{t[1]},stale=s.stale or not auth)
    if s.phase in ACTIVE:
        for r in sorted(s.pending):
            for ok in ((True,) if nf else (True,False)):
                yield edge('CheckAny',f'Check({r},{ok})',pending=s.pending-{r},passed=s.passed|({r} if ok else set()),rejected=s.rejected|(set() if ok else {r}))
    if s.phase == 'review':
        if not nf:
            yield edge('ReviewResolve','Rework',phase='queued',current=0)
        if (bool(s.passed) if mode=='gate' else s.current in s.passed):
            yield edge('ReviewResolve','Seal',phase='publishing',sealed=s.current)
    if s.phase == 'publishing':
        if not s.wire and not s.ack:
            if s.sent < b:
                yield edge('SendOrFinish','Send',sent=s.sent+1,wire=True)
            else:
                yield edge('SendOrFinish','Exhaust',phase='uncertain')
        if s.wire:
            yield edge('DeliverOrDrop','Apply',wire=False,ack=True,seen=True,effects=s.effects+int(mode=='dup' or not s.seen),effectRev=s.sealed)
            if not nf:
                yield edge('DeliverOrDrop','Drop',wire=False)
        if s.ack:
            yield edge('AckOrLose','ObserveAck',phase='done')
            if not nf:
                yield edge('AckOrLose','LoseAck',ack=False)
    if s.phase in TERMINAL:
        yield 'Finish','Finish',s

def invariants(s,a,b):
    epochs = set(range(1,a+1))
    typeok = (s.phase in ACTIVE|TERMINAL|{'publishing'} and 0<=s.epoch<=a and
        s.tickets<= {(w,r) for w in WORKERS for r in epochs} and
        0<=s.current<=a and 0<=s.sealed<=a and
        all(x<=epochs for x in (s.pending,s.passed,s.rejected)) and
        all(type(x) is bool for x in (s.stale,s.wire,s.ack,s.seen)) and
        0<=s.sent<=b and 0<=s.effects<=b and 0<=s.effectRev<=a)
    structural = (all(r<=s.epoch for w,r in s.tickets) and
        all(r<=s.epoch for r in s.pending|s.passed|s.rejected) and
        not (s.pending&s.passed or s.pending&s.rejected or s.passed&s.rejected) and
        (s.current in epochs if s.phase in {'review','publishing','done','uncertain'} else s.current==0) and
        ((s.phase in {'publishing','done','uncertain'}) == (s.sealed!=0)) and
        not(s.wire and s.ack) and (not s.wire or s.phase=='publishing') and s.effects<=s.sent)
    return {'TypeOK':typeok,'NoStale':not s.stale,
        'RevisionGate':s.sealed==0 or (s.sealed in s.passed and s.sealed==s.current),
        'AtMostOne':s.effects<=1,
        'EffectAuthorized':s.effects==0 or (s.effectRev==s.sealed and s.sealed!=0 and s.sealed in s.passed),
        'AckSound':not(s.ack or s.phase=='done') or (s.seen and s.effects==1),
        'SeenSound':s.seen==(s.effects>0),'Structural':structural}

def encode(s):
    return {k: sorted(v) if isinstance(v,frozenset) else v for k,v in asdict(s).items()}

def explore(mode,a,b):
    initial=State(); parent={initial:None}; q=deque([initial]); graph={}; violations={}; deadlocks=[]; count=0
    while q:
        s=q.popleft()
        for key,ok in invariants(s,a,b).items():
            if not ok: violations.setdefault(key,s)
        edges=list(successors(s,mode,a,b)); graph[s]=edges; count+=len(edges)
        if not edges: deadlocks.append(s)
        for group,label,t in edges:
            if t not in parent:
                parent[t]=(s,label); q.append(t)
    # Kahn's algorithm: prove all non-stuttering cycles absent, not just sample traces.
    indegree={s:0 for s in graph}
    for s,edges in graph.items():
        for _,_,t in edges:
            if s!=t: indegree[t]+=1
    ready=deque(s for s,d in indegree.items() if d==0); visited=0
    while ready:
        s=ready.popleft(); visited+=1
        for _,_,t in graph[s]:
            if s!=t:
                indegree[t]-=1
                if indegree[t]==0: ready.append(t)
    acyclic=visited==len(graph)
    def trace(s,stutter=False):
        path=[]
        while parent[s] is not None:
            prev,label=parent[s]; path.append({'action':label,'state':encode(s)}); s=prev
        path.append({'action':'Init','state':encode(s)}); path.reverse()
        if stutter: path.append({'action':'STUTTER forever','state':path[-1]['state']})
        return path
    def temporal(fair,target):
        # All targets here are absorbing. With a DAG modulo stuttering, any infinite
        # behavior eventually stutters forever. WF holds there iff no fair group
        # has a non-stuttering enabled transition. Do NOT use this method on a cyclic graph.
        if not acyclic: return {'status':'INCONCLUSIVE: non-stuttering cycle'}
        for s,edges in graph.items():
            enabled={g for g,_,t in edges if t!=s}
            if not target(s) and (not fair or not (enabled&GROUPS)):
                return {'status':'FAIL','trace':trace(s,True),'enabled_fair_groups':sorted(enabled&GROUPS)}
        return {'status':'PASS'}
    return {'states':len(graph),'next_edges_including_finish':count,'deadlocks':len(deadlocks),
        'nonstutter_DAG':acyclic,'phase_counts':dict(Counter(s.phase for s in graph)),
        'violations':{k:trace(s) for k,s in violations.items()},
        'fair_progress':temporal(True,lambda s:s.phase in TERMINAL),
        'unfair_progress':temporal(False,lambda s:s.phase in TERMINAL),
        'fair_success':temporal(True,lambda s:s.phase=='done')}

CASES={'safe':('ok','Safety',None,True),'live':('ok','Safety','fair_progress',True),
       'broken-stale':('stale','NoStale',None,False),'broken-gate':('gate','RevisionGate',None,False),
       'broken-dup':('dup','AtMostOne',None,False),'unfair':('ok','Safety','unfair_progress',False),
       'success':('nofault','Safety','fair_success',True),'overclaim':('ok','Safety','fair_success',False)}

def main():
    p=argparse.ArgumentParser(); p.add_argument('--attempts',type=int,default=3); p.add_argument('--sends',type=int,default=2); p.add_argument('--output',default='results/mirror.json'); args=p.parse_args()
    if min(args.attempts,args.sends)<1: p.error('positive bounds required')
    results={mode:explore(mode,args.attempts,args.sends) for mode in ('ok','stale','gate','dup','nofault')}
    rows=[]
    for name,(mode,inv,prop,expect) in CASES.items():
        r=results[mode]; v=r['violations']; safe='TypeOK' not in v and (not v if inv=='Safety' else inv not in v)
        actual=safe and r['deadlocks']==0 and (prop is None or r[prop]['status']=='PASS')
        rows.append(dict(case=name,expected='PASS' if expect else 'FAIL',actual='PASS' if actual else 'FAIL',matches=actual==expect))
    output={'bounds':{'workers':WORKERS,'attempts':args.attempts,'sends':args.sends},'cases':rows,'modes':results}
    path=Path(args.output); path.parent.mkdir(parents=True,exist_ok=True); path.write_text(json.dumps(output,indent=2)+'\n')
    for mode,r in results.items(): print(f"{mode:8} {r['states']:6} states {r['next_edges_including_finish']:6} edges deadlocks={r['deadlocks']} DAG={r['nonstutter_DAG']} violations={','.join(r['violations']) or '-'}")
    for row in rows: print(row)
    if not all(row['matches'] for row in rows): raise SystemExit(1)
if __name__=='__main__': main()

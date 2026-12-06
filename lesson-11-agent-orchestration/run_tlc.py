"""Run all TLC configurations, retaining full logs. Python 3.10+ and Java 11+."""
import argparse, subprocess, pathlib, re, json, sys
ROOT=pathlib.Path(__file__).resolve().parent
CASES={'safe':None,'live':None,'broken-stale':'NoStale','broken-gate':'RevisionGate','broken-dup':'AtMostOne','unfair':'temporal','success':None,'overclaim':'temporal'}
p=argparse.ArgumentParser(); p.add_argument('jar',type=pathlib.Path); p.add_argument('--timeout',type=int,default=180); a=p.parse_args(); jar=a.jar.resolve()
if not jar.is_file(): p.error(f'JAR not found: {jar}')
logs=ROOT/'results'/'tlc'; logs.mkdir(parents=True,exist_ok=True); rows=[]
for name,expected in CASES.items():
    cmd=['java','-cp',str(jar),'tlc2.TLC','-workers','1','-config',name+'.cfg','-metadir',str(logs/(name+'-states')),'AgentOrchestration.tla']
    try:
        r=subprocess.run(cmd,cwd=ROOT/'models',stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,timeout=a.timeout,errors='replace'); out=r.stdout; rc=r.returncode
    except subprocess.TimeoutExpired as e:
        out=(e.stdout or b''); out=out.decode(errors='replace') if isinstance(out,bytes) else out; rc=None; out+='\nTIMEOUT\n'
    except OSError as e: out=str(e); rc=None
    (logs/(name+'.log')).write_text(out,encoding='utf-8')
    if rc==0 and 'No error has been found' in out: actual='PASS'
    elif expected=='temporal' and rc not in (None,0) and re.search(r'Temporal propert(?:y|ies).*violat|liveness.*violat',out,re.I): actual='EXPECTED_COUNTEREXAMPLE'
    elif expected and expected!='temporal' and rc not in (None,0) and re.search(r'Invariant\s+'+re.escape(expected)+r'\s+is violated',out,re.I): actual='EXPECTED_COUNTEREXAMPLE'
    else: actual='UNEXPECTED_OR_UNCLASSIFIED'
    wanted='PASS' if expected is None else 'EXPECTED_COUNTEREXAMPLE'
    row=dict(case=name,expected=wanted,actual=actual,exit_code=rc,matches=actual==wanted); rows.append(row); print(row,flush=True)
(logs/'summary.json').write_text(json.dumps(rows,indent=2)+'\n')
sys.exit(0 if all(r['matches'] for r in rows) else 1)

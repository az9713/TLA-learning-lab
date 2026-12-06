from pathlib import Path
import html,json,mistune,re
root=Path(__file__).resolve().parent
j=json.loads((root/'results/mirror.json').read_text()); k=json.loads((root/'results/mirror-expanded.json').read_text())
checks={'safe':'All safety invariants','live':'Fair terminal progress','broken-stale':'NoStale','broken-gate':'RevisionGate','broken-dup':'AtMostOne','unfair':'Progress without fairness','success':'Success, no faults','overclaim':'Success, faults allowed'}
rows=['| Configuration | Check | Expected | Mirror 3/2 | Mirror 4/3 | TLC |','|---|---|---|---|---|---|']
for a,b in zip(j['cases'],k['cases']):
    rows.append(f"| `{a['case']}.cfg` | {checks[a['case']]} | {a['expected']} | {a['actual']} | {b['actual']} | NOT RUN |")
rows+=['','| Mode | States 3/2 | Edges 3/2 | States 4/3 | Edges 4/3 | Deadlocks | Non-stutter DAG |','|---|---:|---:|---:|---:|---:|---|']
for mode,a in j['modes'].items():
    b=k['modes'][mode]; rows.append(f"| `{mode}` | {a['states']:,} | {a['next_edges_including_finish']:,} | {b['states']:,} | {b['next_edges_including_finish']:,} | {a['deadlocks']} / {b['deadlocks']} | {a['nonstutter_DAG']} / {b['nonstutter_DAG']} |")
traces=[]
for title,trace,fields in [
 ('Stale authority · NoStale',j['modes']['stale']['violations']['NoStale'],['phase','epoch','tickets','current','stale']),
 ('Mismatched revision · RevisionGate',j['modes']['gate']['violations']['RevisionGate'],['phase','current','pending','passed','sealed']),
 ('Lost ACK · AtMostOne',j['modes']['dup']['violations']['AtMostOne'],['phase','sealed','sent','wire','ack','seen','effects']),
 ('No fairness · Progress',j['modes']['ok']['unfair_progress']['trace'],['phase','epoch']),
 ('Fair failure · Success',j['modes']['ok']['fair_success']['trace'],['phase','epoch','effects'])]:
    traces += ['#### '+title,'','| Step | Action | '+' | '.join(fields)+' |','|---:|---|'+'---|'*len(fields)]
    for i,t in enumerate(trace):
        vals=[json.dumps(t['state'][f],separators=(',',':')) for f in fields]
        traces.append(f"| {i} | `{t['action']}` | "+' | '.join('`'+v+'`' for v in vals)+' |')
    traces.append('')
sources=[]
for f in [root/'models/AgentOrchestration.tla',*sorted((root/'models').glob('*.cfg')),root/'check_model.py',root/'run_tlc.py',root/'results/mirror.log',root/'results/mirror-expanded.log',root/'results/tlc-status.txt']:
    sources.append(f'<details class="source"><summary>{html.escape(str(f.relative_to(root)))}</summary><pre><code>{html.escape(f.read_text())}</code></pre></details>')
md=(root/'lesson.md').read_text().replace('<!-- RESULTS -->','\n'.join(rows)).replace('<!-- TRACES -->','\n'.join(traces)).replace('<!-- SOURCES -->','\n'.join(sources))
# Mistune renders the Markdown in exercise details if separated by blank lines; HTML source blocks are raw.
renderer=mistune.create_markdown(escape=False,plugins=['table'])
body=renderer(md)
# Add anchor navigation and responsive table wrappers.
nav=[]
def head(m):
    text=m.group(1); slug='section-'+str(len(nav)+1); nav.append((slug,text)); return f'<h2 id="{slug}">{text}</h2>'
body=re.sub(r'<h2>(.*?)</h2>',head,body,flags=re.S)
body=body.replace('<table>','<div class="table-scroll"><table>').replace('</table>','</table></div>')
navhtml=''.join(f'<a href="#{a}">{t}</a>' for a,t in nav)
css='''*{box-sizing:border-box}html{scroll-behavior:smooth;color-scheme:dark}body{margin:0;background:#0b1421;color:#e0e9f3;font:16px/1.65 system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}main{max-width:1080px;margin:auto;padding:32px 28px 70px}h1{font-size:clamp(2rem,5vw,3.3rem);line-height:1.13;letter-spacing:-.04em;color:#f2f7ff;margin:24px 0}h2{font-size:1.65rem;line-height:1.25;border-top:1px solid #34465b;padding-top:28px;margin-top:46px;color:#d3e5fc;scroll-margin-top:18px}h3{font-size:1.22rem;color:#a9cbef;margin:28px 0 10px}h4{font-size:1.05rem;color:#b7d7f5;margin-bottom:8px}a{color:#8ac6ff}p{margin:12px 0}strong{color:#f2f7ff}nav{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:8px 20px;padding:18px 0;border-bottom:1px solid #34465b}nav a{font-size:.9rem;text-decoration:none}nav a:hover{text-decoration:underline}.eyebrow{letter-spacing:.15em;color:#91afd0;font-weight:700;font-size:.78rem;text-transform:uppercase}.table-scroll{overflow:auto;margin:18px 0}table{border-collapse:collapse;width:100%;font-size:.91rem;background:#111e2e}th,td{padding:10px 12px;border-bottom:1px solid #2c4055;text-align:left;vertical-align:top}th{background:#1a2c43;color:#d9e9ff}tr:nth-child(even){background:#142235}code{font-family:ui-monospace,SFMono-Regular,Consolas,monospace;font-size:.88em;color:#c4e2ff;overflow-wrap:anywhere}pre{background:#070f1b;border:1px solid #30445d;padding:16px;overflow:auto;border-radius:8px;line-height:1.45;tab-size:2}pre code{overflow-wrap:normal;white-space:pre;color:#d4e6f8}details{border:1px solid #34465b;border-radius:8px;margin:12px 0;padding:12px 16px;background:#111e2e}summary{cursor:pointer;font-weight:650;color:#cbe0fb}details[open] summary{margin-bottom:12px}.diagram{overflow:auto;background:#111e2e;border:1px solid #34465b;border-radius:8px;padding:12px}.diagram svg{display:block;width:100%;min-width:650px}footer{margin-top:48px;color:#91a8bf;font-size:.9rem}li{margin:5px 0} @media(max-width:600px){main{padding:20px 15px 40px}th,td{padding:8px}h2{font-size:1.4rem}} @media print{body{background:white;color:#111;color-scheme:light}main{max-width:none;padding:0}h1,h2,h3,h4,strong,code,summary{color:#111}table,th,tr:nth-child(even),details,pre{background:white;color:#111}pre code{color:#111}nav{display:none}}'''
page='<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Lesson 11 | Verified coding-agent orchestration</title><style>'+css+'</style></head><body><main><div class="eyebrow">TLA+ learning lab / advanced extension</div><nav aria-label="Lesson navigation">'+navhtml+'</nav>'+body+'<footer>Standalone lesson · Source and results included in the companion ZIP · No repository modifications</footer></main></body></html>'
(root/'lesson.html').write_text(page,encoding='utf-8')
print('HTML bytes',len(page.encode()),'sections',len(nav),'tables',body.count('<table>'),'details',body.count('<details'))

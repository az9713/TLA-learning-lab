import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
const escape=s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
const hash=b=>crypto.createHash('sha256').update(b).digest('hex').toUpperCase();

export function loadAdvanced(root){
 const metadata=JSON.parse(fs.readFileSync(path.join(root,'advanced-lessons.json'),'utf8')).lessons;
 return metadata.map(meta=>{
  const record=JSON.parse(fs.readFileSync(path.join(root,meta.record),'utf8'));
  const modelHash=hash(fs.readFileSync(path.join(root,meta.module)));
  const parserValid=record.modelSha256===modelHash && record.suites[0]?.parser?.passed===true
    && record.suites[0].parser.modelSha256===modelHash;
  const rows=record.suites.flatMap(suite=>suite.cases.map(row=>{
   const source=fs.readFileSync(path.join(root,meta.configDirectory,row.case+'.cfg'));
   const text=source.toString('utf8')
    .replace(/(MaxAttempts\s*=\s*)\d+/,(_,p)=>p+suite.bounds.attempts)
    .replace(/(MaxSends\s*=\s*)\d+/,(_,p)=>p+suite.bounds.sends);
   const valid=parserValid && row.passed===true && row.modelSha256===modelHash
    && row.configSha256===hash(source) && row.effectiveConfigSha256===hash(Buffer.from(text));
   return {...row,bounds:suite.bounds,valid};
  }));
  const coverage=record.suites.length===2 && record.suites.every(s=>
   s.cases.length===meta.cases.length && meta.cases.every(c=>s.cases.some(r=>r.case===c)))
   && record.suites.some(s=>s.bounds.attempts===3&&s.bounds.sends===2)
   && record.suites.some(s=>s.bounds.attempts===4&&s.bounds.sends===3);
  return {...meta,record,rows,parserValid,verified:coverage&&rows.every(r=>r.valid)};
 });
}

export function advancedCard(entry,number){
 return '<article class="project card advanced-lesson" id="lesson-'+escape(entry.id)+'" data-project="'+number+'">'+
 '<div class="project-top"><span class="number">'+number+'</span><span class="tag">Advanced extension</span></div>'+
 '<h3>'+escape(entry.title)+'</h3><p><strong>Prerequisites:</strong> projects 09 and 10.</p>'+
 '<p>'+escape(entry.summary)+'</p><p>This complete lesson connects lease authority, immutable revision evidence, and durable publication deduplication. It includes a TLA+ model, eight configurations, an independent checker, proof arguments, worked exercises, and implementation mappings.</p>'+
 '<p><strong>Verification:</strong> '+(entry.verified?'SANY parsed the module; all 16 TLC experiments produced their expected outcomes at bounds 3/2 and 4/3.':'Verification is stale or incomplete for the current source.')+'</p>'+
 '<p><a href="'+escape(entry.url)+'">Open Lesson 11: verified coding-agent orchestration</a> · <a href="verification.html#lesson-11-verification">Read its verification record</a></p></article>';
}

export function advancedReport(entries){
 return entries.map(entry=>'<section id="lesson-11-verification"><h2>Lesson 11: coding-agent orchestration</h2>'+
 '<p>SANY: '+(entry.parserValid?'parsed and semantically analyzed':'not verified for current source')+
 '. Recorded at '+escape(entry.record.checkedAtUtc)+'. '+escape(entry.record.checker)+', one worker; deadlock checking enabled. '+
 '<a href="'+escape(entry.sourceRecord)+'">Exact source hashes and detailed results</a>.</p>'+
 '<p>Eight configurations were checked at 3 attempts / 2 sends and at 4 attempts / 3 sends. Invariant and temporal counterexamples are expected negative-test outcomes. The independent Python mirror and hand-worked proof are separate forms of evidence.</p>'+
 '<div class="table-wrap"><table><thead><tr><th>Configuration</th><th>Attempts / sends</th><th>Observed TLC outcome</th><th>Distinct states</th></tr></thead><tbody>'+
 entry.rows.map(row=>'<tr><td>'+escape(row.case)+'</td><td>'+row.bounds.attempts+' / '+row.bounds.sends+'</td><td>'+
 escape(row.valid?row.outcome:'Not verified for current source')+'</td><td>'+escape(row.distinct??'—')+'</td></tr>').join('')+
 '</tbody></table></div></section>').join('');
}

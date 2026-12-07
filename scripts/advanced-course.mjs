import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
const escape=s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
const hash=b=>crypto.createHash('sha256').update(b).digest('hex').toUpperCase();
const boundsLabel=b=>Object.entries(b).map(([k,v])=>k+'='+String(v)).join(', ');

export function loadAdvanced(root){
 const metadata=JSON.parse(fs.readFileSync(path.join(root,'advanced-lessons.json'),'utf8')).lessons;
 return metadata.map(meta=>{
  const record=JSON.parse(fs.readFileSync(path.join(root,meta.record),'utf8'));
  const modelHash=hash(fs.readFileSync(path.join(root,meta.module)));
  const parserValid=record.modelSha256===modelHash && record.suites[0]?.parser?.passed===true
    && record.suites[0].parser.modelSha256===modelHash;
  const parameters=meta.parameters??{MaxAttempts:'attempts',MaxSends:'sends'};
  const expectedBounds=meta.bounds??[{attempts:3,sends:2},{attempts:4,sends:3}];
  const rows=record.suites.flatMap(suite=>suite.cases.map(row=>{
   const source=fs.readFileSync(path.join(root,meta.configDirectory,row.case+'.cfg'));
   let text=source.toString('utf8');
   for(const [constant,key] of Object.entries(parameters)){
    text=text.replace(new RegExp('('+constant+'\\s*=\\s*)\\d+'),(_,p)=>p+suite.bounds[key]);
   }
   const valid=parserValid && row.passed===true && row.modelSha256===modelHash
    && row.configSha256===hash(source) && row.effectiveConfigSha256===hash(Buffer.from(text));
   return {...row,bounds:suite.bounds,valid};
  }));
  const coverage=record.suites.length===expectedBounds.length && record.suites.every(s=>
   s.cases.length===meta.cases.length && meta.cases.every(c=>s.cases.some(r=>r.case===c)))
   && expectedBounds.every(b=>record.suites.some(s=>Object.entries(b).every(([k,v])=>s.bounds[k]===v)));
  return {...meta,record,rows,parserValid,verified:coverage&&rows.every(r=>r.valid)};
 });
}

export function advancedCard(entry,number){
 const legacy=number===11;
 return '<article class="project card advanced-lesson" id="lesson-'+escape(entry.id)+'" data-project="'+number+'">'+
 '<div class="project-top"><span class="number">'+number+'</span><span class="tag">Advanced course</span></div>'+
 '<h3>'+escape(entry.title)+'</h3><p><strong>Prerequisites:</strong> '+escape(entry.requires??'projects 09 and 10.')+'</p>'+
 '<p>'+escape(entry.summary)+'</p><p>'+(legacy?'This complete lesson connects lease authority, immutable revision evidence, and durable publication deduplication. It includes an independent checker and seven worked exercises.':'This complete lesson includes a paper exercise, precise state and action definitions, a hand-worked safety and progress argument, four worked exercises, implementation mappings and an explicit finish line.')+'</p>'+
 '<p><strong>Verification:</strong> '+(entry.verified?'SANY parsed the module; all '+entry.rows.length+' TLC experiments produced their expected outcomes at two finite bounds.':'Verification is stale or incomplete for the current source.')+'</p>'+
 '<p><a href="'+escape(entry.url)+'">Open Lesson '+number+': '+escape(entry.title.toLowerCase())+'</a> · <a href="verification.html#lesson-'+number+'-verification">Read its verification record</a></p></article>';
}

export function advancedReport(entries){
 return entries.map(entry=>{
 const number=Number(entry.id.slice(0,2));
 return '<section id="lesson-'+number+'-verification"><h2>Lesson '+number+': '+escape(entry.title)+'</h2>'+
 '<p>SANY: '+(entry.parserValid?'parsed and semantically analyzed':'not verified for current source')+
 '. Recorded at '+escape(entry.record.checkedAtUtc)+'. '+escape(entry.record.checker)+', one worker; deadlock checking enabled. '+
 '<a href="'+escape(entry.sourceRecord)+'">Exact source hashes and detailed results</a>.</p>'+
 '<p>'+entry.cases.length+' configurations were checked at two finite bounds. Invariant and temporal counterexamples are expected negative-test outcomes. Hand-worked proofs have a separate scope; no proof-assistant verification is claimed.</p>'+
 '<div class="table-wrap"><table><thead><tr><th>Configuration</th><th>Finite bounds</th><th>Observed TLC outcome</th><th>Distinct states</th></tr></thead><tbody>'+
 entry.rows.map(row=>'<tr><td>'+escape(row.case)+'</td><td>'+escape(boundsLabel(row.bounds))+'</td><td>'+
 escape(row.valid?row.outcome:'Not verified for current source')+'</td><td>'+escape(row.distinct??'-')+'</td></tr>').join('')+
 '</tbody></table></div></section>';
 }).join('');
}

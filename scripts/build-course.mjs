import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import {fileURLToPath} from 'node:url';
import {loadAdvanced,advancedCard,advancedReport} from './advanced-course.mjs';
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const read=p=>fs.readFileSync(path.join(root,p),'utf8').replace(/^\uFEFF/,'');
const write=(p,s)=>{fs.mkdirSync(path.dirname(path.join(root,p)),{recursive:true});fs.writeFileSync(path.join(root,p),s,'utf8');};
const e=s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
const sha=s=>crypto.createHash('sha256').update(s).digest('hex').toUpperCase();
const {lessons}=JSON.parse(read('curriculum.json'));
const {lessons:theoryLessons}=JSON.parse(read('theory.json'));
const theoryById=new Map(theoryLessons.map(t=>[t.id,t]));
if(lessons.length!==10)throw Error('Exactly ten lessons required');
if(theoryById.size!==10||lessons.some(l=>!theoryById.has(l.id)))throw Error('Every lesson requires a distinct formal treatment');
for(const l of lessons){
 write('models/'+l.id+'/'+l.name+'.tla',l.model);
 for(const [mode,content] of Object.entries(l.configs))write('models/'+l.id+'/'+mode+'.cfg',content);
}
const evidence=fs.existsSync(path.join(root,'verification-results.json'))?JSON.parse(read('verification-results.json')):null;
const resultFor=(l,mode)=>{
 const r=evidence?.results.find(r=>r.project===l.id&&r.mode===mode);
 if(!r||!r.passed)return null;
 if(r.modelSha256!==sha(fs.readFileSync(path.join(root,'models',l.id,l.name+'.tla'))))return null;
 if(r.configSha256!==sha(fs.readFileSync(path.join(root,'models',l.id,mode+'.cfg'))))return null;
 return r;
};
const validCount=lessons.reduce((n,l)=>n+['safe','broken','liveness'].filter(m=>resultFor(l,m)).length,0);
const advancedLessons=loadAdvanced(root);
const advancedCount=advancedLessons.reduce((n,l)=>n+(l.verified?l.rows.length:0),0);
const totalChecks=30+advancedLessons.reduce((n,l)=>n+l.cases.length*2,0);
const status=validCount+advancedCount===totalChecks?totalChecks+' of '+totalChecks+' recorded checks match these sources: 30 foundational experiments and 72 advanced experiments at two bounds.':'Verification is incomplete or source hashes changed. See the verification report.';
const list=xs=>'<ul>'+xs.map(s=>'<li>'+e(s)+'</li>').join('')+'</ul>';
const paragraphs=xs=>xs.map(s=>'<p>'+e(s)+'</p>').join('');
const code=s=>'<pre><code>'+e(s)+'</code></pre>';
const formula=s=>'<pre class="formula"><code>'+e(s)+'</code></pre>';
function formalDefinitions(l){
 const t=theoryById.get(l.id);
 return '<div class="formal-definitions" id="formal-'+l.id+'"><h4>Formal definitions: '+e(t.title)+'</h4><p class="small">These are mathematical descriptions of the module, with Broken = FALSE unless stated otherwise. Reasoning symbols such as J are not extra definitions in the downloadable source. <a href="#formal-foundations">Read the shared mathematical foundations</a>.</p>'+t.definitions.map(d=>'<h5>'+e(d[0])+'</h5>'+formula(d[1])+'<p>'+e(d[2])+'</p>').join('')+'</div>';
}
function formalProof(l){
 const t=theoryById.get(l.id);
 return '<div class="formal-derivation"><h5>Initialization obligation</h5><p>'+e(t.initialization)+'</p><h5>Preservation obligations</h5><ol>'+t.preservation.map(s=>'<li>'+e(s)+'</li>').join('')+'</ol><h5>Consequence and scope</h5><p>'+e(t.consequence)+'</p><p class="small">This is a hand-worked proof argument under the stated assumptions. No proof-assistant verification is claimed.</p></div>';
}
function formalProgress(l){
 const t=theoryById.get(l.id);
 return '<div class="formal-progress"><h5>Temporal claim and derivation</h5>'+formula(t.progressFormula)+'<ol>'+t.progressSteps.map(s=>'<li>'+e(s)+'</li>').join('')+'</ol></div>';
}
function proofExercise(l){
 const q=theoryById.get(l.id).exercise;
 return '<div class="exercise theory-exercise"><h5>Proof exercise</h5><p>'+e(q[0])+'</p><details><summary>Hint</summary><p>'+e(q[1])+'</p></details><details><summary>Worked answer</summary><p>'+e(q[2])+'</p></details></div>';
}
const modeNames={safe:'Repaired safety',broken:'Deliberate bug',liveness:'Fair progress'};
function lesson(l,i){
 const base='models/'+l.id+'/';
 const tocLabel=String(i+1).padStart(2,'0')+' · '+l.title;
 const trace='<div class="table-wrap"><table><caption>Hand-written witness; TLC may choose a different equivalent trace.</caption><thead><tr><th>State</th><th>Action</th><th>Snapshot / observation</th></tr></thead><tbody>'+l.trace.map(row=>'<tr>'+row.map(s=>'<td>'+e(s)+'</td>').join('')+'</tr>').join('')+'</tbody></table></div>';
 const evidenceRows=['safe','broken','liveness'].map(m=>{const r=resultFor(l,m);return '<tr><td>'+modeNames[m]+'</td><td>'+(r?e(r.outcome):'Not verified for these exact sources')+'</td><td>'+(r?e(r.distinct??'—'):'—')+'</td></tr>';}).join('');
 return '<article class="project card full-lesson" id="lesson-'+l.id+'" data-project="'+(i+1)+'">'+
 '<div class="project-top"><span class="number">'+String(i+1).padStart(2,'0')+'</span><span class="tag">'+e(l.duration)+'</span></div>'+
 '<h3>'+e(l.title)+(i===0?' <span class="pick">Start here</span>':'')+'</h3>'+
 '<p class="small"><strong>Prerequisites:</strong> '+e(l.requires)+'</p>'+
 '<p><strong>Why this is a good beginner project:</strong> '+e(l.why)+'</p>'+
 '<p><strong>Key concepts:</strong> '+e(l.concept)+'</p>'+
 '<h4>Learning objectives</h4>'+list(l.goals)+
 '<h4>1. Define the system and its boundary</h4><p>'+e(l.scenario)+'</p><h5>Assumptions to keep visible</h5>'+list(l.assumptions)+
 '<div class="table-wrap"><table><caption>State design and constants</caption><thead><tr><th>Name</th><th>Domain / initial value</th><th>Meaning</th></tr></thead><tbody>'+l.state.map(row=>'<tr>'+row.map(s=>'<td>'+e(s)+'</td>').join('')+'</tr>').join('')+'</tbody></table></div>'+
 formalDefinitions(l)+'<h4>2. Predict behavior on paper</h4><ol>'+l.paper.map(s=>'<li>'+e(s)+'</li>').join('')+'</ol>'+
 '<h4>3. Read the specification</h4>'+paragraphs(l.explain)+
 '<p><a href="'+base+l.name+'.tla" download>Download '+l.name+'.tla</a>. One complete module contains both variants; the constant Broken selects the deliberate defect.</p>'+
 '<details><summary>Complete '+e(l.name)+'.tla source</summary>'+code(l.model)+'</details>'+
 '<h4>4. Run three controlled experiments</h4><p>Keep the module unchanged between runs. The configurations select Broken, the behavior specification, and the properties independently. Run these commands from this lesson’s model folder; replace TLA_TOOLS_JAR with your existing official JAR path.</p>'+
 code(['safe','broken','liveness'].map(m=>'java -cp "TLA_TOOLS_JAR" tlc2.TLC -workers 1 -config '+m+'.cfg '+l.name+'.tla').join('\n'))+
 ['safe','broken','liveness'].map(m=>'<details><summary>'+modeNames[m]+' · '+m+'.cfg</summary><p><a href="'+base+m+'.cfg" download>Download '+m+'.cfg</a></p>'+code(l.configs[m])+'</details>').join('')+
 '<div class="table-wrap results"><table><caption>Recorded TLC results for the source hashes in this edition</caption><thead><tr><th>Experiment</th><th>Observed outcome</th><th>Distinct states</th></tr></thead><tbody>'+evidenceRows+'</tbody></table></div>'+
 '<p class="small">The broken experiment is successful as a teaching test only when the named invariant is violated. A parser error, TypeOK failure or interrupted run is not the intended counterexample. <a href="verification.html">Checker version, provenance and full results</a>.</p>'+
 '<h4>5. Diagnose and repair the bug</h4>'+trace+'<p>'+e(l.diagnosis)+'</p>'+
 '<h4>6. Explain why the repair works</h4><p>'+e(l.proof)+'</p>'+formalProof(l)+
 '<h4>7. Separate progress from safety</h4><p>'+e(l.liveness)+'</p>'+formalProgress(l)+
 '<p class="small">The liveness configuration checks Progress under FairSpec with Broken = FALSE. It establishes that particular property under those explicit assumptions; it does not establish all useful progress requirements.</p>'+
 '<h4>8. Exercises and worked answers</h4><p>Write an answer before opening the hint or solution. Name the state, action or behavior that supports your reasoning.</p>'+
 l.exercises.map((x,j)=>'<div class="exercise"><h5>Exercise '+(j+1)+'</h5><p>'+e(x[0])+'</p><details><summary>Hint</summary><p>'+e(x[1])+'</p></details><details><summary>Worked answer</summary><p>'+e(x[2])+'</p></details></div>').join('')+
 proofExercise(l)+'<h4>9. Finish line</h4><p>'+e(l.finish)+'</p>'+
 '<p><strong>Optional extension:</strong> '+e(l.extension)+'</p>'+
 '<p class="small"><a href="#course-map">Back to the course map</a>'+(i<9?' · <a href="#lesson-'+lessons[i+1].id+'">Next: '+e(lessons[i+1].title)+'</a>':' · <a href="lesson-11-agent-orchestration/lesson.html">Next: Lesson 11 — verified coding-agent orchestration</a>')+'</p></article>';
}
const glossary=[
['==','Defines an operator; it is not an assignment.'],['=','Mathematical equality. In an action, n\\u0027 = n+1 constrains the next state.'],
["x'","Value of x in the next state; unprimed x is its current value."],
['/\\  and  \\/','Conjunction and disjunction; no sequential ordering or priority is implied.'],
['~P  and  P => Q','Negation and implication. An implication is true whenever its antecedent is false.'],
['\\in  and  \\notin','Set membership and non-membership.'],
['\\E x \\in S : P','There exists x in finite set S satisfying P. In Next, this represents a choice of participant.'],
['\\A x \\in S : P','For every x in S, P holds.'],
['UNCHANGED <<x,y>>',"Shorthand for x' = x and y' = y. Every action must constrain every next-state variable."],
['<<a,b>>','An ordered tuple; a finite sequence uses one-based indexing.'],
['[x \\in S |-> E]','A function whose value at x is E; f[x] reads an entry.'],
['[f EXCEPT ![x] = E]','A new function that agrees with f except at x.'],
['[S -> T]','The set of functions with domain S and values in T.'],
['SUBSET S','The power set of S, consisting of all subsets.'],
['S \\cup T, S \\ T, S \\X T','Union, set difference and Cartesian product.'],
['[Next]_vars','A Next step or a step that leaves the entire vars tuple unchanged.'],
['[]P  and  <>P','Always P and eventually P, interpreted over a whole infinite behavior.'],
['WF_vars(A)','Weak fairness: a continuously enabled non-stuttering A step cannot be postponed forever.'],
['SF_vars(A)','Strong fairness: if non-stuttering A steps are enabled infinitely often, they occur infinitely often.']
];
const common='<section id="course-map"><div class="eyebrow">Eighteen projects · increasing difficulty</div><h2>A laboratory for precise reasoning.</h2>'+
 '<p>The ten foundational projects develop formal definitions, inductive preservation obligations and a temporal progress argument. Lessons 11–18 apply these ideas to durable, concurrent and adaptable orchestration. Begin with the <a href="#formal-foundations">mathematical foundations</a>, which define the state, action and behavior semantics used throughout. Each foundational project adds a proof exercise to its three practical exercises: forty worked exercises, followed by seven in Lesson 11 and twenty-eight in Lessons 12–18: seventy-five worked exercises in total.</p>'+
 '<p>This course assumes experience with abstract reasoning, but no TLA+ vocabulary or distributed-systems background. Each lesson introduces its modeling machinery locally. Work through the first three in order, then follow the sequence or use the prerequisite labels.</p>'+
 '<p>The objective is to align three things: an informal requirement, a transition system, and a defensible conclusion from evidence. Mathematical sophistication helps with the arguments; the new discipline is making the atomic boundary and environmental assumptions explicit.</p>'+
 '<ol class="course-map">'+lessons.map((l,i)=>'<li><a href="#lesson-'+l.id+'">'+e(l.title)+'</a><span class="small"> — '+e(l.concept)+'</span></li>').join('')+advancedLessons.map(l=>'<li><a href="#lesson-'+l.id+'">'+e(l.title)+'</a><span class="small"> — advanced extension: leases, revision evidence and durable publication.</span></li>').join('')+'</ol>'+
 '<p class="note good"><strong>Validation status:</strong> '+e(status)+' <a href="verification.html">Read the recorded results</a>. Narrative traces are hand-written witnesses, not verbatim TLC transcripts.</p>'+
 '<h3>How to study each project</h3><ol><li>Read the scope and predict the shortest failure before running anything.</li><li>Write complete snapshots, not only the variables that changed.</li><li>Run repaired safety, deliberate bug and fair progress as separate experiments.</li><li>Explain the first failing predicate. A failing property is a question about the requirements as well as the transition rules.</li><li>Write the preservation argument and answer the exercises before reading their worked solutions.</li><li>Record what the finite experiment leaves open. Extend only one assumption at a time.</li></ol>'+
 '<h3>What the supplied files mean</h3><p>Each foundational project has one complete .tla module and three .cfg files. Lesson 11 has eight configurations; Lessons 12–18 each have four. Each advanced module has a two-bound verification record. Broken = FALSE selects the repair; Broken = TRUE selects one deliberate defect. These constants are fixed per execution. safe.cfg checks TypeOK and the lesson’s safety requirement. broken.cfg expects the designated invariant to fail. liveness.cfg checks Progress under FairSpec, which makes additional scheduling or environmental assumptions explicit.</p>'+
 '<p>The examples are small enough for exhaustive TLC exploration. Successful safety checking means every reachable state in the configured instance satisfies the checked invariants. Liveness checking also reasons about cycles, including possible infinite stuttering. It does not prove that an implementation refines the model, and it does not replace a mathematical proof for arbitrary sizes.</p>'+
 '<details><summary>Notation reference · introduced progressively</summary><div class="table-wrap"><table><thead><tr><th>Notation</th><th>Reading</th></tr></thead><tbody>'+glossary.map(r=>'<tr><td><code>'+e(r[0].replaceAll('\\u0027',"'"))+'</code></td><td>'+e(r[1].replaceAll('\\u0027',"'"))+'</td></tr>').join('')+'</tbody></table></div></details>'+
 '<details><summary>Tool on-ramp and reproducible checking</summary><p>The paper exercises require no setup. To run the supplied files, use an existing compatible Java runtime and the official TLA+ tools JAR. The <a href="https://github.com/tlaplus/tlaplus">official repository</a> documents current prerequisites and releases. This edition was checked with the portable 1.7.4 JAR; no system installer was used.</p>'+
 '<ol><li>Download or clone the complete learning-lab repository to keep the relative source links working offline. The main guide embeds the ten foundational lessons; each advanced lesson is a separate self-contained HTML page with its sources embedded. Save the complete repository for all lessons and relative downloads.</li><li>Open a terminal in one model directory, such as models/01-counter. Save the .tla and all three .cfg files together if downloading individually.</li><li>Run the three commands printed in the lesson. Replace TLA_TOOLS_JAR with the path to your JAR, retaining quotes around paths with spaces.</li><li>Inspect the named invariant and complete counterexample. TLC deliberately exits with a nonzero status for a failing invariant; a syntax or semantic error is a different outcome.</li><li>For an optional batch check on PowerShell 7, run the supplied checker from the repository root:</li></ol>'+
 code('python scripts/verify_models.py --jar "PATH_TO/tla2tools.jar" --output "PATH_TO/check-results"')+
 '<p>The checker writes logs and results to a temporary directory, including expected failures. It downloads and installs nothing. Use --java to name a runtime if java is not on PATH. GitHub Actions automatically runs all 102 expectations on pushes and pull requests and retains console logs and summaries.</p>'+
 '<p><strong>Troubleshooting:</strong> the MODULE name must match its .tla filename. Run from the folder containing its .cfg files. An unknown operator usually indicates a missing EXTENDS module; a next-state variable not assigned indicates an incomplete action. A deadlock may be a real stuck state or an intended terminal outcome: model completion explicitly before disabling the check. A temporal counterexample is a behavior with a repeating suffix, not necessarily one bad state.</p></details>'+
 '<h3>Evidence and argument</h3><p>To prove an invariant I, establish Init ⇒ I and I ∧ [Next]_vars ⇒ I\\u0027, often using a stronger supporting invariant. TLC explores states reachable from Init; mathematical induction must also handle any additional states admitted by the induction hypothesis. That difference explains why a property can pass TLC while being too weak to serve alone in a step proof.</p>'+
 '<p>Fairness is a restriction on admitted behaviors. It must be justified by the scheduling contract or implemented protocol. Weak fairness excludes permanent neglect of a continuously enabled action; strong fairness also excludes repeated neglect of an intermittently enabled one. Neither implies a wall-clock deadline.</p></section>';
const content=common+lessons.map(lesson).join('\n')+advancedLessons.map((l,i)=>advancedCard(l,lessons.length+i+1)).join('\n');
let template;
const templatePath='scripts/guide-template.html';
if(fs.existsSync(path.join(root,templatePath)))template=read(templatePath);
else{
 template=read('project-proposal.html');
 const panel=/<div id="projects-panel"[\s\S]*?\n<footer>/;
 if(!panel.test(template))throw Error('Cannot locate project panel');
 template=template.replace(panel,'<div id="projects-panel" class="tabpanel" role="tabpanel" aria-labelledby="projects-tab" tabindex="0">\n<!--LESSON_CONTENT-->\n</div>\n<footer>');
 template=template.replace(/<div class="note"><strong>Example status:<\/strong>[\s\S]*?<\/div>/,'<div class="note"><!--CHECK_STATUS--></div>');
 template=template.replace('TLA+ Learning Lab · absolute beginner edition','TLA+ Learning Lab · first course for experienced thinkers');
 template=template.replace('<title>TLA+ Learning Lab · Start small</title>','<title>TLA+ Learning Lab · Ten worked projects</title>');
 template=template.replace('A first TLA+ tutorial and ten small projects, from a bounded counter to retries and stale workers.','A rigorous introduction and ten complete TLA+ projects with models, bug experiments, proofs, exercises and worked solutions.');
 template=template.replace('These are source examples for a later session. They are embedded in this page; no model or configuration files were created for you.','This introductory listing develops the notation. Project 01 provides a downloadable, parameterized version together with checked safety, bug and liveness configurations.');
 template=template.replace('Source examples and expected counterexamples are illustrative. No TLA+ parser or TLC execution was performed. No TLA+ tools were installed.','The ten downloadable project models have recorded TLC results. Explanatory traces are hand-written witnesses; the introductory listing is discussed separately. See the verification report for exact source hashes and scope.');
 template=template.replace('<li><a href="https://lamport.azurewebsites.net/tla/tutorial/home.html">','<li><a href="https://lamport.azurewebsites.net/tla/book.html">Specifying Systems</a> — Lamport’s reference book; especially specifications, fairness and the model checker.</li>\n<li><a href="https://lamport.azurewebsites.net/tla/tutorial/home.html">');
 template=template.replace('</style>','.full-lesson{scroll-margin-top:20px}.full-lesson h4{font-size:1.2rem;color:var(--mint);margin:32px 0 12px}.full-lesson h5{font-size:1rem;margin:20px 0 8px}.exercise{border-top:1px solid var(--line);margin-top:20px;padding-top:4px}.exercise details{margin-top:10px}.course-map li{padding:5px 0}caption{text-align:left;padding:12px;color:var(--muted);font-size:.85rem}.results{margin-top:20px}@media print{details{display:block}details>summary{font-weight:bold}.full-lesson{break-before:page}}\n</style>');
 write(templatePath,template);
}
if(!template.includes('<!--LESSON_CONTENT-->')||!template.includes('<!--CHECK_STATUS-->'))throw Error('Template markers missing');
if(!template.includes('<!--THEORY_FOUNDATIONS-->'))throw Error('Mathematical foundations marker missing');
const html=template.replace('<!--LESSON_CONTENT-->',()=>content.replaceAll('\\u0027',"'")).replace('<!--THEORY_FOUNDATIONS-->',()=>read('scripts/theory-foundations.html')).replace('<!--CHECK_STATUS-->',()=>'<strong>Checked edition:</strong> '+e(status)+' <a href="verification.html">Verification details</a>. Mathematical derivations are hand-worked; narrative traces are illustrative.');
write('project-proposal.html',html);
const rows=lessons.flatMap(l=>['safe','broken','liveness'].map(m=>{const r=resultFor(l,m);return '<tr><td>'+e(l.title)+'</td><td>'+modeNames[m]+'</td><td>'+e(r?.outcome??'Not verified for current sources')+'</td><td>'+e(r?.distinct??'—')+'</td></tr>';})).join('');
const style=html.match(/<style>([\s\S]*?)<\/style>/)[1];
write('verification.html','<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>TLC verification record</title><style>'+style+'</style></head><body><main><header><div class="eyebrow">Reproducible evidence</div><h1>TLC verification record</h1><p>'+e(status)+'</p><p><a href="project-proposal.html">Return to the learning lab</a></p></header><section><h2>Scope and provenance</h2><p>Foundational checks recorded at '+e(evidence?.checkedAtUtc??'not yet checked')+' using '+e(evidence?.checker??'not recorded')+', one worker. The checker was run in exhaustive model-checking mode. All configurations retain deadlock checking. Fair progress experiments check Progress under FairSpec.</p><p>Checker JAR SHA-256: <code>'+e(evidence?.jarSha256??'not recorded')+'</code>.</p><p>Source and configuration hashes must match the recorded result before this build labels a check as verified. <a href="verification-results.json">Machine-readable results and exact hashes</a>. The record contains no machine paths, credentials or raw local logs.</p><div class="table-wrap"><table><thead><tr><th>Project</th><th>Experiment</th><th>Observed result</th><th>Distinct states</th></tr></thead><tbody>'+rows+'</tbody></table></div><h2>Interpreting the result</h2><p>A completed repaired safety check found no invariant violation in that finite instance. An expected bug violation is a successful negative test, not a safe model. A completed liveness check establishes only the named progress property under the explicit fairness and environmental restrictions. All bounds and constants remain part of the claim.</p><p>Narrative traces in the lessons are pedagogical witnesses written by hand. They need not be identical to TLC’s chosen trace. The batch script retains actual console logs in its output folder for inspection and reproduction.</p><h2>Reproduce</h2>'+code('python scripts/verify_models.py --jar "PATH_TO/tla2tools.jar" --output "PATH_TO/check-results"')+'<p>Use the official release JAR and an existing compatible Java runtime. A broken invariant must be reported by name; a parser failure, timeout or TypeOK violation does not satisfy the expected-failure test. The script also records source hashes.</p><p>When editing the course, run <code>node scripts/build-course.mjs</code> to regenerate the HTML and model files from curriculum.json, recheck changed models, and rebuild with an updated verification record. Do not claim an old result for a changed source.</p></section></main></body></html>');
write('verification.html',read('verification.html').replace('<h2>Interpreting the result</h2>',()=>advancedReport(advancedLessons)+'<h2>Interpreting the result</h2>'));
console.log(JSON.stringify({lessons:lessons.length+advancedLessons.length,checksMatchingSources:validCount+advancedCount,htmlBytes:Buffer.byteLength(html)},null,2));

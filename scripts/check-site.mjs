import fs from 'node:fs';
import path from 'node:path';
import assert from 'node:assert/strict';
import crypto from 'node:crypto';
import vm from 'node:vm';
import {fileURLToPath} from 'node:url';
import {loadAdvanced} from './advanced-course.mjs';
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const read=p=>fs.readFileSync(path.join(root,p),'utf8');
const html=read('project-proposal.html');
const {lessons}=JSON.parse(read('curriculum.json'));
const {lessons:theoryLessons}=JSON.parse(read('theory.json'));
const evidence=JSON.parse(read('verification-results.json'));
const advanced=loadAdvanced(root);
assert.equal(advanced.length,8);
assert(advanced.every(l=>l.verified),'Advanced lesson verification is stale or incomplete');
const hash=p=>crypto.createHash('sha256').update(fs.readFileSync(path.join(root,p))).digest('hex').toUpperCase();
assert.equal(lessons.length,10);
assert.equal((html.match(/<button\b[^>]*role="tab"/g)||[]).length,2);
assert.equal((html.match(/<article\b[^>]*data-project=/g)||[]).length,18);
assert(html.includes('lesson-11-agent-orchestration/lesson.html'));
assert(read('verification.html').includes('id="lesson-11-verification"'));
assert.equal((html.match(/<summary>Worked answer<\/summary>/g)||[]).length,40);
assert.equal(theoryLessons.length,10);
assert.equal((html.match(/class="formal-derivation"/g)||[]).length,10);
assert.equal((html.match(/class="formal-progress"/g)||[]).length,10);
assert.equal((html.match(/class="exercise theory-exercise"/g)||[]).length,10);
assert(html.includes('id="formal-foundations"'));
assert(!html.includes('<!--THEORY_FOUNDATIONS-->'));
assert.equal((html.match(/Why this is a good beginner project:/g)||[]).length,10);
assert.equal(evidence.results.length,30);
const ids=[...html.matchAll(/\bid="([^"]+)"/g)].map(m=>m[1]);
assert.equal(new Set(ids).size,ids.length,'duplicate IDs');
for(const [,href] of html.matchAll(/\bhref="([^"]+)"/g)){
 if(/^https?:/.test(href))continue;
 if(href.startsWith('#'))assert(ids.includes(href.slice(1)),'missing anchor '+href);
 else assert(fs.existsSync(path.join(root,href.split('#')[0])),'missing local resource '+href);
}
for(const l of lessons){
 const t=theoryLessons.find(t=>t.id===l.id);
 assert(t&&t.definitions.length>=2&&t.preservation.length>=3);
 assert(t.progressSteps.length>=3&&t.exercise.length===3);
 assert.equal(l.exercises.length,3);
 assert.equal(l.goals.length,3);
 assert(l.assumptions.length>=3);
 assert(l.explain.length>=3);
 const source='models/'+l.id+'/'+l.name+'.tla';
 assert.equal(read(source),l.model);
 for(const mode of ['safe','broken','liveness']){
  const config='models/'+l.id+'/'+mode+'.cfg';
  assert.equal(read(config),l.configs[mode]);
  const r=evidence.results.find(x=>x.project===l.id&&x.mode===mode);
  assert(r?.passed,'missing successful expectation '+l.id+'/'+mode);
  assert.equal(r.modelSha256,hash(source),'stale model result '+source);
  assert.equal(r.configSha256,hash(config),'stale config result '+config);
 }
}
assert(!/<(?:img|iframe)\b|<script\b[^>]*\bsrc=|<link\b[^>]*\bhref=/i.test(html));
assert(!/\b(?:fetch|XMLHttpRequest|WebSocket|sendBeacon)\s*\(/.test(html));
assert(!/C:\\Users|\b[A-Z0-9._%+-]+@(yahoo|gmail|outlook)\.com\b|github_pat_|gho_[A-Za-z0-9]{20}|BEGIN.*PRIVATE KEY/i.test(html+read('curriculum.json')+read('verification-results.json')));
const script=html.match(/<script>([\s\S]*?)<\/script>/)?.[1];
assert(script);new vm.Script(script);
for(const id of ['tutorial-panel','projects-panel']){
 const tag=html.match(new RegExp('<div id="'+id+'"[^>]*>'))[0];
 assert(!/\bhidden\b/.test(tag),'no-JavaScript reading surface hidden');
}
console.log(JSON.stringify({foundationalLessons:10,advancedLessons:8,totalLessons:18,formalDerivations:10,proofExercises:10,coreWorkedAnswers:40,modelModules:18,configurations:66,verifiedExperiments:102,allSourceHashesMatch:true,localLinks:'valid',externalAssets:0,embeddedJavaScript:'syntax valid',noJavaScriptSections:'visible'},null,2));

const readme=read('README.md');
const lessonLinksBlock=readme.match(/<!-- LESSON_LINKS_START -->([\s\S]*?)<!-- LESSON_LINKS_END -->/)?.[1];
assert(lessonLinksBlock,'README lesson directory is missing');
const expectedLessonLinks=[
 ...lessons.map((l,i)=>({n:i+1,title:l.title,url:'project-proposal.html#lesson-'+l.id})),
 ...advanced.map(l=>({n:Number(l.id.slice(0,2)),title:l.title,url:l.url}))
];
const publishedLessonLinks=[...lessonLinksBlock.matchAll(/\| (\d+) \| \[([^\]]+)\]\((https:\/\/az9713\.github\.io\/TLA-learning-lab\/[^)]+)\) \|/g)];
assert.equal(publishedLessonLinks.length,18,'README must surface all eighteen Pages lessons');
for(const [i,l] of expectedLessonLinks.entries()){
 const row=publishedLessonLinks[i];
 assert.equal(Number(row[1]),l.n,'README lesson order');
 assert.equal(row[2],l.title,'README lesson title');
 assert.equal(row[3],'https://az9713.github.io/TLA-learning-lab/'+l.url,'README published lesson URL');
 const [file,anchor]=l.url.split('#');
 const target=read(file);
 if(anchor)assert(target.includes('id="'+anchor+'"'),'README target anchor missing');
}

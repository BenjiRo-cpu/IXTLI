import {fixture,meanings} from './s9-fixtures.mjs';
import {existsSync,readFileSync} from 'node:fs';
import {createRequire} from 'node:module';
import assert from 'node:assert/strict';
import {test} from 'node:test';
import ts from 'typescript';
import {createElement} from 'react';
import {renderToStaticMarkup} from 'react-dom/server';
const require=createRequire(import.meta.url),cache=new Map();
function moduleUrl(url){
  if(cache.has(url.href))return cache.get(url.href);
  const source=readFileSync(url,'utf8');
  const js=ts.transpileModule(source,{compilerOptions:{target:ts.ScriptTarget.ES2022,module:ts.ModuleKind.ESNext,jsx:ts.JsxEmit.ReactJSX}}).outputText;
  const resolved=js.replace(/from (["'])([^"']+)\1/g,(_,quote,spec)=>{
    const target=spec.startsWith('.')?moduleUrl(new URL(spec+(existsSync(new URL(spec+'.tsx',url))?'.tsx':'.ts'),url)):new URL('file:///'+require.resolve(spec).replaceAll('\\','/')).href;
    return `from ${quote}${target}${quote}`;
  });
  const result='data:text/javascript;base64,'+Buffer.from(resolved).toString('base64');cache.set(url.href,result);return result;
}
const {assessmentPresentation:present,watchAssessment}=await import(moduleUrl(new URL('../src/assessment.ts',import.meta.url)));
const {AssessmentResult}=await import(moduleUrl(new URL('../src/AssessmentResult.tsx',import.meta.url)));
const render=(props)=>renderToStaticMarkup(createElement(AssessmentResult,props));

test('18 codes have plain language, no numerical priority or technical identifiers',()=>{
 for(const code of Object.keys(meanings)){const {job,snapshot}=fixture(code);assert.equal(present(job,snapshot).observations.length,1,code);const html=render({job,snapshot});assert.match(html,/experimental con datos de demostración/);assert.match(html,/Fecha de la información consultada/);assert.doesNotMatch(html,/synthetic-assessment-id|SPF|DMARC|RSA|2048|[0-9]+%|todo seguro|sin riesgo/i)}
});
test('historical, expired, unsupported, unavailable and consent messages are neutral',()=>{
 const {job,snapshot}=fixture();
 for(const reason of ['NOT_RECORDED','EXPIRED','DERIVATION_UNAVAILABLE','RECORD_UNVERIFIABLE','CONSENT_UNAVAILABLE','JOB_NOT_COMPLETED']){const value={...snapshot,data:{version:'assessment-read-v1',job_id:job.id,availability:'UNAVAILABLE',reason,assessment:null}};assert.equal(present(job,value).observations.length,0);assert.doesNotMatch(present(job,value).message,/interpretar/)}
 assert.match(present(job,{...snapshot,data:{version:'assessment-read-v1',job_id:job.id,availability:'NOT_APPLICABLE',reason:'OPERATION_NOT_SUPPORTED',assessment:null}}).message,/no incluye/);
});
test('loading, disconnected and foreign snapshots never retain observations',()=>{
 const {job,snapshot}=fixture();for(const value of [null,{...snapshot,loading:true},{...snapshot,error:true},{...snapshot,jobId:'foreign'}])assert.equal(present(job,value).observations.length,0);
 for(const state of ['QUEUED','RUNNING','FAILED','BLOCKED','CANCELLED'])assert.equal(present({...job,state},snapshot).observations.length,0);
});
test('malformed, contradictory, expired and future data stay neutral',()=>{
 const mutations=[v=>v.version='future',v=>v.job_id='foreign',v=>v.reason='unknown',v=>v.extra='private-canary',v=>v.assessment.descriptor.confidence_enabled=true,v=>v.assessment.descriptor.final_validated=true,v=>v.assessment.descriptor.prepared_confidence_sha256='0'.repeat(64),v=>v.assessment.assessment.findings[0].components.technical_priority=0.9,v=>v.assessment.assessment.findings[0].code='__proto__',v=>v.assessment.assessment.asset='foreign',v=>v.assessment.assessment.findings[0].references[0].job_id='foreign',v=>v.assessment.assessment.findings[0].references[0].expires_at='invalid',v=>v.assessment.assessment.findings[0].references[0].expires_at='2000-01-01T00:00:00Z',v=>v.assessment.assessment.reference_at='2999-01-01T00:00:00Z',v=>v.assessment.assessment.state='CALCULABLE',v=>v.assessment.summary.recommendations=['fake'],v=>v.assessment.summary.pending=[],v=>v.assessment.summary.pending[0].reason='private-canary',v=>v.assessment.assessment.findings.push(structuredClone(v.assessment.assessment.findings[0]))];
 for(const mutate of mutations){const {job,snapshot}=fixture();mutate(snapshot.data);assert.equal(present(job,snapshot).observations.length,0);assert.doesNotMatch(render({job,snapshot}),/private-canary|foreign|0\.9/)}
 for(const data of [null,[],{},'private-canary',0]){const {job,snapshot}=fixture();assert.equal(present(job,{...snapshot,data}).observations.length,0)}
});
test('technical view retains references and explains null instead of zero',()=>{const {job,snapshot}=fixture();const html=render({job,snapshot,technical:true});assert.match(html,/No calculado/);assert.match(html,/synthetic-assessment-id/);assert.match(html,/reference_at/);assert.match(html,/no equivale a cero/)});
test('expiry boundary and JSON key ordering are handled',()=>{const now=Date.now(),{job,snapshot}=fixture(undefined,now);assert.match(present(job,snapshot,now+86400000).message,/conservación/);snapshot.data.assessment.summary.pending[0].components=Object.fromEntries(Object.entries(snapshot.data.assessment.summary.pending[0].components).reverse());assert.equal(present(job,snapshot,now).observations.length,1)});
test('guided resource and ordinal must match its plan',()=>{const {job,snapshot}=fixture('IDENTITY_REPORTED_EXPOSURE');job.operation='guided_review';const p=snapshot.data.assessment;p.assessment.operation='guided_review';for(const f of [p.assessment.findings[0],p.summary.pending[0]]){f.references[0].kind='GUIDED';f.references[0].ordinal=0}assert.equal(present(job,snapshot).observations.length,1);p.assessment.findings[0].references[0].ordinal=1;assert.equal(present(job,snapshot).observations.length,0)});
test('aborted request cannot deliver after the selection changes',async()=>{const {job,snapshot}=fixture();let finish,signal;const delivered=[];const stop=watchAssessment(job,v=>delivered.push(v),async(_,options)=>{signal=options.signal;return new Promise(resolve=>finish=resolve)});stop();assert.equal(signal.aborted,true);finish({ok:true,json:async()=>snapshot.data});await new Promise(resolve=>setImmediate(resolve));assert.equal(delivered.length,1)});
test('identical polls announce once; failure clears data and expiry needs no worker',async()=>{
 const now=Date.now(),{job,snapshot}=fixture(undefined,now),delivered=[],scheduled=new Map();let sequence=0,failed=false,clock=now;
 const timers={set:(fn,delay)=>{const id=++sequence;scheduled.set(id,{fn,delay});return id},clear:id=>scheduled.delete(id)};
 const stop=watchAssessment(job,v=>delivered.push(v),async()=>{if(failed)throw Error('private-canary');return{ok:true,json:async()=>snapshot.data}},()=>clock,timers);
 await new Promise(resolve=>setImmediate(resolve));assert.equal(delivered.length,2);const tick=[...scheduled.values()].find(v=>v.delay===2000);scheduled.clear();tick.fn();await new Promise(resolve=>setImmediate(resolve));assert.equal(delivered.length,2);const expiry=[...scheduled.values()].find(v=>v.delay>2000);clock=now+86400000;expiry.fn();assert.equal(delivered.at(-1).data.reason,'EXPIRED');failed=true;scheduled.clear();tick.fn();await new Promise(resolve=>setImmediate(resolve));assert.equal(delivered.at(-1).error,true);assert.equal(delivered.at(-1).data,null);stop();assert.equal(scheduled.size,0);
});

test('terminal failures do not promise a future completion',()=>{const {job,snapshot}=fixture();for(const state of ['FAILED','BLOCKED','CANCELLED']){assert.match(present({...job,state},snapshot).message,/no terminó/);assert.doesNotMatch(present({...job,state},snapshot).message,/cuando termine/)}const bad=structuredClone(snapshot);bad.data.assessment.assessment.findings[0].references[0].observed_at='2026-02-31T00:00:00Z';assert.equal(present(job,bad).observations.length,0)});
test('thirty-day expiry is not shortened by the browser timer limit',async()=>{let clock=Date.now();const {job,snapshot}=fixture(undefined,clock),delivered=[],scheduled=new Map();let sequence=0;const deadline=clock+30*86400000;for(const f of [snapshot.data.assessment.assessment.findings[0],snapshot.data.assessment.summary.pending[0]])f.references[0].expires_at=new Date(deadline).toISOString();const timers={set:(fn,delay)=>{const id=++sequence;scheduled.set(id,{fn,delay});return id},clear:id=>scheduled.delete(id)};const stop=watchAssessment(job,v=>delivered.push(v),async()=>({ok:true,json:async()=>snapshot.data}),()=>clock,timers);await new Promise(resolve=>setImmediate(resolve));const expiry=[...scheduled.values()].find(v=>v.delay===2147483647);assert.ok(expiry);clock+=2147483647;expiry.fn();assert.equal(delivered.length,2);assert.ok([...scheduled.values()].some(v=>v.delay===deadline-clock));stop()});
test('request timeout aborts a hung response and clears its result',async()=>{const {job}=fixture(),delivered=[],scheduled=new Map();let sequence=0;const timers={set:(fn,delay)=>{const id=++sequence;scheduled.set(id,{fn,delay});return id},clear:id=>scheduled.delete(id)};const stop=watchAssessment(job,v=>delivered.push(v),async(_,options)=>new Promise((_,reject)=>options.signal.addEventListener('abort',()=>reject(Error('timeout')))),Date.now,timers);[...scheduled.values()].find(v=>v.delay===8000).fn();await new Promise(resolve=>setImmediate(resolve));assert.equal(delivered.at(-1).error,true);assert.equal(delivered.at(-1).data,null);stop();assert.equal(scheduled.size,0)});

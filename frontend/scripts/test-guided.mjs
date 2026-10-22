import {guidedFixture,plans} from './s8-fixtures.mjs';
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
const {FriendlyResult,TechnicalView}=await import(moduleUrl(new URL('../src/Results.tsx',import.meta.url)));
const g=await import(moduleUrl(new URL('../src/guided.ts',import.meta.url)));
const {ReviewIntent}=await import(moduleUrl(new URL('../src/review-request.ts',import.meta.url)));
const render=(Component,props)=>renderToStaticMarkup(createElement(Component,props));

test('five resources and three conclusions remain traceable without technical identifiers',()=>{
  for(const asset of Object.keys(plans))for(const status of ['FOUND','NO_SIGNAL','UNKNOWN']){
    const {job,snapshot}=guidedFixture(asset,status);
    assert.equal(g.guidedResult(job,snapshot).status,status);
    const html=render(FriendlyResult,{job,workflow:snapshot});
    assert.match(html,/Lo que se revisó/);assert.match(html,/decisiones.*simuladas/);
    assert.doesNotMatch(html,/synthetic-guided-id|scripted-context-v1|micro-USD|total_max_attempts|FOUND|NO_SIGNAL|SPF|RSA/);
    assert.match(html,status==='FOUND'?/Hay aspectos por revisar/:status==='NO_SIGNAL'?/Sin señales para revisar en estos datos/:/información suficiente para concluir/);
  }
});
test('historical v1 is explained without inventing simulated inference',()=>{
  const {job,snapshot}=guidedFixture('demo.example.test','NO_SIGNAL',1);
  assert.equal(g.guidedResult(job,snapshot).legacy,true);
  assert.match(render(FriendlyResult,{job,workflow:snapshot}),/versión anterior que no utilizaba inferencia/);
});
test('missing, malformed and expired results do not become favorable conclusions',()=>{
  for(const value of [null,'{','[]','null','{}']){
    const {job,snapshot}=guidedFixture('demo.example.test','NO_SIGNAL');job.result=value;
    assert.equal(g.guidedResult(job,snapshot),null);
    assert.doesNotMatch(render(FriendlyResult,{job,workflow:snapshot}),/Sin señales para revisar en estos datos/);
  }
  const f=guidedFixture();f.snapshot.data.steps[0].expires_at=0;
  assert.equal(g.guidedResult(f.job,f.snapshot),null);
});
test('root asset, status, version, inference and references must match evidence',()=>{
  for(const mutate of [r=>r.asset='foreign.test',r=>r.status='NO_SIGNAL',r=>r.version='unknown',r=>r.inference='real',r=>r.steps[0].reference='foreign:0',r=>r.steps[0].status='NO_SIGNAL',r=>r.steps.reverse(),r=>r.current_posture='SAFE',r=>r.synthetic=false]){
    const f=guidedFixture();const root=JSON.parse(f.job.result);mutate(root);f.job.result=JSON.stringify(root);
    assert.equal(g.guidedResult(f.job,f.snapshot),null);
  }
});
test('malformed details, foreign steps, duplicates and wrong jobs are neutral',()=>{
  for(const mutate of [s=>s.jobId='other',s=>s.data.job_id='other',s=>s.data.plan='["shell"]',s=>s.data.steps.pop(),s=>s.data.steps[0].run_id='other',s=>s.data.steps[1].ordinal=0,s=>s.data.steps[0].operation='shell',s=>s.data.steps[0].result='{}',s=>s.data.steps[0].state='RUNNING',s=>s.data.phase='RUNNING']){
    const f=guidedFixture();mutate(f.snapshot);assert.equal(g.guidedResult(f.job,f.snapshot),null);
  }
});
test('loading and disconnected snapshots suppress stale conclusions',()=>{
  for(const change of [{loading:true},{error:true}, {data:null}]){
    const f=guidedFixture('demo.example.test','NO_SIGNAL');Object.assign(f.snapshot,change);
    assert.equal(g.guidedResult(f.job,f.snapshot),null);
    assert.doesNotMatch(render(FriendlyResult,{job:f.job,workflow:f.snapshot}),/Sin señales para revisar en estos datos/);
  }
});
test('progress is counted from actual completed rows, never a percentage',()=>{
  const f=guidedFixture();f.job.state='RUNNING';f.snapshot.data.phase='EXECUTE';
  f.snapshot.data.steps[1].state='RUNNING';f.snapshot.data.steps[2].state='PLANNED';f.snapshot.data.steps[3].state='PLANNED';
  assert.equal(g.workflowProgress(f.job,f.snapshot).completed,1);
  const html=render(FriendlyResult,{job:f.job,workflow:f.snapshot});assert.match(html,/1 de 4 comprobaciones terminadas/);assert.doesNotMatch(html,/25%|Hay aspectos por revisar/);
});
test('terminal failures, denied and cancelled runs have no final conclusion',()=>{
  for(const state of ['FAILED','BLOCKED','CANCELLED']){
    const f=guidedFixture('demo.example.test','NO_SIGNAL');f.job.state=state;f.snapshot.data.reason='PERMISSION';
    const html=render(FriendlyResult,{job:f.job,workflow:f.snapshot});
    assert.match(html,/no se muestra una conclusión/);assert.doesNotMatch(html,/Sin señales para revisar en estos datos/);
  }
  assert.match(g.stopExplanation('secret-private-canary'),/No se pudo continuar/);
  assert.doesNotMatch(g.stopExplanation('secret-private-canary'),/canary/);
});
test('technical view alone preserves steps and simulated budget explanation as escaped text',()=>{
  const f=guidedFixture();f.snapshot.data.untrusted='<script>private-canary</script>';
  const html=render(TechnicalView,{job:f.job,workflow:f.snapshot,events:[],health:null,requestDetail:''});
  assert.match(html,/synthetic-guided-id/);assert.match(html,/No son cargos de AWS/);assert.match(html,/&lt;script&gt;/);assert.doesNotMatch(html,/<script>/);
});
test('only the advertised closed synthetic workflow can be selected',()=>{
  const workflow={operation:'guided_review',version:'guided-synthetic-v2',inference:'scripted-context-v1',mode:'PASSIVE_PROD',synthetic_only:true,real_provider_enabled:false};
  assert.ok(g.availableWorkflow({workflows:[workflow]}));
  for(const change of [{real_provider_enabled:true},{mode:'LAB_VERIFY'},{version:'unknown'},{inference:'bedrock'},{synthetic_only:false}])assert.equal(g.availableWorkflow({workflows:[{...workflow,...change}]}),undefined);
  assert.equal(g.availableWorkflow(null),undefined);assert.equal(g.availableWorkflow({workflows:'invalid'}),undefined);
});
test('retry identity reuses consent and key until intent changes or is invalidated',()=>{
  let count=0;const intents=new ReviewIntent(()=>`synthetic-key-${++count}`);
  const first=intents.prepare('same-scope');first.authorization='synthetic-authorization';
  assert.equal(intents.prepare('same-scope'),first);assert.equal(count,1);
  assert.equal(intents.prepare('same-scope').authorization,'synthetic-authorization');
  const changed=intents.prepare('different-scope');assert.notEqual(changed.key,first.key);assert.equal(changed.authorization,undefined);
  intents.invalidate();assert.notEqual(intents.prepare('different-scope').key,changed.key);
});

test('guided disclosures retain evidence dates without duplicating execution headings',()=>{
  const f=guidedFixture();const html=render(FriendlyResult,{job:f.job,workflow:f.snapshot});
  assert.equal((html.match(/Inicio de la evaluación/g)||[]).length,1);
  assert.equal((html.match(/Explicación del resultado/g)||[]).length,4);
  assert.equal((html.match(/Exportación del ejemplo/g)||[]).length,4);
  assert.doesNotMatch(html,/<h2>Configuración del correo/);
});

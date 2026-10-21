import {exposure} from './s7-fixtures.mjs';
import {readFileSync} from 'node:fs';
import assert from 'node:assert/strict';
import {test} from 'node:test';
import ts from 'typescript';
// Compile the pure presentation module in memory. No new dependencies or artifacts.
const source=readFileSync(new URL('../src/presentation.ts',import.meta.url),'utf8');
const js=ts.transpileModule(source,{compilerOptions:{target:ts.ScriptTarget.ES2022,module:ts.ModuleKind.ESNext}}).outputText;
const p=await import('data:text/javascript;base64,'+Buffer.from(js).toString('base64'));
const job=(result,state='COMPLETED')=>({id:'test',state,created_at:0,result});
const envelope=(status,extra={})=>JSON.stringify({asset:'demo.example.test',adapter_result:{status,reason:'CORROBORATED',...extra}});
test('execution completion and conclusion remain independent',()=>{
  assert.equal(p.stateName('COMPLETED'),'Finalizada');
  assert.equal(p.resultSummary(job(envelope('FOUND'))),'Hay aspectos por revisar');
  assert.match(p.resultSummary(job(envelope('NO_SIGNAL'))),/en estos datos/);
  assert.match(p.resultSummary(job(envelope('UNKNOWN'))),/información suficiente/);
});
test('all execution states, unknown states and object prototype names are neutral',()=>{
  for(const s of ['QUEUED','RUNNING','COMPLETED','FAILED','CANCELLED','BLOCKED'])assert.notEqual(p.stateName(s),'Estado no reconocido');
  assert.equal(p.stateName('toString'),'Estado no reconocido');
  assert.equal(p.conclusion('SAFE'),'No hay información suficiente para concluir');
});
test('malformed, absent, legacy and unknown results never become favorable conclusions',()=>{
  for(const raw of ['{','null','[]','42',envelope('SAFE'),envelope('FOUND',{details:{kind:'email_posture',checks:[null]}})]){
    assert.equal(p.readResult(raw).kind,'invalid');assert.match(p.resultSummary(job(raw)),/No podemos interpretar/);
  }
  assert.match(p.resultSummary(job(null)),/ya no está disponible/);
  assert.match(p.resultSummary(job(JSON.stringify({finding:'<script>fake safe</script>'}))),/registro de ejemplo anterior/);
  assert.equal(p.readResult(envelope('UNKNOWN',{details:{kind:'email_posture',checks:[]}})).kind,'available');
});
test('four capabilities and all supplied reason codes have explanations',()=>{
  for(const op of ['asset_discovery','certificate_evidence','email_posture','indexed_services'])assert.notEqual(p.capabilityName(op),'Otra revisión');
  const contract=readFileSync(new URL('../../backend/src/ixtli/passive_contracts.py',import.meta.url),'utf8');
  const reasons=contract.match(/Reason = Literal\[([\s\S]*?)\]/)[1].match(/'([^']+)'/g).map(s=>s.slice(1,-1));
  for(const reason of reasons)assert.doesNotMatch(p.reasonDescription(reason),/No contamos con una explicación/);
  for(const reason of ['CORROBORATED','NO_CORROBORATION','STALE_OR_CONFLICT','HISTORICAL_EXPIRY','NO_HISTORICAL_SIGNAL','INCOMPLETE','OBSERVED_SIGNAL','NO_SUPPORTED_SIGNAL'])assert.doesNotMatch(p.reasonDescription(reason),/No contamos/);
});
test('historical and mail explanations do not claim current verification',()=>{
  assert.match(p.reasonDescription('HISTORICAL_EXPIRY'),/No confirma/);
  assert.doesNotMatch(p.reasonDescription('PERMISSIVE_SPF'),/permite cualquier remitente/);
  assert.match(p.coverageName('COMPLETE'),/no cubren todo/);
  assert.match(p.reasonDescription('MISSING_SELECTOR'),/Falta información/);
});
test('dates tolerate missing and invalid values and format seconds and ISO consistently',()=>{
  for(const date of [null,undefined,'',NaN,Infinity,'no date'])assert.equal(p.formatDate(date),'Fecha no disponible');
  assert.equal(p.formatDate(0),p.formatDate('1970-01-01T00:00:00Z'));
});
test('known errors have recovery, unknown errors never expose raw internals',()=>{
  assert.match(p.errorDescription(new p.RequestError(409,'Trabajo ausente o ya finalizado'),'cancel'),/Mis evaluaciones/);
  assert.match(p.errorDescription(new p.RequestError(403,'Falta autorización explícita'),'start'),/consentimiento/);
  assert.doesNotMatch(p.errorDescription(new Error('internal stack secret'),'start'),/secret|stack/);
});
test('historial translates events and keeps original identifiers out of ordinary copy',()=>{
  const e={kind:'APPROVED',message:'Aprobación sintética abc-uuid',id:1,created_at:0};
  assert.equal(p.eventDescription(e).title,'Autorización registrada');
  assert.doesNotMatch(p.eventDescription(e).description,/uuid/);
  assert.equal(p.eventDescription({...e,kind:'CLAIMED'}).title,'Revisión iniciada');
  assert.equal(p.eventDescription({...e,kind:'NEW_EVENT'}).title,'Actividad registrada');
});


test('S7 metadata supports all conclusions with separate observation and cutoff dates',()=>{
  for(const kind of ['identity_exposure','repository_signals'])for(const status of ['FOUND','NO_SIGNAL','UNKNOWN']){
    const data=exposure(kind,status), parsed=p.readResult(JSON.stringify(data));
    assert.equal(parsed.kind,'available');assert.equal(parsed.adapter.status,status);
    assert.notEqual(data.observed_at,data.adapter_result.observation_dates[0]);
    assert.notEqual(p.capabilityName(kind),'Otra revisión');
  }
});
test('S7 malformed metadata, contradictory negatives and unknown versions stay neutral',()=>{
  for(const kind of ['identity_exposure','repository_signals'])for(const mutate of [
    d=>d.adapter_result.details=null,
    d=>d.adapter_result.details.observations=[null],
    d=>d.adapter_result.details.scope='ALL_RESOURCES',
    d=>d.adapter_result.details.parser_version='unknown',
    d=>d.adapter_result.observation_count=0,
    d=>d.adapter_result.observation_dates=[],
    d=>d.as_of='invalid',
    d=>d.adapter_result.details.observations[0].observed_at='2027-01-01T00:00:00Z',
    d=>d.adapter_result.status='NO_SIGNAL',
    d=>d.adapter_result.details.coverage='UNAVAILABLE',
  ]){
    const data=exposure(kind);mutate(data);assert.equal(p.readResult(JSON.stringify(data)).kind,'invalid');
  }
  const data=exposure('repository_signals');data.adapter_result.details.observations[0].match_hmac='raw-secret';assert.equal(p.readResult(JSON.stringify(data)).kind,'invalid');
});

test('picker labels distinguish scenarios at the same timestamp without identifiers',()=>{
  const labels=['positive','negative','ambiguous'].map(scenario=>p.evaluationLabel({id:'private-id',asset:'identity:synthetic/persona-01',operation:'identity_exposure',created_at:0,scenario}));
  assert.equal(new Set(labels).size,3);assert.ok(labels.every(label=>!label.includes('private-id')&&!label.includes('identity:')));
});

test('repository negative documentation markers differ from uncertain assignments',()=>{
  const d=exposure('repository_signals','NO_SIGNAL');
  assert.equal(p.readResult(JSON.stringify(d)).kind,'available');
  assert.match(p.metadataExplanation('repository_signals',d.adapter_result.details.observations[0]),/marcador de ejemplo/);
  d.adapter_result.details.observations[0].context='UNKNOWN';
  assert.equal(p.readResult(JSON.stringify(d)).kind,'invalid');
});

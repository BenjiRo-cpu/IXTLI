import {exposure} from './s7-fixtures.mjs';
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
const {FriendlyResult,FriendlyHistory,TechnicalView}=await import(moduleUrl(new URL('../src/Results.tsx',import.meta.url)));
const {JobRow}=await import(moduleUrl(new URL('../src/JobRow.tsx',import.meta.url)));
const {MorphingIcon}=await import(moduleUrl(new URL('../src/MorphingIcon.tsx',import.meta.url)));
const job=(result,state='COMPLETED')=>({id:'private-id',asset:'demo.example.test',operation:'email_posture',state,result,created_at:0});
const render=(Component,props)=>renderToStaticMarkup(createElement(Component,props));

test('morphing controls have a static decorative SVG without requiring browser globals',()=>{
  for(const icon of ['chevronDown','chevronUp','information','close']){
    const html=render(MorphingIcon,{icon});
    assert.match(html,/aria-hidden="true"/);assert.match(html,/focusable="false"/);
    assert.match(html,/<path[^>]+d="[^"]+"/);assert.match(html,/viewBox="0 0 24 24"/);
    assert.doesNotMatch(html,/<title|role="img"/);
  }
});
test('open and closed morphing controls render distinct states at the same dimensions',()=>{
  for(const [from,to] of [['chevronDown','chevronUp'],['information','close']]){
    const a=render(MorphingIcon,{icon:from}),b=render(MorphingIcon,{icon:to});
    assert.notEqual(a.match(/ d="([^"]+)"/)[1],b.match(/ d="([^"]+)"/)[1]);
    assert.equal(a.match(/viewBox="[^"]+"/)[0],b.match(/viewBox="[^"]+"/)[0]);
  }
});
const mail=status=>JSON.stringify({asset:'demo.example.test',source:'owned-mail-export-v1',observed_at:'2026-10-12T18:00:00Z',adapter_result:{status,reason:'OBSERVED_SIGNAL',details:{kind:'email_posture',coverage:'COMPLETE',parser_version:'internal-parser',checks:[{kind:'SPF',status,reason:'PERMISSIVE_SPF',policy:'+',key_type:'rsa',reported_key_bits:2048,observed_at:'2026-01-01T00:00:00Z'}]}}});
test('ordinary results explain mail without raw identifiers, siglas or policy values',()=>{
  const html=render(FriendlyResult,{job:job(mail('FOUND'))});
  assert.match(html,/Reglas de envío/);assert.match(html,/Hay aspectos por revisar/);assert.match(html,/no permiten confirmar/);
  assert.doesNotMatch(html,/private-id|owned-mail|internal-parser|SPF|rsa|2048|Política observada/);
});
test('missing, invalid and legacy data render recovery rather than crash or false success',()=>{
  for(const result of [null,'{','null','[]',JSON.stringify({finding:'safe'})]){
    const html=render(FriendlyResult,{job:job(result)});assert.match(html,/no está disponible|No podemos interpretar|registro de ejemplo anterior/);assert.doesNotMatch(html,/Todo seguro/);
  }
});
test('negative and unknown conclusions remain qualified',()=>{
  assert.match(render(FriendlyResult,{job:job(mail('NO_SIGNAL'))}),/en estos datos/);
  assert.match(render(FriendlyResult,{job:job(mail('UNKNOWN'))}),/información suficiente/);
});
test('all four capabilities render and old results retain their original meaning',()=>{
  for(const operation of ['asset_discovery','certificate_evidence','email_posture','indexed_services']){
    const html=render(FriendlyResult,{job:{...job(JSON.stringify({adapter_result:{status:'UNKNOWN',reason:'STALE_OR_CONFLICT'}})),operation}});assert.match(html,/antigua|no coincide/);
  }
});
test('technical data is retained as escaped text, never interpreted as HTML',()=>{
  const result=JSON.stringify({finding:'<script>alert(1)</script>'});
  const html=render(TechnicalView,{job:job(result),events:[],health:null,requestDetail:''});
  assert.match(html,/private-id/);assert.match(html,/&lt;script&gt;/);assert.doesNotMatch(html,/<script>/);
});
test('ordinary historial removes raw codes and identifiers and explains empty state',()=>{
  const html=render(FriendlyHistory,{events:[{id:1,created_at:0,kind:'CLAIMED',message:'Worker claimed secret-uuid'}]});
  assert.match(html,/Revisión iniciada/);assert.doesNotMatch(html,/CLAIMED|Worker|secret-uuid/);
  assert.match(render(FriendlyHistory,{events:[]}),/Aún no hay actividad/);
});
test('cancel is offered only while queued or running; execution states are Spanish',()=>{
  for(const state of ['QUEUED','RUNNING','COMPLETED','FAILED','CANCELLED']){
    const html=render(JobRow,{job:job(null,state),seen:new Set(),onCancel:()=>{},onResults:()=>{}});
    assert.equal(html.includes('Cancelar evaluación'),['QUEUED','RUNNING'].includes(state));
    assert.doesNotMatch(html,/>COMPLETED<|>QUEUED<|>FAILED<|private-id/);
  }
});


test('identity and repository summaries explain metadata without technical IDs or fingerprints',()=>{
  for(const operation of ['identity_exposure','repository_signals'])for(const status of ['FOUND','NO_SIGNAL','UNKNOWN']){
    const data=exposure(operation,status), sample={...job(JSON.stringify(data)),asset:data.asset,operation};
    const html=render(FriendlyResult,{job:sample});
    assert.match(html,/Información considerada hasta/);assert.match(html,/Información registrada/);
    assert.match(html,/no permiten confirmar/);
    assert.doesNotMatch(html,/private-id|source_record_id|file-synthetic|identity:|repo:|match_hmac|aaaaaaaa|PASSWORD_METADATA|SYNTHETIC_CREDENTIAL|OPERATIONAL_EXAMPLE/);
    assert.match(render(TechnicalView,{job:sample,events:[],health:null,requestDetail:''}),/source_record_id/);
  }
});

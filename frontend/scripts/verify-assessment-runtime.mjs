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
const {assessmentPresentation}=await import(moduleUrl(new URL('../src/assessment.ts',import.meta.url)));
const {AssessmentResult}=await import(moduleUrl(new URL('../src/AssessmentResult.tsx',import.meta.url)));
const rows=JSON.parse(readFileSync(process.argv[2],'utf8'));assert.equal(rows.length,33);
let observations=0;
for(const {job,snapshot} of rows){
 const result=assessmentPresentation(job,snapshot);assert.ok(result.observations.length,job.operation+': '+result.message);observations+=result.observations.length;
 const html=renderToStaticMarkup(createElement(AssessmentResult,{job,snapshot}));assert.match(html,/experimental/);assert.doesNotMatch(html,/dedup_hmac|PASSIVE_PROD|CONFIDENCE_UNAVAILABLE|owned-|[0-9]+%/);
}
console.log(JSON.stringify({actual_api_assessments_rendered:rows.length,observations,no_numeric_priorities:true}));

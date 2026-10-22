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


const cases=JSON.parse(readFileSync(process.argv[2],'utf8'));assert.equal(cases.length,15);
for(const row of cases){
  const result=g.guidedResult(row.job,row.snapshot);assert.ok(result,`${row.job.asset}: evidence projection rejected`);assert.equal(result.status,row.expected);
  const html=render(FriendlyResult,{job:row.job,workflow:row.snapshot});
  assert.match(html,/Lo que se revisó/);assert.doesNotMatch(html,/dedup_hmac|scripted-context-v1|PASSIVE_PROD|owned-|IXTLI_SYNTHETIC_KEY_/);
  const legacy=structuredClone(row);const root=JSON.parse(legacy.job.result);root.version='guided-synthetic-v1';root.inference='disabled';legacy.job.result=JSON.stringify(root);legacy.snapshot.data.version=root.version;
  assert.equal(g.guidedResult(legacy.job,legacy.snapshot).legacy,true);
}
console.log('PASS: all 15 actual API/worker results render their expected guided conclusions; 15 derived legacy fixtures remain interpretable');

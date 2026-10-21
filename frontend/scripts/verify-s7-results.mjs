// Integration bridge: validates real API results supplied on stdin, not handwritten UI fixtures.
import {readFileSync} from 'node:fs';
import assert from 'node:assert/strict';
import ts from 'typescript';
const source=readFileSync(new URL('../src/presentation.ts',import.meta.url),'utf8');
const js=ts.transpileModule(source,{compilerOptions:{target:ts.ScriptTarget.ES2022,module:ts.ModuleKind.ESNext}}).outputText;
const {readResult}=await import('data:text/javascript;base64,'+Buffer.from(js).toString('base64'));
const jobs=JSON.parse(readFileSync(0,'utf8').replace(/^\uFEFF/,''));
const checked=new Set();
for(const job of jobs){
  if(!['positive','negative','ambiguous'].includes(job.scenario))continue;
  const parsed=readResult(job.result);
  assert.equal(parsed.kind,'available',`${job.operation}/${job.scenario}: unrecognized presentation`);
  assert.equal(parsed.adapter.status,{positive:'FOUND',negative:'NO_SIGNAL',ambiguous:'UNKNOWN'}[job.scenario]);
  checked.add(`${job.operation}/${job.scenario}`);
}
assert.equal(checked.size,18,'Require all six capabilities and three scenarios');
console.log('PASS: all 18 API/worker results retain their conclusions in frontend presentation');

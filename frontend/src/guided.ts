/** Read-only presentation checks. Permissions always belong to the server. */
import {asRecord,knownStatus,readResult,text,type Health,type Job,type RecordValue} from './presentation';

export type WorkflowSnapshot={jobId:string;data:unknown;loading:boolean;error:boolean};
const operations:Record<string,string>={asset_discovery:'asset_correlation',certificate_evidence:'certificates_ct',email_posture:'email_posture',indexed_services:'indexed_services',identity_exposure:'identity_exposure',repository_signals:'repository_signals'};
export function availableWorkflow(health:Health|null){
  return Array.isArray(health?.workflows)?health.workflows.find(value=>{const w=asRecord(value);return w?.operation==='guided_review'&&w.version==='guided-synthetic-v2'&&w.inference==='scripted-context-v1'&&w.mode==='PASSIVE_PROD'&&w.synthetic_only===true&&w.real_provider_enabled===false}):undefined;
}
const parse=(value:unknown):unknown=>{if(typeof value!=='string')return null;try{return JSON.parse(value)}catch{return null}};
export function workflowProgress(job:Job,snapshot?:WorkflowSnapshot|null){
  if(!snapshot||snapshot.jobId!==job.id||snapshot.loading||snapshot.error)return null;
  const detail=asRecord(snapshot.data),plan=parse(detail?.plan);
  if(!detail||detail.job_id!==job.id||!['guided-synthetic-v1','guided-synthetic-v2'].includes(text(detail.version))||!Array.isArray(plan)||plan.length<1||plan.length>4||new Set(plan).size!==plan.length||plan.some(op=>typeof op!=='string'||!Object.hasOwn(operations,op))||!Array.isArray(detail.steps)||detail.steps.length!==plan.length)return null;
  const rows:RecordValue[]=[];
  for(const [ordinal,value] of detail.steps.entries()){
    const row=asRecord(value);
    if(!row||row.run_id!==job.id||row.ordinal!==ordinal||row.operation!==plan[ordinal]||!['PLANNED','RUNNING','COMPLETED','FAILED','BLOCKED','CANCELLED'].includes(text(row.state)))return null;
    rows.push(row);
  }
  return {detail,rows,total:plan.length,completed:rows.filter(row=>row.state==='COMPLETED').length};
}
export function guidedResult(job:Job,snapshot?:WorkflowSnapshot|null,now=Date.now()/1000){
  const progress=workflowProgress(job,snapshot),root=asRecord(parse(job.result));
  if(!progress||!root||job.state!=='COMPLETED'||progress.detail.phase!=='FINALIZE'||progress.completed!==progress.total||root.synthetic!==true||root.workflow!=='guided_review'||root.version!==progress.detail.version||root.asset!==job.asset||root.current_posture!=='UNKNOWN'||job.mode!=='PASSIVE_PROD'||!knownStatus(root.status)||!Array.isArray(root.steps)||root.steps.length!==progress.total)return null;
  if(root.inference!==(root.version==='guided-synthetic-v1'?'disabled':'scripted-context-v1'))return null;
  const steps:{job:Job;status:string;observedAt:unknown;asOf:unknown}[]=[];
  for(const [ordinal,row] of progress.rows.entries()){
    const ref=asRecord(root.steps[ordinal]),parsed=readResult(typeof row.result==='string'?row.result:null),envelope=parsed.envelope,adapter=parsed.adapter;
    if(!ref||ref.reference!==`${job.id}:${ordinal}`||ref.operation!==row.operation||!knownStatus(ref.status)||parsed.kind!=='available'||!envelope||!adapter||envelope.synthetic!==true||envelope.asset!==job.asset||envelope.mode!==job.mode||adapter.capability!==operations[text(row.operation)]||adapter.status!==ref.status||adapter.current_posture!=='UNKNOWN'||typeof row.expires_at!=='number'||!Number.isFinite(row.expires_at)||row.expires_at<=now||envelope.expires_at!==row.expires_at||typeof envelope.observed_at!=='string'||!Number.isFinite(Date.parse(envelope.observed_at)))return null;
    steps.push({job:{...job,operation:text(row.operation),result:row.result as string},status:text(ref.status),observedAt:envelope.observed_at,asOf:envelope.as_of});
  }
  const statuses=new Set(steps.map(step=>step.status)),status=statuses.has('FOUND')?'FOUND':statuses.size===1&&statuses.has('NO_SIGNAL')?'NO_SIGNAL':'UNKNOWN';
  return root.status===status?{status,steps,legacy:root.version==='guided-synthetic-v1'}:null;
}
export function stopExplanation(reason:unknown){
  const reasons:Record<string,string>={OPERATOR:'Se canceló a petición de quien la inició.',PERMISSION:'La autorización dejó de ser válida. Prepara una nueva revisión y vuelve a dar tu consentimiento.',TIME_LIMIT_OR_CLOCK:'No se pudo terminar dentro del tiempo disponible.',BUDGET_OR_RESERVATION:'Se alcanzó un límite de comprobaciones de esta demostración.',INFERENCE_BUDGET_OR_CONTRACT:'No se pudo continuar dentro de los límites y condiciones de la demostración.',INFERENCE_RESPONSE:'No se pudo interpretar una propuesta de la simulación.',INFERENCE_CONTEXT:'La información cambió mientras se preparaba el siguiente paso.',EVIDENCE_CONTRACT:'La información necesaria no estaba disponible o no pudo comprobarse.',COLLECTOR_CONTRACT:'No se pudo obtener información válida para continuar.',CONTRACT:'Las condiciones de esta revisión ya no corresponden a la versión disponible.',RECOVERY_LIMIT:'Se agotaron los intentos disponibles para recuperar esta revisión.'};
  return Object.hasOwn(reasons,text(reason))?reasons[text(reason)]:'No se pudo continuar con la información disponible. Puedes consultar el registro en Vista técnica.';
}

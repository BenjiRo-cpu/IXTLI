/** Presentation boundary only. Backend verifies seals and permissions. */
import {asRecord, type Job} from './presentation';
export type AssessmentSnapshot={jobId:string;data:unknown;loading:boolean;error:boolean};
const codes:Record<string,[string,string,string,string,string,string]>={
 ASSET_ASSOCIATION:['asset_discovery','asset_correlation','FOUND','INFORMATIONAL','Se encontraron relaciones en los registros','Las relaciones observadas no autorizan revisar otros recursos.'],
 ASSET_NO_CORROBORATION:['asset_discovery','asset_correlation','NO_SIGNAL','INFORMATIONAL','No se encontraron relaciones respaldadas','Esto describe únicamente los registros consultados.'],
 ASSET_UNCERTAIN:['asset_discovery','asset_correlation','UNKNOWN','UNCERTAIN','Las relaciones no se pueden confirmar','Faltan registros suficientes y coherentes para explicar esas relaciones.'],
 CT_HISTORICAL_SIGNAL:['certificate_evidence','certificates_ct','FOUND','INFORMATIONAL','Hay un registro anterior de certificado','Un registro histórico no comprueba el certificado que usa el sitio hoy.'],
 CT_NO_HISTORICAL_SIGNAL:['certificate_evidence','certificates_ct','NO_SIGNAL','INFORMATIONAL','No se encontró la señal histórica buscada','La ausencia en estos registros no confirma el certificado actual.'],
 CT_UNCERTAIN:['certificate_evidence','certificates_ct','UNKNOWN','UNCERTAIN','La información del certificado no es suficiente','Se necesitan registros completos y coherentes para explicar esta observación.'],
 MAIL_RECORD_SIGNAL:['email_posture','email_posture','FOUND','REVIEWABLE','Hay una configuración de correo por revisar','Los registros describen reglas de correo; no prueban el envío o la recepción.'],
 MAIL_NO_SUPPORTED_SIGNAL:['email_posture','email_posture','NO_SIGNAL','INFORMATIONAL','No aparece la señal buscada en el correo','Esto no confirma que todos los mensajes estén protegidos.'],
 MAIL_UNCERTAIN:['email_posture','email_posture','UNKNOWN','UNCERTAIN','No podemos concluir sobre el correo','Faltan registros completos y coherentes de su configuración.'],
 SERVICE_INDEX_SIGNAL:['indexed_services','indexed_services','FOUND','REVIEWABLE','Hay un servicio registrado por revisar','Un registro anterior no confirma que el servicio siga disponible o tenga un problema.'],
 SERVICE_NO_INDEXED_SIGNAL:['indexed_services','indexed_services','NO_SIGNAL','INFORMATIONAL','No aparece la señal buscada de servicios','La revisión no se conecta al recurso ni comprueba sus servicios actuales.'],
 SERVICE_UNCERTAIN:['indexed_services','indexed_services','UNKNOWN','UNCERTAIN','La información de servicios no permite concluir','Se necesitan registros suficientes y coherentes; no se ha comprobado el recurso actual.'],
 IDENTITY_REPORTED_EXPOSURE:['identity_exposure','identity_exposure','FOUND','REVIEWABLE','Un registro menciona exposición de datos','La mención no confirma que la identidad esté comprometida hoy.'],
 IDENTITY_NO_SUPPORTED_SIGNAL:['identity_exposure','identity_exposure','NO_SIGNAL','INFORMATIONAL','No aparece la señal buscada para esta identidad','Sólo describe la información de ejemplo disponible, no toda su situación.'],
 IDENTITY_UNCERTAIN:['identity_exposure','identity_exposure','UNKNOWN','UNCERTAIN','No podemos concluir sobre esta identidad','Faltan registros suficientes y coherentes para explicar la mención.'],
 REPOSITORY_REDACTED_SIGNAL:['repository_signals','repository_signals','FOUND','REVIEWABLE','Hay una señal en los archivos de ejemplo','El valor se ocultó; la señal no demuestra que una credencial funcione.'],
 REPOSITORY_NO_SUPPORTED_SIGNAL:['repository_signals','repository_signals','NO_SIGNAL','INFORMATIONAL','No aparece una señal respaldada en estos archivos','Esto no demuestra que todo el repositorio esté libre de información sensible.'],
 REPOSITORY_UNCERTAIN:['repository_signals','repository_signals','UNKNOWN','UNCERTAIN','Los archivos no permiten una conclusión','Se necesitan datos suficientes para distinguir una señal de un ejemplo.'],
};
export const observationCodes=Object.keys(codes);
const fields=(value:unknown,keys:string[])=>{const r=asRecord(value);return r&&Object.keys(r).length===keys.length&&keys.every(k=>Object.hasOwn(r,k))?r:null};
const digest=(v:unknown)=>typeof v==='string'&&/^[a-f0-9]{64}$/.test(v);
const canonical=(value:unknown):string=>JSON.stringify(value,(_,v)=>asRecord(v)?Object.fromEntries(Object.entries(v).sort(([a],[b])=>a.localeCompare(b))):v);
const date=(v:unknown)=>{
 if(typeof v!=='string')return NaN;
 const match=/^(\d{4})-(\d{2})-(\d{2})T(\d{2}):(\d{2}):(\d{2})(?:\.\d{1,6})?(?:Z|[+-]\d{2}:\d{2})$/.exec(v);
 if(!match)return NaN;
 const [,y,m,d,h,min,sec]=match.map(Number);
 return m>=1&&m<=12&&d>=1&&d<=new Date(Date.UTC(y,m,0)).getUTCDate()&&h<24&&min<60&&sec<60?Date.parse(v):NaN;
};
const components=(v:unknown)=>{const r=fields(v,['confidence','severity','exposure','technical_priority','business_criticality','profile_version','absence_reason']);return r&&['confidence','severity','exposure','technical_priority','business_criticality','profile_version'].every(k=>r[k]===null)&&['PROFILE_NOT_AVAILABLE','INSUFFICIENT_EVIDENCE','UNSUPPORTED_FINDING','EVIDENCE_UNAVAILABLE'].includes(String(r.absence_reason))};
const descriptor=(v:unknown)=>{const r=fields(v,['version','assessment_version','method_version','rubric_version','prepared_confidence_sha256','confidence_enabled','numeric_rubric_enabled','final_validated']);return r&&r.version==='assessment-persistence-v1'&&r.assessment_version==='assessment-synthetic-v1'&&r.method_version==='priority-synthetic-v1'&&r.rubric_version==='rubric-requirements-v1'&&r.prepared_confidence_sha256==='72aabc3576404105107093c22a6f69e2af27f65f9eac1ec44c89c8f2cfe86e78'&&r.confidence_enabled===false&&r.numeric_rubric_enabled===false&&r.final_validated===false};
const plans:Record<string,string[]>={
 'demo.example.test':['asset_discovery','certificate_evidence','email_posture','indexed_services'],
 'api.demo.example.test':['asset_discovery','certificate_evidence','email_posture','indexed_services'],
 '192.0.2.10':['asset_discovery','certificate_evidence','indexed_services'],
 'repo:synthetic/demo':['asset_discovery','repository_signals'],
 'identity:synthetic/persona-01':['identity_exposure'],
};
export type Observation={id:string;title:string;meaning:string;missing:string;category:string;observedAt:string};
export type AssessmentPresentation={message:string;detail:string;observations:Observation[];payload?:Record<string,unknown>;expiresAt?:number};
const neutral=(message:string,detail=''):AssessmentPresentation=>({message,detail,observations:[]});
const unavailable:Record<string,[string,string]>={
 NOT_RECORDED:['Esta evaluación se realizó antes de incorporar este resumen.','Su resultado original se conserva por separado; no lo volvemos a calcular.'],
 EXPIRED:['La información ya no está disponible por su periodo de conservación.','No mostramos un resumen anterior como si siguiera vigente.'],
 DERIVATION_UNAVAILABLE:['No pudimos preparar este resumen con la información disponible.','Esto es independiente de que la revisión haya terminado.'],
 RECORD_UNVERIFIABLE:['No pudimos preparar este resumen con la información disponible.','No mostramos información que no podemos comprobar.'],
 CONSENT_UNAVAILABLE:['No podemos comprobar la autorización original de este resumen.','Consultar este apartado no inicia otra revisión ni amplía permisos.'],
 JOB_NOT_COMPLETED:['El resumen estará disponible cuando termine la revisión.','Todavía no se muestra una conclusión.'],
};
export function assessmentPresentation(job:Job,snapshot?:AssessmentSnapshot|null,now=Date.now()):AssessmentPresentation{
 const fallback=neutral('No podemos interpretar este resumen en este momento.','El resultado original se consulta por separado.');
 if(['FAILED','BLOCKED','CANCELLED'].includes(job.state))return neutral('Esta revisión no terminó; no hay un resumen adicional disponible.');
 if(job.state!=='COMPLETED')return neutral(['QUEUED','RUNNING'].includes(job.state)?'El resumen estará disponible cuando termine la revisión.':'No tenemos un resumen disponible para el estado de esta revisión.');
 if(!snapshot||snapshot.jobId!==job.id||snapshot.loading)return neutral('Estamos consultando el resumen de esta evaluación…');
 if(snapshot.error)return neutral('No podemos consultar este resumen en este momento.','Volveremos a intentarlo automáticamente.');
 try{
 const r=fields(snapshot.data,['version','job_id','availability','reason','assessment']);
 if(!r||r.version!=='assessment-read-v1'||r.job_id!==job.id)return fallback;
 if(r.availability==='UNAVAILABLE'&&r.assessment===null&&typeof r.reason==='string'&&Object.hasOwn(unavailable,r.reason))return neutral(...unavailable[r.reason]);
 if(r.availability==='NOT_APPLICABLE'&&r.reason==='OPERATION_NOT_SUPPORTED'&&r.assessment===null)return neutral('Este tipo de revisión no incluye este resumen.','Puedes consultar su resultado original.');
 if(r.availability!=='AVAILABLE'||r.reason!=='EXPERIMENTAL_NO_NUMERIC_PRIORITY'||job.mode!=='PASSIVE_PROD')return fallback;
 const payload=fields(r.assessment,['descriptor','assessment','summary']);
 const a=payload&&fields(payload.assessment,['version','synthetic','current_posture','business_criticality','job_id','asset','operation','mode','reference_at','state','findings']);
 if(!payload||!descriptor(payload.descriptor)||!a||a.version!=='assessment-synthetic-v1'||a.synthetic!==true||a.current_posture!=='UNKNOWN'||a.business_criticality!==null||a.job_id!==job.id||a.asset!==job.asset||a.operation!==job.operation||a.mode!==job.mode||!Number.isFinite(date(a.reference_at))||date(a.reference_at)>now||!Array.isArray(a.findings)||!a.findings.length||a.findings.length>4)return fallback;
 const plan=plans[job.asset??''];if(!plan)return fallback;
 const operations=job.operation==='guided_review'?plan:plan.includes(job.operation??'')?[job.operation!]:[];
 if(a.findings.length!==operations.length)return fallback;
 const observations:Observation[]=[],seen=new Set(),refs=new Set();let expiresAt=Infinity;
 for(const [index,item] of a.findings.entries()){
  const f=fields(item,['id','asset','capability','code','conclusion','classification','references','components']);
  if(!f||typeof f.code!=='string'||!Object.hasOwn(codes,f.code)||!digest(f.id)||seen.has(f.id)||f.asset!==job.asset||!components(f.components))return fallback;
  const [operation,capability,status,category,title,meaning]=codes[f.code];
  if(operations[index]!==operation||f.capability!==capability||f.conclusion!==status||f.classification!==category||!Array.isArray(f.references)||f.references.length!==1)return fallback;
  const ref=fields(f.references[0],['job_id','asset','operation','kind','ordinal','observation_index','observed_at','expires_at','input_digest']);
  if(!ref||ref.job_id!==job.id||ref.asset!==job.asset||ref.operation!==operation||ref.kind!==(job.operation==='guided_review'?'GUIDED':'INDIVIDUAL')||ref.ordinal!==(job.operation==='guided_review'?index:null)||ref.observation_index!==null||!digest(ref.input_digest)||!Number.isFinite(date(ref.observed_at))||date(ref.observed_at)>date(a.reference_at)||!Number.isFinite(date(ref.expires_at))||date(ref.expires_at)<=date(a.reference_at)||refs.has(JSON.stringify(ref)))return fallback;
  expiresAt=Math.min(expiresAt,date(ref.expires_at));seen.add(f.id);refs.add(JSON.stringify(ref));
  observations.push({id:String(f.id),title,meaning,category,observedAt:String(ref.observed_at),missing:category==='INFORMATIONAL'?'Esta observación aporta contexto y no recibe una prioridad.':category==='UNCERTAIN'?'Falta información suficiente para explicar esta observación.':'Faltan criterios validados para valorar sus consecuencias y ordenar su revisión.'});
 }
 if(expiresAt<=now)return neutral(...unavailable.EXPIRED);
 const expectedState=observations.every(o=>o.category==='INFORMATIONAL')?'NOT_APPLICABLE':'INSUFFICIENT_INFORMATION';
 const summary=fields(payload.summary,['version','job_id','asset','reference_at','state','current_posture','business_criticality','calculable','informational','pending','recommendations']);
 if(a.state!==expectedState||!summary||summary.version!=='priority-synthetic-v1'||summary.job_id!==job.id||summary.asset!==job.asset||summary.reference_at!==a.reference_at||summary.state!==expectedState||summary.current_posture!=='UNKNOWN'||summary.business_criticality!==null||!Array.isArray(summary.calculable)||summary.calculable.length||!Array.isArray(summary.recommendations)||summary.recommendations.length||!Array.isArray(summary.informational)||!Array.isArray(summary.pending))return fallback;
 const rows=[...summary.informational,...summary.pending];if(rows.length!==observations.length)return fallback;
 const summaryIds=new Set();
 for(const row of rows){
  const f=fields(row,['id','asset','capability','code','conclusion','classification','reason','components','confidence_profile_sha256','rubric_version','numeric_rubric_sha256','references']);
  const original=f&&a.findings.find((v:Record<string,unknown>)=>v.id===f.id);
  if(!f||!original||summaryIds.has(f.id)||f.confidence_profile_sha256!==null||f.numeric_rubric_sha256!==null||f.rubric_version!=='rubric-requirements-v1'||!components(f.components)||canonical(f.references)!==canonical(original.references)||['asset','capability','code','conclusion','classification'].some(k=>f[k]!==original[k]))return fallback;
  if(f.reason!==(f.classification==='INFORMATIONAL'?'NOT_APPLICABLE':f.classification==='UNCERTAIN'?'INSUFFICIENT_INFORMATION':'CONFIDENCE_UNAVAILABLE'))return fallback;
  if(summary.informational.includes(row)!==(f.classification==='INFORMATIONAL'))return fallback;
  summaryIds.add(f.id);
 }
 return {message:expectedState==='NOT_APPLICABLE'?'Estas observaciones aportan contexto; no permiten asignar una prioridad.':'No hay información suficiente para ordenar estas observaciones.',detail:'Este resumen conserva lo observado. Todavía no contamos con criterios validados para asignar prioridades; no confirma cómo está el recurso hoy.',observations,payload,expiresAt};
 }catch{return fallback}
}

/** Single selected resource, cancellable requests, no overlapping polls or stale delivery. */
export function watchAssessment(job:Job,deliver:(value:AssessmentSnapshot)=>void,fetcher:typeof fetch=fetch,clock=()=>Date.now(),timers={set:(fn:()=>void,delay:number)=>setTimeout(fn,delay),clear:(handle:ReturnType<typeof setTimeout>)=>clearTimeout(handle)}){
 let active=true,generation=0,poll:ReturnType<typeof setTimeout>|undefined,expiry:ReturnType<typeof setTimeout>|undefined,controller:AbortController|undefined,requestTimer:ReturnType<typeof setTimeout>|undefined,last='';
 const emit=(v:AssessmentSnapshot)=>{const signature=JSON.stringify(v);if(active&&signature!==last){last=signature;deliver(v)}};
 const expire=(deadline:number)=>{if(expiry)timers.clear(expiry);expiry=timers.set(()=>{if(clock()<deadline){expire(deadline);return}emit({jobId:job.id,data:{version:'assessment-read-v1',job_id:job.id,availability:'UNAVAILABLE',reason:'EXPIRED',assessment:null},loading:false,error:false})},Math.max(0,Math.min(2147483647,deadline-clock())))};
 const load=async()=>{const request=++generation;controller?.abort();const currentController=new AbortController();controller=currentController;requestTimer=timers.set(()=>currentController.abort(),8000);
  try{const response=await fetcher('/api/jobs/'+encodeURIComponent(job.id)+'/assessment',{signal:controller.signal,cache:'no-store'});if(!response.ok)throw Error('Unavailable');const data:unknown=await response.json();if(!active||request!==generation)return;
   const value={jobId:job.id,data,loading:false,error:false};emit(value);
   const checked=assessmentPresentation(job,value,clock());if(expiry)timers.clear(expiry);
   if(checked.expiresAt)expire(checked.expiresAt);
  }catch{if(active&&request===generation)emit({jobId:job.id,data:null,loading:false,error:true})}
  finally{if(requestTimer)timers.clear(requestTimer);if(active&&request===generation)poll=timers.set(load,2000)}
 };
 emit({jobId:job.id,data:null,loading:true,error:false});void load();
 return()=>{active=false;generation++;controller?.abort();if(requestTimer)timers.clear(requestTimer);if(poll)timers.clear(poll);if(expiry)timers.clear(expiry)};
}

import {AssessmentResult} from './AssessmentResult';
import type {AssessmentSnapshot} from './assessment';
import {IndividualResult} from './IndividualResult';
import {GuidedResult} from './GuidedResult';
import type {WorkflowSnapshot} from './guided';
import {SelectField} from './SelectField';
import {evaluationLabel,categoryName,metadataExplanation,resourceLabel,asRecord,capabilityName,checkName,conclusion,coverageName,eventDescription,formatDate,readResult,reasonDescription,resultSummary,serviceName,stateName,text,type AuditEvent,type Health,type Job} from './presentation';
export function EvaluationPicker({jobs,selected,onSelect}:{jobs:Job[];selected:Job;onSelect:(id:string)=>void}){
  return <SelectField label="Evaluación que quieres consultar" value={selected.id} onValueChange={onSelect} options={jobs.map(job=>({value:job.id,label:evaluationLabel(job)}))}/>;
}
export function FriendlyResult({job,workflow}:{job:Job;workflow?:WorkflowSnapshot|null}){
  return job.operation==='guided_review'?<GuidedResult job={job} snapshot={workflow}/>:<IndividualResult job={job}/>;
}
export function TechnicalView({job,events,health,requestDetail,workflow,assessment}:{assessment?:AssessmentSnapshot|null;workflow?:WorkflowSnapshot|null;job:Job|undefined;events:AuditEvent[];health:Health|null;requestDetail:string}){
  const parsed=job?readResult(job.result):null;
  return <><p>Registros originales para una revisión especializada. Los códigos describen la ejecución y sus datos; no certifican seguridad.</p>
    <section className="technical-section"><h2>Evaluación seleccionada</h2>{job?<>
      <dl className="technical-fields"><div><dt>Identificador</dt><dd>{job.id}</dd></div><div><dt>Estado original</dt><dd>{job.state}</dd></div><div><dt>Operación</dt><dd>{job.operation??'No disponible'}</dd></div><div><dt>Recurso</dt><dd>{job.asset??'No disponible'}</dd></div><div><dt>Modo</dt><dd>{job.mode??'No disponible'}</dd></div><div><dt>Escenario</dt><dd>{job.scenario??'No disponible'}</dd></div></dl>
      {job.operation==='guided_review'&&<><h3>Pasos, referencias y límites de la revisión guiada</h3><p>Las unidades y el coste del proveedor son simulados. No son cargos de AWS.</p><pre className="technical-data">{workflow?.jobId===job.id&&!workflow.error&&!workflow.loading?JSON.stringify(workflow.data,null,2):'Detalle no disponible en este momento'}</pre></>}<h3>Resultado original</h3><pre className="technical-data">{job.result===null?'Resultado no disponible':parsed?.raw!=null?JSON.stringify(parsed.raw,null,2):job.result}</pre>
    </>:<p>No hay evaluaciones para consultar.</p>}</section>
    {job&&<AssessmentResult job={job} snapshot={assessment} technical/>}
    <section className="technical-section"><h2>Conexión e infraestructura</h2><pre className="technical-data">{health?JSON.stringify(health,null,2):'Sin respuesta del servicio'}</pre>{requestDetail&&<><h3>Último error de la sesión</h3><pre className="technical-data">{requestDetail}</pre></>}</section>
    <section className="technical-section"><h2>Historial original</h2><p>Se muestran los últimos registros disponibles, incluidos los que no están asociados a una evaluación concreta.</p>{events.length===0?<p>No hay registros disponibles.</p>:<div className="events technical-events">{events.map(event=><div key={event.id}><time>{formatDate(event.created_at)}</time><strong>{event.kind}</strong><span>{event.message}{event.job_id&&<small>Evaluación: {event.job_id}</small>}</span></div>)}</div>}</section></>;
}
export function FriendlyHistory({events}:{events:AuditEvent[]}){
  return events.length===0?<p>Aún no hay actividad registrada. Aparecerá aquí cuando inicies una revisión de ejemplo.</p>:<div className="events">{events.map(event=>{const copy=eventDescription(event);return <div key={event.id}><time>{formatDate(event.created_at)}</time><strong>{copy.title}</strong><span>{copy.description}</span></div>})}</div>;
}

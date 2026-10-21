import {SelectField} from './SelectField';
import {categoryName,metadataExplanation,resourceLabel,asRecord,capabilityName,checkName,conclusion,coverageName,eventDescription,formatDate,readResult,reasonDescription,resultSummary,serviceName,stateName,text,type AuditEvent,type Health,type Job} from './presentation';
export function EvaluationPicker({jobs,selected,onSelect}:{jobs:Job[];selected:Job;onSelect:(id:string)=>void}){
  return <SelectField label="Evaluación que quieres consultar" value={selected.id} onValueChange={onSelect} options={jobs.map(job=>({value:job.id,label:`${capabilityName(job.operation??'')} · ${resourceLabel(job.asset??'')} · ${formatDate(job.created_at)}`}))}/>;
}
export function FriendlyResult({job}:{job:Job}){
  const parsed=readResult(job.result),details=parsed.details;
  const rows=details?.kind==='email_posture'?details.checks:details?.kind==='indexed_services'?details.services:null;
  return <section className="friendly-result" aria-label="Explicación del resultado">
    <div className="job-heading"><h2>{capabilityName(job.operation??'')}</h2><span className="tag">{stateName(job.state)}</span></div>
    <p className="resource-name">{resourceLabel(job.asset||text(parsed.envelope?.asset))}</p>
    <p className="result-conclusion" role="status" aria-live="polite">{resultSummary(job)}</p>
    {parsed.adapter&&(!Array.isArray(rows)||rows.length===0)&&<p>{reasonDescription(text(parsed.adapter.reason))}</p>}
    <dl className="result-dates"><div><dt>Inicio de la evaluación</dt><dd>{formatDate(job.created_at)}</dd></div>{parsed.envelope&&<div><dt>Exportación del ejemplo</dt><dd>{formatDate(parsed.envelope.observed_at)}</dd></div>}{parsed.envelope?.as_of!=null&&<div><dt>Información considerada hasta</dt><dd>{formatDate(parsed.envelope.as_of)}</dd></div>}</dl>
    {details&&<p>{coverageName(text(details.coverage))}</p>}
    {Array.isArray(rows)&&rows.length>0&&<ul className="friendly-checks">{rows.map((value,index)=>{const row=asRecord(value)!;return <li key={index}>
      <h3>{details?.kind==='email_posture'?checkName(text(row.kind)):serviceName(text(row.service))}</h3><p className="check-conclusion">{conclusion(text(row.status))}</p><p>{reasonDescription(text(row.reason))}</p>
      {row.observed_at!=null&&<small>Información registrada: {formatDate(row.observed_at)}</small>}
    </li>})}</ul>}
    {(details?.kind==='identity_exposure'||details?.kind==='repository_signals')&&Array.isArray(details.observations)&&<>
      <p>{details.kind==='identity_exposure'?'Solo se incluyen referencias a tipos de datos; no se guardan contraseñas, fragmentos ni valores originales.':'Las señales describen archivos de ejemplo. Ningún valor sensible ni fragmento se muestra, tampoco en la vista técnica.'}</p>
      {details.observations.length===0?<p>No se incluyeron registros que permitan explicar una conclusión.</p>:<ul className="friendly-checks">{details.observations.map((value,index)=>{const row=asRecord(value)!;return <li key={text(row.source_record_id)}><h3>{details.kind==='identity_exposure'?'Registro de identidad':'Archivo de ejemplo'} {index+1}</h3><p>{metadataExplanation(text(details.kind),row)}</p>{details.kind==='identity_exposure'&&Array.isArray(row.categories)&&row.categories.length>0&&<p>Tipos de datos mencionados: {row.categories.map(c=>categoryName(text(c))).join(', ')}.</p>}<small>Información registrada: {formatDate(row.observed_at)}</small></li>})}</ul>}
    </>}
    {details?.kind==='indexed_services'&&Array.isArray(rows)&&rows.length===0&&<p>No se incluyeron servicios en estos datos. Esto no confirma que el recurso no tenga servicios.</p>}
    {parsed.envelope&&<p className="result-limit">Estos datos de ejemplo no permiten confirmar cómo está el recurso hoy.</p>}
  </section>;
}
export function TechnicalView({job,events,health,requestDetail}:{job:Job|undefined;events:AuditEvent[];health:Health|null;requestDetail:string}){
  const parsed=job?readResult(job.result):null;
  return <><p>Registros originales para una revisión especializada. Los códigos describen la ejecución y sus datos; no certifican seguridad.</p>
    <section className="technical-section"><h2>Evaluación seleccionada</h2>{job?<>
      <dl className="technical-fields"><div><dt>Identificador</dt><dd>{job.id}</dd></div><div><dt>Estado original</dt><dd>{job.state}</dd></div><div><dt>Operación</dt><dd>{job.operation??'No disponible'}</dd></div><div><dt>Recurso</dt><dd>{job.asset??'No disponible'}</dd></div><div><dt>Modo</dt><dd>{job.mode??'No disponible'}</dd></div><div><dt>Escenario</dt><dd>{job.scenario??'No disponible'}</dd></div></dl>
      <h3>Resultado original</h3><pre className="technical-data">{job.result===null?'Resultado no disponible':parsed?.raw!=null?JSON.stringify(parsed.raw,null,2):job.result}</pre>
    </>:<p>No hay evaluaciones para consultar.</p>}</section>
    <section className="technical-section"><h2>Conexión e infraestructura</h2><pre className="technical-data">{health?JSON.stringify(health,null,2):'Sin respuesta del servicio'}</pre>{requestDetail&&<><h3>Último error de la sesión</h3><pre className="technical-data">{requestDetail}</pre></>}</section>
    <section className="technical-section"><h2>Historial original</h2><p>Se muestran los últimos registros disponibles, incluidos los que no están asociados a una evaluación concreta.</p>{events.length===0?<p>No hay registros disponibles.</p>:<div className="events technical-events">{events.map(event=><div key={event.id}><time>{formatDate(event.created_at)}</time><strong>{event.kind}</strong><span>{event.message}{event.job_id&&<small>Evaluación: {event.job_id}</small>}</span></div>)}</div>}</section></>;
}
export function FriendlyHistory({events}:{events:AuditEvent[]}){
  return events.length===0?<p>Aún no hay actividad registrada. Aparecerá aquí cuando inicies una revisión de ejemplo.</p>:<div className="events">{events.map(event=>{const copy=eventDescription(event);return <div key={event.id}><time>{formatDate(event.created_at)}</time><strong>{copy.title}</strong><span>{copy.description}</span></div>})}</div>;
}

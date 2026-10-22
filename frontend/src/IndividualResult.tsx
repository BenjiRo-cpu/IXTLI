import {SelectField} from './SelectField';
import {evaluationLabel,categoryName,metadataExplanation,resourceLabel,asRecord,capabilityName,checkName,conclusion,coverageName,eventDescription,formatDate,readResult,reasonDescription,resultSummary,serviceName,stateName,text,type AuditEvent,type Health,type Job} from './presentation';
export function IndividualResult({job,withinGuided=false}:{job:Job;withinGuided?:boolean}){
  const parsed=readResult(job.result),details=parsed.details;
  const rows=details?.kind==='email_posture'?details.checks:details?.kind==='indexed_services'?details.services:null;
  return <section className="friendly-result" aria-label="Explicación del resultado">
    {!withinGuided&&<><div className="job-heading"><h2>{capabilityName(job.operation??'')}</h2><span className="tag">{stateName(job.state)}</span></div>
    <p className="resource-name">{resourceLabel(job.asset||text(parsed.envelope?.asset))}</p>
    <p className="result-conclusion" role="status" aria-live="polite">{resultSummary(job)}</p></>}
    {parsed.adapter&&(!Array.isArray(rows)||rows.length===0)&&<p>{reasonDescription(text(parsed.adapter.reason))}</p>}
    <dl className="result-dates">{!withinGuided&&<div><dt>Inicio de la evaluación</dt><dd>{formatDate(job.created_at)}</dd></div>}{parsed.envelope&&<div><dt>Exportación del ejemplo</dt><dd>{formatDate(parsed.envelope.observed_at)}</dd></div>}{parsed.envelope?.as_of!=null&&<div><dt>Información considerada hasta</dt><dd>{formatDate(parsed.envelope.as_of)}</dd></div>}</dl>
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

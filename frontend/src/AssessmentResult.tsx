import {assessmentPresentation,type AssessmentSnapshot} from './assessment';
import {formatDate,type Job} from './presentation';
export function AssessmentResult({job,snapshot,technical=false}:{job:Job;snapshot?:AssessmentSnapshot|null;technical?:boolean}){
 const result=assessmentPresentation(job,snapshot);
 return <section className="assessment-result" aria-label={technical?'Evaluación derivada técnica':'Qué conviene revisar primero'}>
  <h2>{technical?'Evaluación derivada':'Qué conviene revisar primero'}</h2>
  <p className="assessment-notice">Evaluación experimental con datos de demostración.</p>
  <p className="assessment-message" role="status" aria-live="polite" aria-atomic="true">{result.message}</p>{result.detail&&<p>{result.detail}</p>}
  {technical?result.payload&&<><p>Confianza, consecuencias, exposición y prioridad: <strong>No calculado</strong>. Un valor ausente no equivale a cero. Criticidad empresarial: desconocida.</p><p>La fecha de referencia corresponde al cálculo de este resumen; las referencias conservan la fecha del snapshot o exportación.</p><pre className="technical-data">{JSON.stringify(result.payload,null,2)}</pre></>:result.observations.length>0&&<ul className="assessment-observations">{result.observations.map(row=><li key={row.id}><h3>{row.title}</h3><p>{row.meaning}</p><p className="assessment-missing">{row.missing}</p><p className="field-help">Fecha de la información consultada: {formatDate(row.observedAt)}</p></li>)}</ul>}
 </section>;
}

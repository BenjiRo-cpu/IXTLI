import {IndividualResult} from './IndividualResult';
import {guidedResult,stopExplanation,workflowProgress,type WorkflowSnapshot} from './guided';
import {capabilityName,conclusion,formatDate,resourceLabel,stateName,type Job} from './presentation';

export function GuidedProgress({job,snapshot}:{job:Job;snapshot?:WorkflowSnapshot|null}){
  const progress=workflowProgress(job,snapshot);
  return <p className="guided-progress" role="status" aria-live="polite">{snapshot?.error?'No podemos actualizar el avance en este momento. Volveremos a intentarlo.':progress?`${progress.completed} de ${progress.total} comprobaciones terminadas.`:job.state==='QUEUED'?'La revisión está esperando su turno.':'Consultando el avance de la revisión…'}</p>;
}
export function GuidedResult({job,snapshot}:{job:Job;snapshot?:WorkflowSnapshot|null}){
  const result=guidedResult(job,snapshot),progress=workflowProgress(job,snapshot),stopped=['FAILED','BLOCKED','CANCELLED'].includes(job.state);
  return <section className="friendly-result" aria-label="Explicación de la revisión guiada">
    <div className="job-heading"><h2>Revisión guiada</h2><span className="tag">{stateName(job.state)}</span></div>
    <p className="resource-name">{resourceLabel(job.asset??'')}</p>
    <p>IXTLI reúne las comprobaciones disponibles para este recurso. Las decisiones de esta demostración son simuladas.</p>
    <GuidedProgress job={job} snapshot={snapshot}/>
    {stopped?<><p className="result-conclusion">La revisión no terminó; no se muestra una conclusión.</p><p>{stopExplanation(progress?.detail.reason)}</p></>:job.state!=='COMPLETED'?<p>El resultado se mostrará cuando termine la revisión y estén disponibles sus comprobaciones.</p>:result?<>
      <p className="result-conclusion" role="status" aria-live="polite">{conclusion(result.status)}</p>
      <p>La conclusión reúne únicamente los datos de ejemplo que se explican debajo. No confirma cómo está el recurso hoy.</p>
      {result.legacy&&<p>Esta revisión pertenece a una versión anterior que no utilizaba inferencia simulada.</p>}
      <h3>Lo que se revisó</h3><ol className="guided-checks">{result.steps.map((step,index)=><li key={step.job.operation}><details className="guided-observation"><summary><span>{capabilityName(step.job.operation??'')}</span><span>{conclusion(step.status)}</span><svg className="control-icon guided-chevron" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="m6 9 6 6 6-6"/></svg></summary><p className="field-help">Comprobación {index+1} · Información registrada: {formatDate(step.observedAt)}</p><IndividualResult job={step.job}/></details></li>)}</ol>
    </>:<p className="result-conclusion">{snapshot?.loading?'Estamos consultando las comprobaciones de esta revisión.':snapshot?.error?'No podemos consultar las comprobaciones en este momento. No se muestra una conclusión.':'Esta revisión terminó, pero no contamos con todas las comprobaciones vigentes para explicar una conclusión. Puedes consultar el registro en Vista técnica.'}</p>}
    <dl className="result-dates"><div><dt>Inicio de la evaluación</dt><dd>{formatDate(job.created_at)}</dd></div></dl>
  </section>;
}

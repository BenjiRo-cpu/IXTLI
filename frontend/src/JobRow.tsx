import {useEffect,useState} from 'react';
import {GuidedProgress} from './GuidedResult';
import type {WorkflowSnapshot} from './guided';
import {resourceLabel,capabilityName,formatDate,readResult,resultSummary,stateName,text,type Job} from './presentation';
export type {Job} from './presentation';
export function jobSignature(job:Job){return `${job.id}:${job.state}:${job.result??''}`}
export function JobRow({job,seen,onCancel,onResults,workflow}:{job:Job;seen:Set<string>;onCancel:(id:string)=>void;onResults:(id:string)=>void;workflow?:WorkflowSnapshot|null}){
  const [feedback,setFeedback]=useState(false),signature=jobSignature(job);
  useEffect(()=>{setFeedback(false);if(seen.has(signature))return;seen.add(signature);setFeedback(true);const timer=setTimeout(()=>setFeedback(false),160);return()=>clearTimeout(timer)},[signature,seen]);
  const parsed=readResult(job.result),asset=job.asset||text(parsed.envelope?.asset)||'Recurso no disponible';
  return <div className="job" data-feedback={feedback||undefined}>
    <div className="job-heading"><h2>{capabilityName(job.operation??'')}</h2><div key={signature} className="tag job-status" role="status" aria-live="polite">{stateName(job.state)}</div></div>
    <p className="resource-name">{resourceLabel(asset)}</p><small>Iniciada: {formatDate(job.created_at)}</small>
    {job.operation==='guided_review'&&workflow?.jobId===job.id&&<GuidedProgress job={job} snapshot={workflow}/>}
    {job.state==='COMPLETED'&&<p>{resultSummary(job)}</p>}
    {job.state==='BLOCKED'&&<p>No había una autorización válida para esta revisión. Prepara una nueva evaluación y vuelve a dar tu consentimiento.</p>}
    {job.state==='FAILED'&&<p>No se pudo terminar. El historial puede ayudarte a saber qué ocurrió.</p>}
    <div className="row-actions"><button className="quiet-button" onClick={()=>onResults(job.id)} aria-label={`Ver resultado de ${capabilityName(job.operation??'')} para ${resourceLabel(asset)}, ${formatDate(job.created_at)}`}>Ver resultado</button>
    {['QUEUED','RUNNING'].includes(job.state)&&<button className="quiet-button" onClick={()=>onCancel(job.id)}>Cancelar evaluación</button>}</div>
  </div>;
}

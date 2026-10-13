import {useEffect,useState} from 'react';
import {EvidenceDetails} from './EvidenceDetails';

export type Job={id:string;state:string;result:string|null;created_at:number};
export function jobSignature(job:Job){return `${job.id}:${job.state}:${job.result??''}`}

export function JobRow({job,seen,onCancel}:{job:Job;seen:Set<string>;onCancel:(id:string)=>void}){
  const [feedback,setFeedback]=useState(false);
  const signature=jobSignature(job);
  useEffect(()=>{
    setFeedback(false);
    if(seen.has(signature))return;
    seen.add(signature);
    setFeedback(true);
    const timer=setTimeout(()=>setFeedback(false),160);
    return()=>clearTimeout(timer);
  },[signature,seen]);
  const result=job.result?JSON.parse(job.result):null;
  const adapter=result?.adapter_result;
  return <div className="job" data-feedback={feedback||undefined}>
    <div key={signature} className="tag job-status" role="status" aria-live="polite">{job.state}</div>
    <small>{job.id}</small>
    {result&&<><p>{result.finding}</p>{adapter&&<p>
      {({FOUND:'Señal en la evidencia',NO_SIGNAL:'Sin señal en los datos disponibles',UNKNOWN:'Resultado desconocido'} as Record<string,string>)[adapter.status]}
      <br/><small>Fuente: {result.source} · Fecha del conjunto: {result.observed_at}</small>
      <br/><small>Observaciones: {adapter.observation_dates.join(', ')}</small>
      <br/><small>La evidencia histórica no acredita el estado actual del activo.</small>
    </p>}{adapter?.details&&<EvidenceDetails details={adapter.details}/>}</>}
    {['QUEUED','RUNNING'].includes(job.state)&&<button className="action-button" onClick={()=>onCancel(job.id)}>Cancelar</button>}
  </div>;
}

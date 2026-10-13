import React, {useEffect, useState, useRef} from 'react';
import {createRoot} from 'react-dom/client';
import './style.css';
import {Appearance} from './Appearance';
import {obsidian,wordmark} from './design-assets';
import {SelectField} from './SelectField';
import {JobRow,jobSignature,type Job} from './JobRow';
import {useInputModality} from './motion';

// Keep artwork props stable: polling must not replace SVG nodes or restart SMIL.
const obsidianMarkup={__html:obsidian};
const wordmarkMarkup={__html:wordmark};
type Event={id:number,kind:string,message:string,created_at:number};
type Capability={operation:string;label:string;assets:string[];description:string};
const initialCatalog:Capability[]=[
  {operation:'asset_discovery',label:'Descubrimiento y correlación',assets:['demo.example.test','api.demo.example.test','192.0.2.10','repo:synthetic/demo'],description:'Correlación sobre conjuntos sintéticos; cada activo necesita autorización.'},
  {operation:'certificate_evidence',label:'Certificados y CT',assets:['demo.example.test','api.demo.example.test','192.0.2.10'],description:'Observaciones históricas; no comprueba TLS actual.'},
];
async function api(path:string, body?:unknown){
  const response=await fetch('/api/'+path,body?{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)}:{});
  const data=await response.json(); if(!response.ok) throw new Error(typeof data.detail==='string'?data.detail:'Revisa los datos enviados'); return data;
}
function App(){
  useInputModality();
  const seenJobs=useRef(new Set<string>()), baselineLoaded=useRef(false);
  const [jobs,setJobs]=useState<Job[]>([]), [events,setEvents]=useState<Event[]>([]);
  const [health,setHealth]=useState<any>(null), [error,setError]=useState(''), [actor,setActor]=useState('');
  const [accepted,setAccepted]=useState(false),[busy,setBusy]=useState(false);
  const [lab,setLab]=useState(false),[labAccepted,setLabAccepted]=useState(false);
  const [operation,setOperation]=useState('asset_discovery'),[scenario,setScenario]=useState('positive'),[asset,setAsset]=useState('demo.example.test');
  const [connectionError,setConnectionError]=useState('');
  const [catalog,setCatalog]=useState<Capability[]>(initialCatalog);
  const capability=catalog.find(c=>c.operation===operation);
  const compatible=!!capability?.assets.includes(asset);
  const [view,setView]=useState('evaluation');
  useEffect(()=>{window.scrollTo({top:0,behavior:'instant'});},[view]);
  async function refresh(){try{const [h,j,e]=await Promise.all([api('health'),api('jobs'),api('events')]);if(!baselineLoaded.current){j.forEach((job:Job)=>seenJobs.current.add(jobSignature(job)));baselineLoaded.current=true;}setHealth(h);if(h.capabilities)setCatalog(h.capabilities);setJobs(j);setEvents(e);setConnectionError('');}catch{setHealth(null);setConnectionError('Sin conexión con la API. Reintentando…');}}
  useEffect(()=>{refresh();const t=setInterval(refresh,2000);return()=>clearInterval(t)},[]);
  async function start(){if(busy||!accepted||!actor.trim()||(lab&&!labAccepted)||(!lab&&!compatible))return;setBusy(true);setError('');try{const scope=lab?{asset:'lab.example.test',mode:'LAB_VERIFY'}:{asset};const a=await api('authorizations',{actor,accepted:true,...scope,laboratory_accepted:lab&&labAccepted});await api('jobs',{authorization_id:a.id,...scope,operation:lab?'fixture_lab':operation,scenario});await refresh();setAccepted(false);setLabAccepted(false);setView('jobs');}catch(e){setError(String(e));}finally{setBusy(false);}}
  return <div className="shell"><div className="obsidian-background" aria-hidden="true" dangerouslySetInnerHTML={obsidianMarkup}/><aside><div className="brand"><div className="wordmark" dangerouslySetInnerHTML={wordmarkMarkup}/><small>INVESTIGACIÓN CON EVIDENCIA</small></div><nav className="nav" aria-label="Navegación">{[['evaluation','Nueva evaluación'],['jobs','Trabajos'],['assets','Activos'],['evidence','Evidencia'],['events','Bitácora']].map(([id,label])=><button key={id} className={view===id?'active':''} aria-current={view===id?'page':undefined} onClick={()=>setView(id)}>{label}</button>)}</nav><div className="aside-bottom">Instancia local<span>Datos sintéticos · 0.4</span></div></aside><main><header className="top"><span>Cuatro capacidades · evidencia pasiva</span><div className="header-right"><div className="status">API {health?.status==='ok'?'disponible':'esperando'} · Worker {health?.worker?'activo':'esperando'}</div><Appearance/></div></header>{connectionError&&<p role="alert" className="error">{connectionError}</p>}{error&&<p role="alert" className="error">{error}</p>}<div className="stage" key={view} data-view={view}>{view==='evaluation'&&<><h1 className="title">La evidencia abre<br/><em>el camino.</em></h1><p className="intro">¿Qué activo deseas evaluar?<br/>Correo, certificados, activos y servicios indexados.<br/>Evidencia trazable, alcance explícito.</p><article><h2>Ejecución autorizada</h2>{health?.laboratory_enabled&&<SelectField label="Modo" value={lab?'LAB_VERIFY':'PASSIVE_PROD'} onValueChange={value=>{setLab(value==='LAB_VERIFY');setAccepted(false);setLabAccepted(false)}} options={['PASSIVE_PROD','LAB_VERIFY'].map(value=>({value,label:value}))}/>}
    <div className="tag">{lab?'LAB_VERIFY · laboratorio aislado':'PASSIVE_PROD · conjuntos sintéticos sin red'}</div>
    {!lab&&<><SelectField label="Capacidad" value={operation} onValueChange={value=>{const next=catalog.find(c=>c.operation===value);setOperation(value);if(next&&!next.assets.includes(asset))setAsset(next.assets[0]);setAccepted(false);setLabAccepted(false)}} options={catalog.map(c=>({value:c.operation,label:c.label}))}/>
    <p className="capability-description">{capability?.description}</p>
    <SelectField label="Activo que autorizas" value={asset} onValueChange={value=>{setAsset(value);setAccepted(false)}} options={(capability?.assets??[]).map(value=>({value,label:value}))}/>
    <SelectField label="Escenario de demostración" value={scenario} onValueChange={value=>{setScenario(value);setAccepted(false)}} options={[{value:'positive',label:'Positivo'},{value:'negative',label:'Negativo'},{value:'ambiguous',label:'Ambiguo o antiguo'}]}/><p>La aprobación cubre solo el activo seleccionado. Los activos descubiertos necesitan su propia autorización.</p></>}
    <label>Operador que aprueba<input value={actor} maxLength={80} onChange={e=>setActor(e.target.value)} placeholder="Tu nombre"/></label><label className="check"><input type="checkbox" checked={accepted} onChange={e=>setAccepted(e.target.checked)}/> Apruebo exclusivamente el activo y modo seleccionados.</label>{lab&&<label className="check"><input type="checkbox" checked={labAccepted} onChange={e=>setLabAccepted(e.target.checked)}/> Apruebo esta ejecución de laboratorio y su destino independiente.</label>}<button className="action-button" disabled={busy||!accepted||!actor.trim()||(lab&&!labAccepted)||(!lab&&!compatible)} onClick={start}>{busy?'Preparando…':'Aprobar y ejecutar fixture'}</button></article></>}{view==='jobs'&&<article><h1 className="section-title">Trabajos <span>{jobs.length}</span></h1>{jobs.length===0?<p>Aún no hay ejecuciones.</p>:jobs.map(j=><JobRow key={j.id} job={j} seen={seenJobs.current} onCancel={id=>api('jobs/'+id+'/cancel',{}).then(refresh).catch(e=>setError(String(e)))}/>)} </article>}{view==='assets'&&<section><h1>Activos sintéticos</h1><p>Selecciona un activo para preparar su evaluación. Cada activo necesita autorización independiente.</p><div className="asset-list">{['demo.example.test','api.demo.example.test','192.0.2.10','repo:synthetic/demo'].map(a=><button key={a} onClick={()=>{setAsset(a);if(!capability?.assets.includes(a))setOperation('asset_discovery');setLab(false);setAccepted(false);setLabAccepted(false);setView('evaluation')}}>{a}<span>Preparar evaluación →</span></button>)}</div></section>}{view==='evidence'&&<><h1>Evidencia pasiva</h1><p>Las fuentes históricas no acreditan el estado actual del activo. Los resultados conservan fuente y fechas de observación.</p><article><h2>Trabajos <span>{jobs.length}</span></h2>{jobs.length===0?<p>Aún no hay ejecuciones.</p>:jobs.map(j=><JobRow key={j.id} job={j} seen={seenJobs.current} onCancel={id=>api('jobs/'+id+'/cancel',{}).then(refresh).catch(e=>setError(String(e)))}/>)} </article></>}{view==='events'&&<section><h1 className="section-title">Bitácora persistente</h1><div className="events">{events.map(e=><div key={e.id}><time>{new Date(e.created_at*1000).toLocaleString()}</time><strong>{e.kind}</strong><span>{e.message}</span></div>)}</div></section>}<p className="hint">Demostración offline con datos sintéticos. No evalúa activos reales.</p></div><footer className="foot"><span>IXTLI · Obsidiana y amatista</span><span>SQLite persistente · alcance explícito</span></footer></main></div>;
}
createRoot(document.getElementById('root')!).render(<App/>);

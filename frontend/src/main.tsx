import React,{useEffect,useState,useRef} from 'react';
import {createRoot} from 'react-dom/client';
import './style.css';
import {Appearance} from './Appearance';
import {obsidian,wordmark} from './design-assets';
import {SelectField} from './SelectField';
import {JobRow,jobSignature} from './JobRow';
import {EvaluationPicker,FriendlyHistory,FriendlyResult,TechnicalView} from './Results';
import {resourceLabel,assetName,capabilityDescription,capabilityName,errorDescription,modeName,RequestError,scenarios,type AuditEvent,type Capability,type Health,type Job} from './presentation';
import {useInputModality} from './motion';
import {availableWorkflow,type WorkflowSnapshot} from './guided';
import {ReviewIntent} from './review-request';
import {watchAssessment,type AssessmentSnapshot} from './assessment';
import {AssessmentResult} from './AssessmentResult';
const obsidianMarkup={__html:obsidian},wordmarkMarkup={__html:wordmark};
const initialCatalog:Capability[]=[{operation:'asset_discovery',label:'',assets:['demo.example.test','api.demo.example.test','192.0.2.10','repo:synthetic/demo'],description:''},{operation:'certificate_evidence',label:'',assets:['demo.example.test','api.demo.example.test','192.0.2.10'],description:''}];
type View='evaluation'|'jobs'|'assets'|'evidence'|'events'|'technical';
const navigation:[View,string][]=[['evaluation','Nueva evaluación'],['jobs','Mis evaluaciones'],['assets','Qué puedo revisar'],['evidence','Resultados'],['events','Historial']];
async function api(path:string,body?:unknown){
  const response=await fetch('/api/'+path,body?{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)}:{});
  let data;try{data=await response.json()}catch{throw new RequestError(response.status,'Respuesta no interpretable')}
  if(!response.ok)throw new RequestError(response.status,typeof data.detail==='string'?data.detail:'Respuesta no interpretable');return data;
}
function App(){
  useInputModality();
  const seenJobs=useRef(new Set<string>()),baselineLoaded=useRef(false),heading=useRef<HTMLHeadingElement>(null),technicalTrigger=useRef<HTMLButtonElement>(null);
  const intent=useRef(new ReviewIntent(()=>crypto.randomUUID())),starting=useRef(false),lastContract=useRef('');
  const [assessmentSnapshot,setAssessmentSnapshot]=useState<AssessmentSnapshot|null>(null);
  const [flow,setFlow]=useState('individual'),[workflowSnapshot,setWorkflowSnapshot]=useState<WorkflowSnapshot|null>(null);
  const [jobs,setJobs]=useState<Job[]>([]),[events,setEvents]=useState<AuditEvent[]>([]),[health,setHealth]=useState<Health|null>(null);
  const [error,setError]=useState(''),[requestDetail,setRequestDetail]=useState(''),[actor,setActor]=useState(''),[connectionError,setConnectionError]=useState('');
  const [accepted,setAccepted]=useState(false),[busy,setBusy]=useState(false),[lab,setLab]=useState(false),[labAccepted,setLabAccepted]=useState(false);
  const [operation,setOperation]=useState('asset_discovery'),[scenario,setScenario]=useState('positive'),[asset,setAsset]=useState('demo.example.test');
  const [catalog,setCatalog]=useState<Capability[]>(initialCatalog),[view,setView]=useState<View>('evaluation'),[selectedId,setSelectedId]=useState(''),[demoOpen,setDemoOpen]=useState(false);
  const workflow=availableWorkflow(health),guided=flow==='guided'&&!lab;
  const capability=catalog.find(c=>c.operation===operation),compatible=guided?!!workflow&&catalog.some(c=>c.assets.includes(asset)):!!capability?.assets.includes(asset),selected=jobs.find(job=>job.id===selectedId)??jobs[0];
  function invalidate(){setAccepted(false);setLabAccepted(false);intent.current.invalidate()}
  const consentContract=health?JSON.stringify([health.config_hash,workflow??null]):'';
  useEffect(()=>{if(!consentContract)return;if(lastContract.current&&lastContract.current!==consentContract)invalidate();lastContract.current=consentContract},[consentContract]);
  useEffect(()=>{
    if(!selected||selected.operation!=='guided_review'){setWorkflowSnapshot(null);return}
    const id=selected.id;let active=true,generation=0;setWorkflowSnapshot({jobId:id,data:null,loading:true,error:false});
    async function load(){const current=++generation;try{const data=await api('jobs/'+id+'/workflow');if(active&&current===generation)setWorkflowSnapshot({jobId:id,data,loading:false,error:false})}catch{if(active&&current===generation)setWorkflowSnapshot({jobId:id,data:null,loading:false,error:true})}}
    load();const timer=setInterval(load,2000);return()=>{active=false;clearInterval(timer)};
  },[selected?.id,selected?.operation]);
  useEffect(()=>{
    if(!selected||(view!=='evidence'&&view!=='technical')||selected.state!=='COMPLETED'){setAssessmentSnapshot(null);return}
    if(!health||connectionError){setAssessmentSnapshot({jobId:selected.id,data:null,loading:false,error:true});return}
    return watchAssessment(selected,setAssessmentSnapshot);
  },[selected?.id,selected?.state,selected?.asset,selected?.operation,selected?.mode,view==='evidence'||view==='technical',!!health,!!connectionError]);
  const visibleAssessment:AssessmentSnapshot|null=selected&&(!health||connectionError)?{jobId:selected.id,data:null,loading:false,error:true}:assessmentSnapshot;
  const previousView=useRef<View>('evaluation');
  useEffect(()=>{window.scrollTo({top:0,behavior:'instant'});if(previousView.current==='technical'&&view==='evidence')technicalTrigger.current?.focus();else if(previousView.current!==view)heading.current?.focus({preventScroll:true});previousView.current=view},[view]);
  async function refresh(){try{const [h,j,e]=await Promise.all([api('health'),api('jobs'),api('events')]);if(!baselineLoaded.current){j.forEach((job:Job)=>seenJobs.current.add(jobSignature(job)));baselineLoaded.current=true}setHealth(h);if(h.capabilities)setCatalog(h.capabilities);setJobs(j);setEvents(e);setConnectionError('')}catch{setHealth(null);setConnectionError('No podemos conectar con IXTLI. Volveremos a intentarlo automáticamente.')}}
  useEffect(()=>{refresh();const timer=setInterval(refresh,2000);return()=>clearInterval(timer)},[]);
  function reportError(e:unknown,action:'start'|'cancel'){setError(errorDescription(e,action));setRequestDetail(e instanceof Error?e.message:'Error no reconocido')}
  async function start(){
    if(starting.current||!accepted||!actor.trim()||(lab&&!labAccepted)||(!lab&&!compatible))return;
    starting.current=true;setBusy(true);setError('');setRequestDetail('');
    try{
      const scope=lab?{asset:'lab.example.test',mode:'LAB_VERIFY'}:{asset,mode:'PASSIVE_PROD'};
      const requestedOperation=lab?'fixture_lab':guided?'guided_review':operation;
      const pending=intent.current.prepare(JSON.stringify({scope,operation:requestedOperation,scenario,actor:actor.trim(),contract:consentContract}));
      if(!pending.authorization){const a=await api('authorizations',{actor:actor.trim(),accepted:true,...scope,laboratory_accepted:lab&&labAccepted,...(guided?{workflow:'guided_review'}:{})});pending.authorization=a.id}
      const job=await api('jobs',{authorization_id:pending.authorization,...scope,operation:requestedOperation,scenario,...(guided?{idempotency_key:pending.key}:{})});
      setSelectedId(job.id);await refresh();invalidate();setView('jobs');
    }catch(e){reportError(e,'start');if(e instanceof RequestError&&[403,409,422].includes(e.status))invalidate()}
    finally{starting.current=false;setBusy(false)}
  }
  const cancel=(id:string)=>api('jobs/'+id+'/cancel',{}).then(()=>{setError('');setRequestDetail('');return refresh()}).catch(e=>reportError(e,'cancel'));
  const openResults=(id:string)=>{setSelectedId(id);setView('evidence')};
  function changeMode(value:string){setLab(value==='LAB_VERIFY');if(value==='LAB_VERIFY')setFlow('individual');invalidate()}
  const resources=[...new Set(catalog.flatMap(c=>c.assets))],titleProps={ref:heading,tabIndex:-1};
  return <div className="shell"><div className="obsidian-background" aria-hidden="true" dangerouslySetInnerHTML={obsidianMarkup}/>
    <aside><div className="brand"><div className="wordmark" dangerouslySetInnerHTML={wordmarkMarkup}/><small>INVESTIGACIÓN CON EVIDENCIA</small></div><nav className="nav" aria-label="Navegación">{navigation.map(([id,label])=><button key={id} className={view===id||(id==='evidence'&&view==='technical')?'active':''} aria-current={view===id||(id==='evidence'&&view==='technical')?'page':undefined} onClick={()=>setView(id)}>{label}</button>)}</nav><div className="aside-bottom">Demostración local<span>Datos de ejemplo · 0.5</span></div></aside>
    <main><header className="top"><span>Una revisión que puedes entender</span><div className="header-right"><div className="status">{health?.status==='ok'?(health.worker?'Listo para revisar':'Conectado · esperando para revisar'):'Conectando con IXTLI…'}</div><Appearance/></div></header>
      <p className="demo-notice">Demostración con datos de ejemplo. No revisa recursos reales.</p>{connectionError&&<p role="alert" className="error">{connectionError}</p>}{error&&<p role="alert" className="error">{error}</p>}
      <div className="stage" key={view} data-view={view}>
        {view==='evaluation'&&<><h1 {...titleProps} className="title">La evidencia abre<br/><em>el camino.</em></h1><p className="intro">Elige qué quieres revisar. Te explicaremos lo que se observa y lo que todavía no se puede comprobar.</p><article><h2>Prepara tu revisión</h2><fieldset className="evaluation-fields" aria-label="Opciones de la revisión" disabled={busy}><p className="mode-summary">{modeName(lab?'LAB_VERIFY':'PASSIVE_PROD')}{!lab&&` · ${scenarios.find(s=>s.value===scenario)?.label}`}</p>
          {!lab&&<><SelectField label="Cómo quieres revisar" value={flow} onValueChange={value=>{setFlow(value);if(value==='individual'&&!capability?.assets.includes(asset))setOperation(catalog.find(c=>c.assets.includes(asset))?.operation??'asset_discovery');invalidate()}} options={[{value:'individual',label:'Una comprobación'},...((workflow||guided)?[{value:'guided',label:'Revisión guiada'}]:[])]}/><p className="capability-description">{guided?'IXTLI reúne las comprobaciones disponibles para un único recurso y explica sus resultados. Las decisiones son simuladas.':'Elige una comprobación concreta y consulta lo que se observa en los datos de ejemplo.'}</p>{!guided&&<><SelectField label="Qué quieres revisar" value={operation} onValueChange={value=>{const next=catalog.find(c=>c.operation===value);setOperation(value);if(next&&!next.assets.includes(asset))setAsset(next.assets[0]);invalidate()}} options={catalog.map(c=>({value:c.operation,label:capabilityName(c.operation)}))}/><p className="capability-description">{capabilityDescription(operation)}</p></>}<SelectField label="Recurso que autorizas" value={asset} onValueChange={value=>{setAsset(value);invalidate()}} options={(guided?[...new Set(catalog.flatMap(c=>c.assets))]:capability?.assets??[]).map(value=>({value,label:value.startsWith('repo:')||value.startsWith('identity:')?resourceLabel(value):`${assetName(value)} · ${value}`}))}/><p>Tu permiso cubre únicamente este recurso. Revisar otro requiere su propia autorización.</p></>}
          {lab&&<p>Se revisará únicamente lab.example.test en el laboratorio de ejemplo. Requiere tu autorización adicional.</p>}
          <details className="demo-options" open={demoOpen} onToggle={event=>setDemoOpen(event.currentTarget.open)}><summary>Opciones de demostración</summary><p>Estos ejemplos permiten conocer distintos resultados. No cambian el estado de ningún recurso real.</p>{!lab&&<SelectField label="Tipo de ejemplo" value={scenario} onValueChange={value=>{setScenario(value);invalidate()}} options={scenarios}/>}{health?.laboratory_enabled&&<SelectField label="Dónde se realiza el ejemplo" value={lab?'LAB_VERIFY':'PASSIVE_PROD'} onValueChange={changeMode} options={[{value:'PASSIVE_PROD',label:'Con datos de ejemplo'},{value:'LAB_VERIFY',label:'En el laboratorio de ejemplo'}]}/>}</details>
          <label htmlFor="actor">Tu nombre<input id="actor" value={actor} maxLength={80} onChange={event=>{setActor(event.target.value);invalidate()}} placeholder="Escribe tu nombre" required aria-describedby="actor-help"/></label><p id="actor-help" className="field-help">Lo guardamos para registrar quién autoriza esta revisión.</p><label className="check"><input type="checkbox" checked={accepted} onChange={event=>setAccepted(event.target.checked)}/> {guided?'Autorizo la revisión guiada del recurso y el modo indicados.':'Autorizo la revisión del recurso y el modo indicados.'}</label>{lab&&<label className="check"><input type="checkbox" checked={labAccepted} onChange={event=>setLabAccepted(event.target.checked)}/> También autorizo la prueba independiente en lab.example.test.</label>}<button className="action-button" disabled={busy||!accepted||!actor.trim()||(lab&&!labAccepted)||(!lab&&!compatible)} onClick={start}>{busy?'Preparando la revisión…':'Iniciar revisión de ejemplo'}</button>{(!actor.trim()||!accepted||(lab&&!labAccepted))&&<p className="field-help">Para iniciar, escribe tu nombre y marca el consentimiento correspondiente.</p>}{guided&&!workflow&&<p role="status">La revisión guiada no está disponible en este momento. Conservamos tus opciones; comprueba la conexión.</p>}</fieldset></article></>}
        {view==='jobs'&&<article><h1 {...titleProps} className="section-title">Mis evaluaciones <span>{jobs.length}</span></h1><p>Aquí puedes seguir el avance de tus revisiones y consultar sus resultados.</p>{jobs.length===0?<><p>Aún no has iniciado una evaluación.</p><button className="quiet-button" onClick={()=>setView('evaluation')}>Preparar una revisión</button></>:jobs.map(job=><JobRow key={job.id} job={job} workflow={job.id===selected?.id?workflowSnapshot:null} seen={seenJobs.current} onCancel={cancel} onResults={openResults}/>)}</article>}
        {view==='assets'&&<section><h1 {...titleProps}>Qué puedo revisar</h1><p>Elige un recurso de ejemplo para preparar su revisión. Cada recurso necesita tu permiso por separado.</p><div className="asset-list">{resources.map(resource=><button key={resource} onClick={()=>{setAsset(resource);if(!capability?.assets.includes(resource))setOperation(catalog.find(c=>c.assets.includes(resource))?.operation??'asset_discovery');setLab(false);invalidate();setView('evaluation')}}><div><strong>{assetName(resource)}</strong><p>{resource.startsWith('repo:')||resource.startsWith('identity:')?'Recurso de demostración con autorización independiente':resource}</p></div><span>Preparar revisión</span></button>)}</div></section>}
        {(view==='evidence'||view==='technical')&&<article><div className="section-actions"><h1 {...titleProps} className="section-title">{view==='technical'?'Vista técnica':'Resultados'}</h1>{view==='technical'?<button className="quiet-button" onClick={()=>setView('evidence')}>Volver al resumen</button>:<button ref={technicalTrigger} className="quiet-button" onClick={()=>setView('technical')}>Vista técnica</button>}</div>{selected&&<EvaluationPicker jobs={jobs} selected={selected} onSelect={setSelectedId}/>}{view==='technical'?<TechnicalView assessment={visibleAssessment} workflow={workflowSnapshot} job={selected} events={events} health={health} requestDetail={requestDetail}/>:selected?<><FriendlyResult workflow={workflowSnapshot} job={selected}/><AssessmentResult job={selected} snapshot={visibleAssessment}/></>:<><p>Aún no hay resultados. Inicia una revisión de ejemplo para conocer cómo se presentan.</p><button className="quiet-button" onClick={()=>setView('evaluation')}>Preparar una revisión</button></>}</article>}
        {view==='events'&&<section><h1 {...titleProps} className="section-title">Historial</h1><p>Lo que ha ocurrido en IXTLI, explicado paso a paso.</p><FriendlyHistory events={events}/></section>}
      </div><footer className="foot"><span>IXTLI · Obsidiana y amatista</span><span>Revisiones con tu autorización</span></footer></main></div>;
}
createRoot(document.getElementById('root')!).render(<App/>);

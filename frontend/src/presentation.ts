/** Presentation only: never changes the server's evidence or authorization. */
export type Job = {id:string; state:string; result:string|null; created_at:number; asset?:string; operation?:string; mode?:string; scenario?:string};
export type AuditEvent = {id:number; kind:string; message:string; created_at:number; job_id?:string|null};
export type Capability = {operation:string; label:string; assets:string[]; description:string};
export type Health = {status:string; worker:boolean; laboratory_enabled:boolean; capabilities?:Capability[]};
export type RecordValue = Record<string,unknown>;
export const asRecord = (value:unknown):RecordValue|null => value!==null && typeof value==='object' && !Array.isArray(value) ? value as RecordValue : null;
export const text = (value:unknown):string => typeof value==='string' ? value : '';
const ownText = (map:Record<string,string>, key:string, fallback:string) => Object.hasOwn(map,key) ? map[key] : fallback;

const operations:Record<string,string> = {
  asset_discovery:'Sitios y recursos relacionados', certificate_evidence:'Certificados del sitio',
  email_posture:'Configuración del correo', indexed_services:'Servicios registrados',
  fixture_certificate:'Revisión de ejemplo anterior', fixture_lab:'Prueba de laboratorio',
};
export const capabilityName = (operation:string) => ownText(operations,operation,'Otra revisión');
export const capabilityDescription = (operation:string) => ownText({
  asset_discovery:'Busca relaciones entre el recurso elegido y la información de ejemplo disponible.',
  certificate_evidence:'Revisa registros anteriores de los certificados que identifican un sitio. No comprueba el certificado actual.',
  email_posture:'Revisa información sobre las reglas y la firma del correo. No prueba el envío ni la recepción de mensajes.',
  indexed_services:'Revisa registros anteriores de servicios asociados al recurso. No se conecta a él para comprobarlos.',
},operation,'Esta revisión utiliza las opciones disponibles en esta demostración.');
export const assetName = (asset:string) => asset==='demo.example.test'?'Sitio web de ejemplo':asset==='api.demo.example.test'?'Subdominio de ejemplo':asset==='192.0.2.10'?'Dirección de servidor de ejemplo':asset==='repo:synthetic/demo'?'Repositorio de ejemplo':asset==='lab.example.test'?'Recurso de laboratorio':'Recurso seleccionado';
export const modeName = (mode:string) => mode==='LAB_VERIFY'?'Laboratorio de ejemplo':mode==='PASSIVE_PROD'?'Revisión con datos de ejemplo':'Modo no reconocido';
export const scenarios = [{value:'positive',label:'Con aspectos por revisar'},{value:'negative',label:'Sin señales para revisar'},{value:'ambiguous',label:'Con información insuficiente'}];
export const stateName = (state:string) => ownText({QUEUED:'En espera',RUNNING:'En curso',COMPLETED:'Finalizada',FAILED:'No se pudo completar',CANCELLED:'Cancelada'},state,'Estado no reconocido');
export const conclusion = (status:string) => ownText({FOUND:'Hay aspectos por revisar',NO_SIGNAL:'Sin señales para revisar en estos datos',UNKNOWN:'No hay información suficiente para concluir'},status,'No hay información suficiente para concluir');
export const knownStatus = (value:unknown) => ['FOUND','NO_SIGNAL','UNKNOWN'].includes(text(value));
export function formatDate(value:unknown){
  if(typeof value!=='string' && typeof value!=='number') return 'Fecha no disponible';
  if(value==='' || (typeof value==='number'&&!Number.isFinite(value))) return 'Fecha no disponible';
  const date=new Date(typeof value==='number'?value*1000:value);
  return Number.isFinite(date.getTime()) ? new Intl.DateTimeFormat('es-MX',{dateStyle:'medium',timeStyle:'short'}).format(date) : 'Fecha no disponible';
}

export type ParsedResult = {kind:'available'|'missing'|'invalid'; raw:unknown; envelope:RecordValue|null; adapter:RecordValue|null; details:RecordValue|null};
export function readResult(value:string|null):ParsedResult{
  const empty:ParsedResult={kind:'missing',raw:null,envelope:null,adapter:null,details:null};
  if(value===null) return empty;
  try {
    const raw:unknown=JSON.parse(value), envelope=asRecord(raw);
    if(!envelope) return {...empty,kind:'invalid',raw};
    const adapter=asRecord(envelope.adapter_result);
    if(envelope.adapter_result!=null && (!adapter || !knownStatus(adapter.status))) return {...empty,kind:'invalid',raw,envelope};
    const details=asRecord(adapter?.details);
    if(adapter?.details!=null){
      if(!details) return {...empty,kind:'invalid',raw,envelope};
      const rows=details.kind==='email_posture'?details.checks:details.kind==='indexed_services'?details.services:null;
      if(!Array.isArray(rows) || rows.some(row=>{const r=asRecord(row);return !r || !knownStatus(r.status) || typeof r.reason!=='string'})) return {...empty,kind:'invalid',raw,envelope};
    }
    return {kind:'available',raw,envelope,adapter,details};
  } catch {return {...empty,kind:'invalid'};}
}
export function resultSummary(job:Job){
  const parsed=readResult(job.result);
  if(parsed.kind==='missing') return job.state==='COMPLETED'?'Esta evaluación terminó, pero su resultado ya no está disponible.':job.state==='FAILED'?'No se pudo completar la revisión. Consulta el historial para saber qué ocurrió.':job.state==='CANCELLED'?'La evaluación se canceló. No se muestra una conclusión.':'El resultado estará disponible cuando termine la evaluación.';
  if(parsed.kind==='invalid') return 'No podemos interpretar este resultado. Puedes consultar el registro en la vista técnica.';
  if(!parsed.adapter) return 'Esta evaluación contiene un registro de ejemplo anterior. Consulta la vista técnica para conocer su contenido.';
  return conclusion(text(parsed.adapter.status));
}
export const checkName = (kind:string) => ownText({SPF:'Reglas de envío',DMARC:'Tratamiento del correo no reconocido',DKIM:'Configuración de la firma del correo'},kind,'Dato de correo');
export const serviceName = (kind:string) => ownText({http:'Servicio web',https:'Servicio web',ssh:'Acceso remoto',telnet:'Acceso remoto registrado',rdp:'Escritorio remoto',unknown:'Servicio sin identificar'},kind,'Servicio registrado');
export const reasonDescription = (reason:string) => ownText({
  PERMISSIVE_SPF:'Las reglas de envío incluyen una opción amplia que conviene revisar con quien administra el correo.',
  MULTIPLE_SPF:'Se encontraron varias reglas de envío para el mismo recurso. Conviene revisar su configuración.',
  NO_ENFORCEMENT:'El registro consultado no pide rechazar ni separar el correo que incumpla sus reglas. Puede ser parte de una configuración en preparación.',
  TESTING_POLICY:'La configuración consultada indica que está en fase de prueba.',
  REVOKED_SELECTOR:'El registro consultado no contiene una clave de firma utilizable.',
  WEAK_RSA:'La fuente indica una clave de firma más corta que el mínimo admitido por esta revisión. Conviene revisarla.',
  RSA_RECOMMENDATION:'La fuente indica una clave de firma más corta que la recomendada por esta revisión.',
  SUPPORTED_SNAPSHOT:'No se señalaron aspectos por revisar en las comprobaciones disponibles. Esto no confirma que el correo sea seguro.',
  ABSENT_RECORD:'La fuente no encontró este registro concreto. No permite concluir que falte toda la configuración.',
  MISSING_SELECTOR:'Falta información para revisar la configuración de la firma del correo.',
  UNSUPPORTED:'No podemos interpretar estos datos con las comprobaciones disponibles.',
  DEPENDENCY_UNKNOWN:'Falta información sobre otras reglas de las que depende esta configuración.',
  STALE:'La información consultada es antigua. Hace falta información más reciente para conocer la situación actual.',
  CONFLICT:'Los registros del mismo periodo no coinciden. Hace falta aclararlos antes de concluir.',
  INCOMPLETE:'La información disponible está incompleta.',
  SERVICE_REVIEW:'La fuente registra un servicio que conviene revisar con su responsable. No se comprobó que tenga una vulnerabilidad.',
  NO_INDEXED_SIGNAL:'No se señalaron aspectos por revisar en este registro. No confirma la situación actual del servicio.',
  CORROBORATED:'Dos fuentes de ejemplo coinciden en una relación con el recurso seleccionado.',
  NO_CORROBORATION:'Los datos disponibles no permiten confirmar una relación con el recurso seleccionado.',
  STALE_OR_CONFLICT:'La información es antigua o no coincide entre registros. No permite conocer la situación actual.',
  HISTORICAL_EXPIRY:'Un registro anterior indica que un certificado había vencido. No confirma qué certificado utiliza el sitio hoy.',
  NO_HISTORICAL_SIGNAL:'No se encontraron señales para revisar en los registros anteriores de certificados.',
  OBSERVED_SIGNAL:'Los registros contienen información que merece revisión. La explicación de cada dato aparece debajo.',
  NO_SUPPORTED_SIGNAL:'Las comprobaciones disponibles no señalaron aspectos por revisar. Esto no confirma que el recurso sea seguro.',
},reason,'No contamos con una explicación para este dato. Consulta la vista técnica.');
export const coverageName = (coverage:string) => ownText({COMPLETE:'Se revisaron los datos incluidos en este ejemplo; no cubren todo el recurso.',PARTIAL:'Solo se pudo revisar una parte de la información.',UNAVAILABLE:'No se contó con información para esta revisión.'},coverage,'No se conoce cuánto pudo revisarse.');

export class RequestError extends Error {constructor(public status:number,public detail:string){super(detail)}}
export function errorDescription(error:unknown, action:'start'|'cancel'){
  const e=error instanceof RequestError?error:null;
  if(e?.status===409 && action==='cancel') return 'No pudimos cancelar la evaluación: ya terminó o no está disponible. Revisa su estado en Mis evaluaciones.';
  if(e?.detail==='Indica quién aprueba') return 'Escribe tu nombre para registrar quién autoriza la revisión.';
  if(e?.detail==='Autorización vencida') return 'La autorización venció. Vuelve a indicar tu consentimiento antes de iniciar otra revisión.';
  if(e?.status===403) return 'No se pudo autorizar esta acción. Revisa el recurso y el tipo de revisión elegidos; para iniciar, vuelve a dar tu consentimiento.';
  if(e?.status===422) return 'No se pudieron aceptar los datos. Revisa las opciones elegidas y tu nombre.';
  return action==='cancel'?'No pudimos cancelar la evaluación. Comprueba la conexión y vuelve a intentarlo.':'No pudimos iniciar la revisión. Comprueba la conexión y vuelve a intentarlo.';
}
export function eventDescription(event:AuditEvent){
  const titles:Record<string,string>={APPROVED:'Autorización registrada',QUEUED:'Evaluación en espera',CLAIMED:'Revisión iniciada',COMPLETED:'Resultado guardado',FAILED:'La revisión no se completó',CANCELLED:'Evaluación cancelada',DENIED:'Acción no autorizada'};
  const messages:Record<string,string>={APPROVED:'Se registró el consentimiento para la revisión de ejemplo. La autorización dura una hora.',QUEUED:'La evaluación quedó preparada y está esperando su turno.',CLAIMED:'IXTLI comenzó a procesar la evaluación.',COMPLETED:'Se guardó el resultado de la revisión de ejemplo.',CANCELLED:'Se canceló la evaluación a petición de quien la inició.'};
  const knownReasons:Record<string,string>={'Operación no compatible con el activo':'El recurso elegido no admite ese tipo de revisión.','Autorización vencida':'La autorización había vencido.','Límite de recuperación alcanzado':'No se pudo completar la revisión después de los intentos disponibles.','Evidencia no disponible o contrato inválido':'La información no estaba disponible o no pudo interpretarse.','La aprobación no corresponde al alcance o configuración':'El consentimiento no corresponde al recurso o las opciones elegidas.'};
  return {title:ownText(titles,event.kind,'Actividad registrada'),description:Object.hasOwn(messages,event.kind)?messages[event.kind]:ownText(knownReasons,event.message,event.kind==='DENIED'?'No se contó con una autorización válida para esta acción.':event.kind==='FAILED'?'La revisión no pudo completarse. Consulta su registro técnico.':'Consulta la vista técnica para conocer este registro.')};
}

type Status='FOUND'|'NO_SIGNAL'|'UNKNOWN';
type Check={kind:string;status:Status;reason:string;selector?:string;policy?:string;testing:boolean;
  reported_key_bits?:number;key_type?:string;legacy_pct_ignored:boolean;observed_at?:string;coverage:string};
type Service={port:number;transport:string;service:string;product:string;version?:string;
  observed_at:string;status:Status;reason:string};
export type Detail={kind:'email_posture';checks:Check[];coverage:string;parser_version:string;scope:string}|
  {kind:'indexed_services';services:Service[];coverage:string;parser_version:string;review_catalog:string};

const reasons:Record<string,string>={
  PERMISSIVE_SPF:'Se observó un mecanismo SPF +all; requiere revisión.',
  MULTIPLE_SPF:'Se observaron varios registros SPF elegibles.',
  NO_ENFORCEMENT:'DMARC sin preferencia de aplicación; puede ser una fase de despliegue.',
  TESTING_POLICY:'La política declara modo de prueba; conserva su valor publicado.',
  REVOKED_SELECTOR:'El selector observado publica una clave vacía.',
  WEAK_RSA:'Longitud RSA reportada por debajo del mínimo de 1024 bits.',
  RSA_RECOMMENDATION:'Longitud RSA reportada por debajo de la recomendación de 2048 bits.',
  SUPPORTED_SNAPSHOT:'Sin señal en los checks de configuración soportados.',
  ABSENT_RECORD:'La fuente registra ausencia para este registro o selector específico.',
  MISSING_SELECTOR:'Sin selectores conocidos; no se puede concluir ausencia de DKIM.',
  UNSUPPORTED:'Datos insuficientes o formato fuera del perfil soportado.',
  DEPENDENCY_UNKNOWN:'Dependencias SPF sin resolver en el snapshot; no se realizan consultas DNS.',
  STALE:'Observación antigua; no acredita el estado actual.',
  CONFLICT:'Observaciones del mismo periodo en conflicto.',
  INCOMPLETE:'Cobertura parcial o evidencia no disponible.',
  SERVICE_REVIEW:'Servicio reportado de interés para revisión; no confirma vulnerabilidad.',
  NO_INDEXED_SIGNAL:'Sin señal del catálogo de revisión en esta observación.',
};
const statusText:Record<Status,string>={FOUND:'Señal para revisión',NO_SIGNAL:'Sin señal',UNKNOWN:'Desconocido'};
const coverageText:Record<string,string>={COMPLETE:'Completa en el snapshot',PARTIAL:'Parcial',UNAVAILABLE:'No disponible'};

export function EvidenceDetails({details}:{details:Detail}){
  return <section className="evidence-details" aria-label={details.kind==='email_posture'?'Checks de postura de correo':'Servicios reportados'}>
    <h3>{details.kind==='email_posture'?'Postura de correo':'Servicios y tecnologías reportados'}</h3>
    <p className="detail-meta">Cobertura: {coverageText[details.coverage]??'Desconocida'} · {details.parser_version}</p>
    {details.kind==='email_posture'?<ul className="detail-list">{details.checks.map((check,index)=><li key={`${check.kind}:${check.selector??index}`}>
      <div className="detail-heading"><strong>{check.kind}{check.selector?` · ${check.selector}`:''}</strong><span className="tag">{statusText[check.status]}</span></div>
      <p>{reasons[check.reason]??'Resultado fuera del perfil conocido.'}</p>
      {(check.policy||check.key_type)&&<p className="detail-meta">{check.policy?`Política observada: ${check.policy}${check.testing?' · prueba':''}`:''}
        {check.key_type?`Tipo reportado: ${check.key_type}${check.reported_key_bits!=null?` · ${check.reported_key_bits} bits reportados`:''}`:''}</p>}
      {check.legacy_pct_ignored&&<p className="detail-meta">pct legacy ignorado bajo RFC 9989.</p>}
      {check.observed_at&&<p className="detail-meta">Observación: {check.observed_at}</p>}
    </li>)}</ul>:details.services.length?<ul className="detail-list">{details.services.map((service,index)=><li key={index}>
      <div className="detail-heading"><strong>{service.service.toUpperCase()} · {service.port}/{service.transport}</strong><span className="tag">{statusText[service.status]}</span></div>
      <p>{service.product}{service.version?` · versión reportada ${service.version}`:''}</p>
      <p>{reasons[service.reason]??'Resultado fuera del perfil conocido.'}</p>
      <p className="detail-meta">Observación: {service.observed_at}</p>
    </li>)}</ul>:<p>Sin servicios en la cobertura del conjunto. No demuestra ausencia global de exposición.</p>}
    <p className="detail-meta">{details.kind==='email_posture'?'Registro exacto y selectores conocidos. No autentica mensajes ni verifica firmas.':'Observaciones indexadas. No verifica puertos, versiones actuales ni CVE.'}</p>
  </section>;
}

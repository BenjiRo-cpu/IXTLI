import React, {useEffect, useRef, useState} from 'react';
type Preference='light'|'dark'|'system';
declare global {interface Window {IxtliAppearance:{get:()=>Preference;set:(value:Preference)=>void}}}
const labels:Record<Preference,string>={light:'Claro',dark:'Oscuro',system:'Sistema'};
function Stone({kind}:{kind?:Preference}){
  const left=kind==='light'||kind==='system'?'#D3A443':kind==='dark'?'#CDB3F2':'var(--edge-accent)';
  const right=kind==='light'?'#B47B12':kind?'#BEA1E5':'var(--title-accent)';
  return <svg className="menu-stone" viewBox="0 0 24 24" aria-hidden="true"><path d="m12 1 7 12-3 6-4 4-4-4-3-6z" fill={kind==='light'?'#B47B12':kind?'#B58AFF':'var(--accent)'}/><path d="m12 1-2 12-5 0z" fill={left}/><path d="m12 1 7 12-5-1z" fill={right}/><path d="m5 13 5 0 2 10-4-4z" fill={kind==='light'||kind==='system'?'#8A5700':kind==='dark'?'#62349C':'var(--hover)'}/><path d="m14 12 5 1-3 6-4 4z" fill={kind==='light'?'#BB841C':kind?'#A586D0':'var(--edge-accent)'}/></svg>;
}
export function Appearance(){
  const [preference,setPreference]=useState<Preference>(()=>window.IxtliAppearance.get());
  const [open,setOpen]=useState(false),[about,setAbout]=useState(false);
  const trigger=useRef<HTMLButtonElement>(null),container=useRef<HTMLDivElement>(null),items=useRef<(HTMLButtonElement|null)[]>([]);
  const choices:Preference[]=['light','dark','system'];
  function close(restore=true){setOpen(false);if(restore)trigger.current?.focus()}
  useEffect(()=>{const sync=()=>setPreference(window.IxtliAppearance.get());document.addEventListener('appearancechange',sync);return()=>document.removeEventListener('appearancechange',sync)},[]);
  useEffect(()=>{if(open)items.current[choices.indexOf(preference)]?.focus()},[open]);
  useEffect(()=>{if(!open)return;const outside=(e:PointerEvent)=>{if(!container.current?.contains(e.target as Node))close()};document.addEventListener('pointerdown',outside);return()=>document.removeEventListener('pointerdown',outside)},[open]);
  return <div className="header-actions" ref={container}><button ref={trigger} className="appearance-trigger" aria-label={'Apariencia: '+labels[preference]} aria-haspopup="menu" aria-expanded={open} aria-controls="appearance-menu" onClick={()=>setOpen(!open)} onKeyDown={e=>{if(e.key==='ArrowDown'||e.key==='ArrowUp'){e.preventDefault();setOpen(true)}}}><Stone/><span className="appearance-label">Apariencia</span></button>
    {open&&<div className="appearance-menu" id="appearance-menu" role="menu" aria-label="Apariencia" onKeyDown={e=>{const i=items.current.indexOf(document.activeElement as HTMLButtonElement);if(['ArrowDown','ArrowUp','Home','End','Escape'].includes(e.key))e.preventDefault();if(e.key==='Escape')close();if(e.key==='ArrowDown')items.current[(i+1)%3]?.focus();if(e.key==='ArrowUp')items.current[(i+2)%3]?.focus();if(e.key==='Home')items.current[0]?.focus();if(e.key==='End')items.current[2]?.focus();if(e.key==='Tab')close(false)}}>{choices.map((choice,i)=><button key={choice} ref={el=>{items.current[i]=el}} role="menuitemradio" aria-checked={preference===choice} tabIndex={-1} onClick={()=>{window.IxtliAppearance.set(choice);setPreference(choice);close()}}><span className="menu-choice"><Stone kind={choice}/>{labels[choice]}</span><span aria-hidden="true">{preference===choice?'✓':''}</span></button>)}</div>}
    <button id="info" aria-label="Acerca de IXTLI" aria-expanded={about} aria-controls="about-ixtli" onClick={()=>setAbout(!about)}><svg className="info-glyph" viewBox="0 0 24 24" aria-hidden="true"><path d="M8 3h8l5 5v8l-5 5H8l-5-5V8z"/><path d="M12 11v6"/><circle cx="12" cy="7.5" r=".8"/></svg></button>
    {about&&<div className="about-ixtli" id="about-ixtli"><strong>Acerca de IXTLI</strong><p>Instancia local con descubrimiento y certificados sobre datos sintéticos. Cada evaluación requiere autorización explícita del activo y modo. La evidencia histórica no acredita su estado actual.</p><button onClick={()=>{setAbout(false);document.querySelector<HTMLButtonElement>('#info')?.focus()}}>Cerrar</button></div>}
  </div>;
}

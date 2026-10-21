import {useEffect,useState} from 'react';
import * as Menu from '@radix-ui/react-dropdown-menu';
import * as Popover from '@radix-ui/react-popover';
import {CheckIcon} from './SelectField';
import {MorphingIcon} from './MorphingIcon';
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
  const [panel,setPanel]=useState<'appearance'|'about'|null>(null);
  const changePanel=(kind:'appearance'|'about',open:boolean)=>setPanel(current=>open?kind:current===kind?null:current);
  useEffect(()=>{const sync=()=>setPreference(window.IxtliAppearance.get());document.addEventListener('appearancechange',sync);return()=>document.removeEventListener('appearancechange',sync)},[]);
  return <div className="header-actions">
    <Menu.Root open={panel==='appearance'} onOpenChange={open=>changePanel('appearance',open)} modal={false}>
      <Menu.Trigger asChild><button className="appearance-trigger" aria-label={'Apariencia: '+labels[preference]}><Stone/><span className="appearance-label">Apariencia</span></button></Menu.Trigger>
      <Menu.Portal><Menu.Content className="appearance-menu overlay" sideOffset={8} collisionPadding={12} align="end" aria-label="Apariencia" loop>
        <Menu.RadioGroup value={preference} onValueChange={value=>{window.IxtliAppearance.set(value as Preference);setPreference(value as Preference)}}>
          {(['light','dark','system'] as Preference[]).map(choice=><Menu.RadioItem key={choice} value={choice} textValue={labels[choice]} className="appearance-item">
            <span className="menu-choice"><Stone kind={choice}/>{labels[choice]}</span><Menu.ItemIndicator><CheckIcon/></Menu.ItemIndicator>
          </Menu.RadioItem>)}
        </Menu.RadioGroup>
      </Menu.Content></Menu.Portal>
    </Menu.Root>
    <Popover.Root open={panel==='about'} onOpenChange={open=>changePanel('about',open)}>
      <Popover.Trigger asChild><button id="info" aria-label={panel==='about'?'Cerrar información de IXTLI':'Acerca de IXTLI'}><MorphingIcon className="info-glyph" icon={panel==='about'?'close':'information'}/></button></Popover.Trigger>
      <Popover.Portal><Popover.Content className="about-ixtli overlay" sideOffset={8} collisionPadding={12} align="end" aria-labelledby="about-title" aria-describedby="about-description">
        <h2 id="about-title">Acerca de IXTLI</h2><p id="about-description">IXTLI te ayuda a entender información sobre sitios, certificados, correo, servicios registrados, identidades y repositorios. Esta versión usa datos de ejemplo y no revisa recursos reales. Cada revisión necesita tu permiso. Los datos anteriores no permiten confirmar la situación actual.</p>
        <Popover.Close asChild><button className="quiet-button">Cerrar</button></Popover.Close>
      </Popover.Content></Popover.Portal>
    </Popover.Root>
  </div>;
}

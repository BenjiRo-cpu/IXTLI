import {MorphIcon} from 'morphicons/react';
import {useSyncExternalStore} from 'react';

// Module-level paths keep identity stable through polling and unrelated renders.
const frame='M8 3h8l5 5v8l-5 5H8l-5-5V8z';
const icons={
  chevronDown:'M6 9l6 6 6-6',
  chevronUp:'M6 15l6-6 6 6',
  information:frame+' M12 11v6 M11.95 7.5h.1',
  close:frame+' M9 9l6 6 M15 9l-6 6',
};
const spring={stiffness:1200,damping:65};
const subscribe=(notify:()=>void)=>{
  document.addEventListener('ixtli:inputmodality',notify);
  return()=>document.removeEventListener('ixtli:inputmodality',notify);
};
const keyboardSnapshot=()=>document.documentElement.dataset.input==='keyboard';
const serverSnapshot=()=>false;

export function MorphingIcon({icon,className='control-icon'}:{icon:keyof typeof icons;className?:string}){
  const keyboard=useSyncExternalStore(subscribe,keyboardSnapshot,serverSnapshot);
  return <MorphIcon icon={icons[icon]} className={className} spring={spring}
    reducedMotion={keyboard?'always':'user'} strokeWidth={1.7}
    aria-hidden="true" focusable="false" data-morph-icon={icon}/>;
}

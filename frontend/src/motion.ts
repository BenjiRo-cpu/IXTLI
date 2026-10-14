import {useEffect} from 'react';

// Modality is independent of React renders and applies to portaled overlays too.
export function useInputModality(){
  useEffect(()=>{
    const update=(modality:'keyboard'|'pointer')=>{
      if(document.documentElement.dataset.input===modality)return;
      document.documentElement.dataset.input=modality;
      document.dispatchEvent(new Event('ixtli:inputmodality'));
    };
    const keyboard=(event:KeyboardEvent)=>{if(!event.metaKey&&!event.ctrlKey&&!event.altKey)update('keyboard')};
    const pointer=()=>update('pointer');
    document.addEventListener('keydown',keyboard,true);
    document.addEventListener('pointerdown',pointer,true);
    return()=>{document.removeEventListener('keydown',keyboard,true);document.removeEventListener('pointerdown',pointer,true)};
  },[]);
}

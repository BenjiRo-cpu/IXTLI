import {useEffect} from 'react';

// Modality is independent of React renders and applies to portaled overlays too.
export function useInputModality(){
  useEffect(()=>{
    const keyboard=(event:KeyboardEvent)=>{if(!event.metaKey&&!event.ctrlKey&&!event.altKey)document.documentElement.dataset.input='keyboard'};
    const pointer=()=>{document.documentElement.dataset.input='pointer'};
    document.addEventListener('keydown',keyboard,true);
    document.addEventListener('pointerdown',pointer,true);
    return()=>{document.removeEventListener('keydown',keyboard,true);document.removeEventListener('pointerdown',pointer,true)};
  },[]);
}

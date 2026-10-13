import {useId, useState} from 'react';
import * as Select from '@radix-ui/react-select';

export function CheckIcon(){
  return <svg viewBox="0 0 24 24" className="control-icon" aria-hidden="true"><path d="m5 12 4 4L19 6"/></svg>;
}

type Option={value:string;label:string};
type Props={label:string;value:string;options:Option[];onValueChange:(value:string)=>void};

export function SelectField({label,value,options,onValueChange}:Props){
  const id=useId();
  const [open,setOpen]=useState(false);
  return <div className="field">
    <label htmlFor={id}>{label}</label>
    <Select.Root value={value} onValueChange={onValueChange} open={open} onOpenChange={setOpen}>
      <Select.Trigger id={id} className="select-trigger">
        <Select.Value/><Select.Icon className="select-chevron"><svg viewBox="0 0 24 24" className="control-icon" aria-hidden="true"><path d="m6 9 6 6 6-6"/></svg></Select.Icon>
      </Select.Trigger>
      <Select.Portal>
        <Select.Content className="select-content overlay" position="popper" sideOffset={8} collisionPadding={12} align="start" aria-label={label}>
          <Select.ScrollUpButton className="select-scroll" aria-label="Más opciones arriba"><svg viewBox="0 0 24 24" className="control-icon" aria-hidden="true"><path d="m6 15 6-6 6 6"/></svg></Select.ScrollUpButton>
          <Select.Viewport className="select-viewport">
            {options.map(option=><Select.Item key={option.value} value={option.value} textValue={option.label} className="select-item">
              <Select.ItemText>{option.label}</Select.ItemText><Select.ItemIndicator><CheckIcon/></Select.ItemIndicator>
            </Select.Item>)}
          </Select.Viewport>
          <Select.ScrollDownButton className="select-scroll" aria-label="Más opciones abajo"><svg viewBox="0 0 24 24" className="control-icon" aria-hidden="true"><path d="m6 9 6 6 6-6"/></svg></Select.ScrollDownButton>
        </Select.Content>
      </Select.Portal>
    </Select.Root>
  </div>;
}

/** Session-only retry identity. Never stores consent or identifiers in localStorage. */
export class ReviewIntent {
  private current:{fingerprint:string;key:string;authorization?:string}|null=null;
  constructor(private newKey:()=>string){}
  invalidate(){this.current=null}
  prepare(fingerprint:string){
    if(!this.current||this.current.fingerprint!==fingerprint)this.current={fingerprint,key:this.newKey()};
    return this.current;
  }
}

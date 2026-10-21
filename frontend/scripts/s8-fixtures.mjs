import {exposure} from './s7-fixtures.mjs';
export const plans={
  'demo.example.test':['asset_discovery','certificate_evidence','email_posture','indexed_services'],
  'api.demo.example.test':['asset_discovery','certificate_evidence','email_posture','indexed_services'],
  '192.0.2.10':['asset_discovery','certificate_evidence','indexed_services'],
  'repo:synthetic/demo':['asset_discovery','repository_signals'],
  'identity:synthetic/persona-01':['identity_exposure'],
};
export function guidedFixture(asset='demo.example.test',status='FOUND',version=2){
  const id='synthetic-guided-id',plan=plans[asset],expires_at=Date.now()/1000+86400;
  const capabilities={asset_discovery:'asset_correlation',certificate_evidence:'certificates_ct',email_posture:'email_posture',indexed_services:'indexed_services'};
  const steps=plan.map((operation,ordinal)=>{
    const envelope=operation==='identity_exposure'||operation==='repository_signals'?exposure(operation,status):
      {asset,observed_at:'2026-10-20T12:00:00Z',adapter_result:{capability:capabilities[operation],status,reason:status==='FOUND'?'OBSERVED_SIGNAL':status==='NO_SIGNAL'?'NO_SUPPORTED_SIGNAL':'INCOMPLETE',current_posture:'UNKNOWN'}};
    return {run_id:id,ordinal,operation,state:'COMPLETED',expires_at,result:JSON.stringify({...envelope,synthetic:true,mode:'PASSIVE_PROD',expires_at})};
  });
  const root={synthetic:true,workflow:'guided_review',version:`guided-synthetic-v${version}`,asset,status,current_posture:'UNKNOWN',inference:version===1?'disabled':'scripted-context-v1',steps:steps.map(row=>({operation:row.operation,status,reference:`${id}:${row.ordinal}`}))};
  return {job:{id,asset,operation:'guided_review',state:'COMPLETED',mode:'PASSIVE_PROD',scenario:'positive',created_at:1792600000,result:JSON.stringify(root)},
    snapshot:{jobId:id,loading:false,error:false,data:{job_id:id,version:root.version,phase:'FINALIZE',reason:null,plan:JSON.stringify(plan),steps}}};
}

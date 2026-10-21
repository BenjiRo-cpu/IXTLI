// Safe presentation fixtures, never source file contents or usable credentials.
export function exposure(kind, status='FOUND'){
  const identity=kind==='identity_exposure', positive=status==='FOUND', negative=status==='NO_SIGNAL';
  const observed_at='2026-10-19T12:00:00Z';
  const row=identity?{source_record_id:'identity-synthetic-1',observed_at,exposure_reported:positive?true:negative?false:null,categories:positive?['EMAIL_ADDRESS','PASSWORD_METADATA']:[]}:
    {source_record_id:'repository-synthetic-1',observed_at,file_ref:'file-synthetic-1',line:1,pattern:negative?'GENERIC_ASSIGNMENT':'SYNTHETIC_CREDENTIAL',context:negative?'DOCUMENTATION_EXAMPLE':positive?'OPERATIONAL_EXAMPLE':'UNKNOWN',match_hmac:negative?null:'a'.repeat(64)};
  return {asset:identity?'identity:synthetic/persona-01':'repo:synthetic/demo',source:identity?'owned-identity-export-v1':'owned-repository-export-v1',observed_at:'2026-10-20T12:00:00Z',as_of:'2026-10-20T12:00:00Z',adapter_result:{capability:kind,status,reason:positive?'OBSERVED_SIGNAL':negative?'NO_SUPPORTED_SIGNAL':'INCOMPLETE',envelope_version:1,policy_version:'passive-snapshot-v1',current_posture:'UNKNOWN',matched_assets:[identity?'identity:synthetic/persona-01':'repo:synthetic/demo'],observation_count:1,observation_dates:[observed_at],details:{kind,coverage:status==='UNKNOWN'?'PARTIAL':'COMPLETE',parser_version:identity?'identity-metadata-v1':'repository-projection-v1',scope:identity?'EXACT_IDENTITY_ONLY':'EXACT_REPOSITORY_ONLY',observations:[row]}}};
}

"""Acceptance against ixtli-s8-f7-accept:8098 only; production is never seeded."""
import argparse
import json
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

BASE='http://127.0.0.1:8098/api/'
PROJECT='ixtli-s8-f7-accept'
ASSETS=('demo.example.test','api.demo.example.test','192.0.2.10','repo:synthetic/demo','identity:synthetic/persona-01')


def api(path,body=None,status=200):
    request=Request(BASE+path,data=json.dumps(body).encode() if body is not None else None,headers={'Content-Type':'application/json'})
    try:
        with urlopen(request,timeout=5) as response:
            assert response.status==status
            return json.load(response)
    except HTTPError as error:
        assert error.code==status
        return json.load(error)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--docker',default='docker')
    parser.add_argument('--baseline',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--presentation-output',type=Path,required=True)
    args=parser.parse_args()
    def docker(*command): return subprocess.check_output([args.docker,*command],text=True).strip()
    app=json.loads(docker('inspect',PROJECT+'-app-1'))[0]
    live=json.loads(docker('inspect','ixtli-app-1'))[0]
    assert app['Config']['Labels']['com.docker.compose.project']==PROJECT
    assert app['HostConfig']['PortBindings']['8080/tcp'][0]['HostPort']=='8098'
    volume=next(m['Name'] for m in app['Mounts'] if m['Destination']=='/data')
    assert volume!=next(m['Name'] for m in live['Mounts'] if m['Destination']=='/data')
    compare="""import sqlite3,json
a=sqlite3.connect('file:/data/ixtli.sqlite3?mode=ro',uri=True)
b=sqlite3.connect('file:/baseline.sqlite3?mode=ro&immutable=1',uri=True)
tables=['jobs','events','evidence','authorizations','approvals','workflow_runs','workflow_steps','workflow_reservations','inference_decisions']
same={t:a.execute('select * from '+t+' order by rowid').fetchall()==b.execute('select * from '+t+' order by rowid').fetchall() for t in tables}
assert all(same.values())
assert [r[0] for r in b.execute('select version from migrations')]==[1,2,3,4,5,6]
assert [r[0] for r in a.execute('select version from migrations')]==[1,2,3,4,5,6]
print(json.dumps({'all_historical_tables_unchanged':same,'migration':'v6-preserved','jobs_before':a.execute('select count(*) from jobs').fetchone()[0]}))"""
    migration=json.loads(docker('run','--rm','--network','none','--read-only','--cap-drop','ALL','--security-opt','no-new-privileges:true',
        '--mount',f'type=volume,source={volume},target=/data',
        '--mount',f'type=bind,source={args.baseline.resolve()},target=/baseline.sqlite3,readonly','ixtli:dev','python','-c',compare))
    health=api('health'); assert health['worker'] and len(health['capabilities'])==6 and len(health['workflows'])==1
    rows=[]; presentation=[]
    for index,asset in enumerate(ASSETS):
        auth=api('authorizations',{'actor':'Synthetic S8 acceptance','accepted':True,'asset':asset,'workflow':'guided_review'},201)
        for scenario,expected in [('positive','FOUND'),('negative','NO_SIGNAL'),('ambiguous','UNKNOWN')]:
            body={'authorization_id':auth['id'],'asset':asset,'operation':'guided_review','scenario':scenario,'idempotency_key':f'f7-runtime-{index}-{scenario}'}
            job=api('jobs',body,201)
            assert api('jobs',body,201)['id']==job['id']
            api('jobs',body|{'scenario':'negative' if scenario!='negative' else 'positive'},409)
            api('jobs',body|{'authorization_id':None,'idempotency_key':f'missing-{index}-{scenario}'},403)
            rows.append({'asset':asset,'scenario':scenario,'expected':expected,'id':job['id']})
    deadline=time.monotonic()+55
    while time.monotonic()<deadline:
        jobs={j['id']:j for j in api('jobs')}
        if all(jobs[r['id']]['state']=='COMPLETED' for r in rows): break
        time.sleep(.25)
    for row in rows:
        job=jobs[row['id']]; assert job['state']=='COMPLETED'
        result=json.loads(job['result']); assert result['status']==row['expected'] and result['current_posture']=='UNKNOWN'
        detail=api(f"jobs/{row['id']}/workflow")
        assert detail['phase']=='FINALIZE' and detail['reason'] is None
        assert result['inference']=='scripted-context-v1'
        assert detail['providers_reserved']==len(detail['steps'])
        assert detail['tokens_reserved']==2048*len(detail['steps'])
        assert detail['cost_reserved']==4096*len(detail['steps'])
        assert len(detail['decisions'])==len(detail['steps'])
        assert all(r['state']=='CONSUMED' for r in detail['reservations'])
        row['provider_calls']=detail['providers_reserved']
        row['reserved_tokens']=detail['tokens_reserved']
        row['reserved_cost_micro_usd']=detail['cost_reserved']
        row['declared_usage']=[json.loads(d['response'])['usage'] for d in detail['decisions']]
        assert detail['tools_reserved']==len(detail['steps'])<=4
        assert all(s['state']=='COMPLETED' for s in detail['steps'])
        presentation.append({'job':job,'snapshot':{'jobId':job['id'],'data':detail,'loading':False,'error':False},'expected':row['expected']})
        row['observed']=result['status']; row['tool_calls']=detail['tools_reserved']
    individual=[]
    for capability in health['capabilities']:
        asset=capability['assets'][0]
        auth=api('authorizations',{'actor':'Synthetic individual acceptance','accepted':True,'asset':asset},201)
        for scenario,expected in [('positive','FOUND'),('negative','NO_SIGNAL'),('ambiguous','UNKNOWN')]:
            job=api('jobs',{'authorization_id':auth['id'],'asset':asset,'operation':capability['operation'],'scenario':scenario},201)
            individual.append({'id':job['id'],'operation':capability['operation'],'scenario':scenario,'expected':expected})
    deadline=time.monotonic()+55
    while time.monotonic()<deadline:
        individual_jobs={j['id']:j for j in api('jobs')}
        if all(individual_jobs[r['id']]['state']=='COMPLETED' for r in individual): break
        time.sleep(.25)
    for row in individual:
        job=individual_jobs[row['id']]; assert job['state']=='COMPLETED'
        assert json.loads(job['result'])['adapter_result']['status']==row['expected']
    docker('restart',PROJECT+'-app-1',PROJECT+'-worker-1')
    for _ in range(40):
        try:
            if api('health')['worker']: break
        except (OSError,ValueError): pass
        time.sleep(.25)
    after={j['id']:j for j in api('jobs')}
    assert all(after[r['id']]==jobs[r['id']] for r in rows)
    docker('stop',PROJECT+'-worker-1')
    try:
        auth=api('authorizations',{'actor':'Synthetic S8 acceptance','accepted':True,'workflow':'guided_review'},201)
        cancelled=api('jobs',{'authorization_id':auth['id'],'operation':'guided_review','idempotency_key':'cancelled-runtime-f7'},201)
        api(f"jobs/{cancelled['id']}/cancel",{})
    finally:
        docker('start',PROJECT+'-worker-1')
    check="""import sqlite3,json
d=sqlite3.connect('file:/data/ixtli.sqlite3?mode=ro',uri=True); dump='\\n'.join(d.iterdump())
assert 'IXTLI_SYNTHETIC_KEY_' not in dump and 'example-only' not in dump and 'f7-runtime-' not in dump
assert d.execute("select count(*) from workflow_runs where phase='FINALIZE'").fetchone()[0]==15
print(json.dumps({'integrity':d.execute('pragma integrity_check').fetchone()[0],'fk':len(d.execute('pragma foreign_key_check').fetchall()),'workflow_runs':d.execute('select count(*) from workflow_runs').fetchone()[0],'raw_canaries_absent':True}))"""
    database=json.loads(docker('exec',PROJECT+'-app-1','python','-c',check))
    probes={}
    for service in ('app','worker'):
        code="import socket; s=socket.socket(); s.settimeout(2); result=s.connect_ex(('192.0.2.1',443)); assert result in (1,101); print(result)"
        probes[service]=int(docker('exec',PROJECT+f'-{service}-1','python','-c',code))
    args.output.write_text(json.dumps({'executed_at_utc':datetime.now(timezone.utc).isoformat(),'project':PROJECT,
        'migration_rehearsal':migration,'scenarios':[{k:v for k,v in r.items() if k!='id'} for r in rows],
        'restart_persistence':'PASS','idempotency_replayed':True,'changed_request_rejected':True,'missing_consent_rejected':True,
        'queued_cancellation':'PASS','database':database,'egress_errno':probes,'provider_calls':sum(r['provider_calls'] for r in rows),'reserved_cost_micro_usd':sum(r['reserved_cost_micro_usd'] for r in rows),'individual_scenarios':[{k:v for k,v in r.items() if k!='id'} for r in individual],'real_aws_calls':0,'production_seeded':False},indent=2)+'\n',encoding='utf-8')
    args.presentation_output.write_text(json.dumps(presentation),encoding='utf-8')
    print('PASS: v6 history preserved, 15 guided + 18 individual scenarios, consent/idempotency, restart, cancellation, redaction and egress')


if __name__=='__main__': main()

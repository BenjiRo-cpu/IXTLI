"""Checks owned synthetic lab; never deletes persistent volumes."""
import json
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request,urlopen
from urllib.error import HTTPError

ROOT=Path(__file__).resolve().parents[1]
BASE='http://127.0.0.1:8082'
COMPOSE=['docker','compose','-p','ixtli-s4','-f','compose.yaml','-f','tests/compose.lab.yaml','-f','tests/compose.s4.yaml']

def api(path,body=None,status=200):
    req=Request(BASE+'/api/'+path,data=json.dumps(body).encode() if body is not None else None,
                headers={'Content-Type':'application/json'})
    try:
        with urlopen(req,timeout=5) as r:
            assert r.status==status
            return json.load(r)
    except HTTPError as e:
        assert e.code==status
        return json.load(e)

def docker(*args):
    return subprocess.check_output(['docker',*args],cwd=ROOT,text=True).strip()

def main():
    canary='synthetic-canary-integration-48962'
    api('jobs',{},403)
    api('authorizations',{'actor':'Synthetic operator','accepted':True,'mode':'LAB_VERIFY','asset':'lab.example.test'},403)
    passive=api('authorizations',{'actor':'Synthetic operator','accepted':True},201)
    lab=api('authorizations',{'actor':'Synthetic lab operator','accepted':True,'mode':'LAB_VERIFY','asset':'lab.example.test','laboratory_accepted':True},201)
    api('jobs',{'authorization_id':passive['id'],'mode':'LAB_VERIFY','asset':'lab.example.test','operation':'fixture_lab'},403)
    api('jobs',{'authorization_id':lab['id']},403)
    api('jobs',{'token':canary},422)
    ids=[]
    for authorization,scope in [(passive,{}),(lab,{'mode':'LAB_VERIFY','asset':'lab.example.test','operation':'fixture_lab'})]:
        ids.append(api('jobs',{'authorization_id':authorization['id']}|scope,201)['id'])
    for _ in range(30):
        jobs=[j for j in api('jobs') if j['id'] in ids]
        if len(jobs)==2 and all(j['state']=='COMPLETED' for j in jobs):break
        time.sleep(.5)
    assert len(jobs)==2 and all(j['state']=='COMPLETED' for j in jobs), jobs
    assert {json.loads(j['result'])['source'] for j in jobs}=={'synthetic-fixture-v1','isolated-lab-v1'}
    for j in jobs:
        e=json.loads(j['result'])
        assert len(e['dedup_hmac'])==64 and e['redaction_policy']=='synthetic-allowlist-v1'
        assert e['validity']=='STALE'
    assert canary not in json.dumps(api('jobs'))+json.dumps(api('events'))
    probes={}
    for service in ['app','worker','lab-fixture']:
        code="import socket,json; s=socket.socket(); s.settimeout(2); r=s.connect_ex(('192.0.2.1',443)); assert r in (1,101); print(json.dumps({'tcp_denied':r}));"
        probes[service]=json.loads(docker('exec',f'ixtli-s4-{service}-1','python','-c',code))
    udp=docker('exec','ixtli-s4-app-1','python','-c',"import socket;\ntry: socket.socket(socket.AF_INET,socket.SOCK_DGRAM)\nexcept PermissionError: print('UDP_DENIED')\nelse: raise AssertionError('UDP allowed')")
    assert udp=='UDP_DENIED'
    controls={s:json.loads(docker('inspect',f'ixtli-s4-{s}-1','--format','{{json .HostConfig}}')) for s in ['app','worker','lab-fixture']}
    assert controls['worker']['NetworkMode']=='none' and controls['lab-fixture']['NetworkMode']=='none'
    assert all(c['ReadonlyRootfs'] and c['CapDrop']==['ALL'] for c in controls.values())
    events=[e for e in api('events') if e['job_id'] in ids]
    subprocess.check_call(COMPOSE+['stop'],cwd=ROOT)
    subprocess.check_call(COMPOSE+['start','--wait'],cwd=ROOT)
    assert [j for j in api('jobs') if j['id'] in ids]==jobs
    assert [e for e in api('events') if e['job_id'] in ids]==events
    record={'executed_at_utc':datetime.now(timezone.utc).isoformat(),'jobs':jobs,
            'probes':probes,'app_udp':udp,'stop_start':'PASS','independent_lab_approval':'PASS',
            'scope_denials':'PASS','redacted_validation_errors':'PASS', 'real_assets_contacted':False,
            'lab_transport':'owned fixture via Unix socket; no TCP/DNS',
            'app_security_options':controls['app']['SecurityOpt']}
    (ROOT/'docs/evidence/semana-4-integration.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8')
    print('PASS: independent modes, lab fixture, egress denied, normalized evidence, persistence')

if __name__=='__main__':main()

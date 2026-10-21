"""F01–F18 against the explicitly isolated S7 Compose project, never port 8080.

Run after starting ixtli-s7-f4 on 8093; preserves even the test volume.
The output contains acceptance metadata, no actor, job IDs or source contents.
"""
import argparse
import json
import subprocess
import time
from datetime import datetime, timezone
from urllib.error import HTTPError
from urllib.request import Request, urlopen

BASE='http://127.0.0.1:8093/api/'
PROJECT='ixtli-s7-f4'
OPERATIONS=('asset_discovery','certificate_evidence','email_posture','indexed_services','identity_exposure','repository_signals')


def api(path, body=None, status=200):
    request=Request(BASE+path, data=json.dumps(body).encode() if body is not None else None,headers={'Content-Type':'application/json'})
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
    parser.add_argument('--output',required=True)
    args=parser.parse_args()
    def docker(*command):
        return subprocess.check_output([args.docker,*command],text=True).strip()
    # Refuse to seed an instance unless container identity, port and volume prove isolation.
    app=json.loads(docker('inspect',f'{PROJECT}-app-1'))[0]
    live=json.loads(docker('inspect','ixtli-app-1'))[0]
    assert app['Config']['Labels']['com.docker.compose.project']==PROJECT
    assert app['HostConfig']['PortBindings']['8080/tcp'][0]['HostPort']=='8093'
    test_volume=next(m['Name'] for m in app['Mounts'] if m['Destination']=='/data')
    assert test_volume!=next(m['Name'] for m in live['Mounts'] if m['Destination']=='/data')
    health=api('health'); assert health['worker'] and len(health['capabilities'])==6
    rows=[]
    for index,op in enumerate(OPERATIONS):
        asset=next(c['assets'][0] for c in health['capabilities'] if c['operation']==op)
        auth=api('authorizations',{'actor':'Synthetic S7 acceptance','accepted':True,'asset':asset},201)
        api('jobs',{'asset':asset,'operation':op},403)
        for offset,(scenario,expected) in enumerate([('positive','FOUND'),('negative','NO_SIGNAL'),('ambiguous','UNKNOWN')]):
            job=api('jobs',{'asset':asset,'operation':op,'authorization_id':auth['id'],'scenario':scenario},201)
            rows.append({'fixture':f'F{index*3+offset+1:02}','operation':op,'scenario':scenario,'expected':expected,'id':job['id']})
    deadline=time.monotonic()+50
    while time.monotonic()<deadline:
        jobs={j['id']:j for j in api('jobs')}
        if all(jobs[r['id']]['state']=='COMPLETED' for r in rows): break
        time.sleep(.5)
    for row in rows:
        job=jobs[row['id']]; assert job['state']=='COMPLETED'
        result=json.loads(job['result']); assert result['adapter_result']['status']==row['expected']
        assert result['adapter_result']['current_posture']=='UNKNOWN'
        assert 'IXTLI_SYNTHETIC_KEY_' not in job['result'] and 'example-only' not in job['result']
        row['observed']=result['adapter_result']['status']
    # Restart only the explicitly isolated containers and compare persisted results byte for byte.
    docker('restart',f'{PROJECT}-app-1',f'{PROJECT}-worker-1')
    for _ in range(30):
        try:
            if api('health')['worker']: break
        except (OSError,ValueError): pass
        time.sleep(.5)
    after={j['id']:j for j in api('jobs')}
    assert all(after[r['id']]==jobs[r['id']] for r in rows)
    count_code="import sqlite3,json; d=sqlite3.connect('file:/data/ixtli.sqlite3?mode=ro',uri=True); s='\\n'.join(d.iterdump()); assert 'IXTLI_SYNTHETIC_KEY_' not in s and 'example-only' not in s; print(json.dumps({'integrity':d.execute('pragma integrity_check').fetchone()[0],'fk_violations':len(d.execute('pragma foreign_key_check').fetchall()),'raw_canaries_absent':True}))"
    database=json.loads(docker('exec',f'{PROJECT}-app-1','python','-c',count_code))
    probes={}
    for service in ('app','worker'):
        code="import socket; s=socket.socket(); s.settimeout(2); r=s.connect_ex(('192.0.2.1',443)); assert r in (1,101); print(r)"
        probes[service]=int(docker('exec',f'{PROJECT}-{service}-1','python','-c',code))
    with open(args.output,'w',encoding='utf-8') as output:
        json.dump({'executed_at_utc':datetime.now(timezone.utc).isoformat(),'project':PROJECT,'catalog':health['catalog_version'],
            'scenarios':[{k:v for k,v in row.items() if k!='id'} for row in rows], 'restart_persistence':'PASS',
            'missing_permission_rejected':True,'database':database,'egress_errno':probes,'production_seeded':False},output,indent=2)
        output.write('\n')
    print('PASS: F01–F18, redaction, permissions, isolated restart persistence and kernel egress rejection')


if __name__=='__main__': main()

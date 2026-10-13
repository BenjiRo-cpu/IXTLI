"""End-to-end passive fixtures only; requires local ixtli Compose group."""
import argparse
import json
import time
from datetime import datetime,timezone
from pathlib import Path
from urllib.request import Request,urlopen
from urllib.error import HTTPError
import subprocess

ROOT=Path(__file__).resolve().parents[1]
BASE='http://127.0.0.1:8080'
EXPECTED={'positive':'FOUND','negative':'NO_SIGNAL','ambiguous':'UNKNOWN'}

def api(path,body=None,status=200):
    req=Request(BASE+'/api/'+path,data=json.dumps(body).encode() if body is not None else None,headers={'Content-Type':'application/json'})
    try:
        with urlopen(req,timeout=5) as r:
            assert r.status==status
            return json.load(r)
    except HTTPError as e:
        assert e.code==status
        return json.load(e)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,default=ROOT/'docs/evidence/semana-5-integration.json',
                        help='Evidence file; use a dated path to preserve earlier verification.')
    args=parser.parse_args()
    a=api('authorizations',{'actor':'Synthetic S5 evaluator','accepted':True},201)['id']
    rows=[]
    for op in ('asset_discovery','certificate_evidence'):
        for scenario in EXPECTED:
            j=api('jobs',{'authorization_id':a,'operation':op,'scenario':scenario},201)
            rows.append({'operation':op,'scenario':scenario,'id':j['id'],'expected':EXPECTED[scenario]})
    api('jobs',{'authorization_id':a,'asset':'api.demo.example.test','operation':'asset_discovery'},403)
    for _ in range(40):
        jobs={j['id']:j for j in api('jobs')}
        if all(jobs[r['id']]['state']=='COMPLETED' for r in rows):break
        time.sleep(.5)
    for r in rows:
        j=jobs[r['id']]; assert j['state']=='COMPLETED'
        e=json.loads(j['result']); result=e['adapter_result']
        assert result['status']==r['expected'] and result['current_posture']=='UNKNOWN'
        assert result['observation_dates'] and len(e['dataset_digest'])==64
        r['observed']=result; r['dataset_digest']=e['dataset_digest']
    # Kernel probes use documentation-only destinations and fail before traffic.
    probes={}
    for name,expected in [('app',1),('worker',101)]:
        code=f"import socket; s=socket.socket(); assert s.connect_ex(('192.0.2.1',443))=={expected}; print('DENIED')"
        probes[name]=subprocess.check_output(['docker','exec',f'ixtli-{name}-1','python','-c',code],text=True).strip()
    subprocess.check_call(['docker','compose','stop'],cwd=ROOT)
    subprocess.check_call(['docker','compose','start','--wait'],cwd=ROOT)
    after={j['id']:j for j in api('jobs')}
    assert all(after[r['id']]==jobs[r['id']] for r in rows)
    record={'executed_at_utc':datetime.now(timezone.utc).isoformat(),'scenarios':rows,
            'scope_inheritance_denied':True,'network_probes':probes,'stop_start_persistence':'PASS',
            'provider':'owned synthetic exports, zero paid/external calls','real_assets_contacted':False}
    args.output.write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8')
    print('PASS: F01-F06, normalized provenance, scope isolation, kernel egress blocks, persistence')

if __name__=='__main__':main()

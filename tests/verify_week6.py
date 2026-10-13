"""F01-F12 through the local API/worker. Synthetic inputs; preserves the volume."""
import argparse
import json
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError

ROOT=Path(__file__).resolve().parents[1]
BASE='http://127.0.0.1:8080/api/'
EXPECTED={'positive':'FOUND','negative':'NO_SIGNAL','ambiguous':'UNKNOWN'}

def api(path,body=None,status=200):
    request=Request(BASE+path,data=json.dumps(body).encode() if body is not None else None,
                    headers={'Content-Type':'application/json'})
    try:
        with urlopen(request,timeout=5) as response:
            assert response.status==status
            return json.load(response)
    except HTTPError as error:
        assert error.code==status
        return json.load(error)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    health=api('health')
    assert health['scope']=='synthetic-only' and health['worker']
    auth=api('authorizations',{'actor':'Synthetic S6 integration','accepted':True},201)
    rows=[]
    for index,op in enumerate(('asset_discovery','certificate_evidence','email_posture','indexed_services')):
        for offset,(scenario,expected) in enumerate(EXPECTED.items()):
            job=api('jobs',{'authorization_id':auth['id'],'operation':op,'scenario':scenario},201)
            rows.append({'fixture':f'F{index*3+offset+1:02}','operation':op,'scenario':scenario,
                         'id':job['id'],'expected':expected})
    api('jobs',{'authorization_id':auth['id'],'asset':'api.demo.example.test','operation':'email_posture'},403)
    ipauth=api('authorizations',{'actor':'Synthetic S6 integration','accepted':True,'asset':'192.0.2.10'},201)
    api('jobs',{'authorization_id':ipauth['id'],'asset':'192.0.2.10','operation':'email_posture'},403)
    for _ in range(90):
        jobs={j['id']:j for j in api('jobs')}
        if all(jobs[row['id']]['state']=='COMPLETED' for row in rows):
            break
        time.sleep(.5)
    for row in rows:
        job=jobs[row['id']]
        assert job['state']=='COMPLETED'
        item=json.loads(job['result']); result=item['adapter_result']
        assert result['status']==row['expected'] and result['current_posture']=='UNKNOWN'
        assert set(result['matched_assets'])<={'demo.example.test'}
        assert result['observation_dates'] and len(item['dataset_digest'])==len(item['dedup_hmac'])==64
        if row['operation'] in ('email_posture','indexed_services'):
            assert result['details']['kind']==row['operation'] and result['envelope_version']==1
            assert '192.0.2.11' not in json.dumps(item)
            assert all(text not in json.dumps(item) for text in ('v=spf1','v=DMARC1','c3ludGhldGlj','synthetic-s6-canary'))
        row['observed']=result
        row['dataset_digest']=item['dataset_digest']
    probes={}
    for service,expected in [('app',1),('worker',101)]:
        code=f"import socket; s=socket.socket(); assert s.connect_ex(('192.0.2.1',443))=={expected}; print('DENIED')"
        probes[service]=subprocess.check_output(['docker','exec',f'ixtli-{service}-1','python','-c',code],text=True).strip()
    subprocess.check_call(['docker','compose','stop'],cwd=ROOT)
    subprocess.check_call(['docker','compose','start','--wait'],cwd=ROOT)
    after={j['id']:j for j in api('jobs')}
    assert all(after[row['id']]==jobs[row['id']] for row in rows)
    assert api('health')['worker']
    args.output.write_text(json.dumps({'executed_at_utc':datetime.now(timezone.utc).isoformat(),
        'scenarios':rows,'scope_inheritance_denied':True,'mail_ip_denied':True,
        'kernel_egress':probes,'stop_start_persistence':'PASS','raw_canaries_absent':True,
        'real_assets_contacted':False,'provider':'owned synthetic snapshots'},indent=2)+'\n',encoding='utf-8')
    print('PASS: F01-F12, exact permissions, bounded evidence, egress blocks, persistence')

if __name__=='__main__':
    main()

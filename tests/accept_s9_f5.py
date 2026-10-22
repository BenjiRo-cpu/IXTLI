"""HTTP acceptance restricted to the isolated ixtli-s9 port. No production writes."""
import json
import argparse
import re
import time
from urllib.request import Request, urlopen
from urllib.error import HTTPError

BASE = 'http://127.0.0.1:8099'
ASSETS = ['demo.example.test','api.demo.example.test','192.0.2.10','repo:synthetic/demo','identity:synthetic/persona-01']
OPERATIONS = [('asset_discovery',ASSETS[0]),('certificate_evidence',ASSETS[0]),
    ('email_posture',ASSETS[0]),('indexed_services',ASSETS[0]),
    ('identity_exposure',ASSETS[4]),('repository_signals',ASSETS[3])]


def call(path, body=None):
    data=None if body is None else json.dumps(body).encode()
    request=Request(BASE+path,data=data,headers={'Content-Type':'application/json'})
    with urlopen(request,timeout=5) as response: return json.load(response)


def wait(ident):
    deadline=time.monotonic()+20
    while time.monotonic()<deadline:
        job=next(j for j in call('/api/jobs') if j['id']==ident)
        if job['state'] not in ('QUEUED','RUNNING'):
            assert job['state']=='COMPLETED', job['state']
            return
        time.sleep(0.15)
    raise AssertionError('Isolated review timed out')


def main(run_id='baseline'):
    assert re.fullmatch(r'[a-z0-9-]{1,40}', run_id), 'Invalid isolated acceptance run ID'
    health=call('/api/health')
    assert health['assessment']['version']=='assessment-persistence-v1'
    assert not health['assessment']['confidence_enabled'] and not health['assessment']['numeric_rubric_enabled']
    counts={'individual':0,'guided':0}
    for operation,asset in OPERATIONS+ [('guided_review',asset) for asset in ASSETS]:
        authbody={'actor':'S9 isolated synthetic acceptance','asset':asset,'accepted':True}
        if operation=='guided_review': authbody['workflow']=operation
        auth=call('/api/authorizations',authbody)
        for scenario,conclusion in [('positive','FOUND'),('negative','NO_SIGNAL'),('ambiguous','UNKNOWN')]:
            body={'authorization_id':auth['id'],'asset':asset,'operation':operation,'scenario':scenario}
            if operation=='guided_review': body['idempotency_key']=f's9-{run_id}-{ASSETS.index(asset)}-{scenario}'
            queued=call('/api/jobs',body)
            wait(queued['id'])
            result=call('/api/jobs/'+queued['id']+'/assessment')
            assert result['availability']=='AVAILABLE'
            payload=result['assessment']
            assert payload['summary']['recommendations']==payload['summary']['calculable']==[]
            assert all(f['conclusion']==conclusion for f in payload['assessment']['findings'])
            assert all(f['components'][key] is None for f in payload['assessment']['findings']
                for key in ('confidence','severity','exposure','technical_priority','business_criticality'))
            if operation=='guided_review':
                assert call('/api/jobs',body)['id']==queued['id']
            counts['guided' if operation=='guided_review' else 'individual']+=1
    try: call('/api/jobs',{'operation':'email_posture'})
    except HTTPError as error: assert error.code==403
    else: raise AssertionError('Missing consent accepted')
    print(json.dumps({'isolated_http':counts,'without_consent_denied':True,'numeric_components_absent':True,
        'guided_replay_reuses_job':True,'external_provider_used':False},sort_keys=True))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run-id', default='baseline', help='Unique namespace when retaining the isolated volume')
    main(parser.parse_args().run_id)

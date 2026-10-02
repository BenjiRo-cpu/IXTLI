"""Local synthetic integration check. Requires an already running Compose group.

Run with Python from repo root. Stops/starts only the ixtli Compose group;
never removes its persistent volume. Writes synthetic evidence under docs/evidence.
"""
import json
import argparse
import re
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
BASE_URL = 'http://127.0.0.1:8080'
PROJECT = 'ixtli'
COMPOSE_FILE = ROOT/'compose.yaml'

def request(path, body=None):
    data = json.dumps(body).encode() if body is not None else None
    req = Request(BASE_URL+'/api/'+path, data=data,
                  headers={'Content-Type': 'application/json'})
    with urlopen(req, timeout=5) as response:
        return json.load(response)

def docker(*args):
    if args[0] == 'compose':
        args = ('compose', '-p', PROJECT, '-f', str(COMPOSE_FILE), *args[1:])
    return subprocess.check_output(['docker', *args], cwd=ROOT, text=True).strip()

def main():
    global BASE_URL, PROJECT, COMPOSE_FILE
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base-url', default=BASE_URL)
    parser.add_argument('--project', default=PROJECT)
    parser.add_argument('--compose-file', type=Path, default=COMPOSE_FILE)
    parser.add_argument('--output', type=Path, default=ROOT/'docs/evidence/compose-integration.json')
    parser.add_argument('--expect-empty', action='store_true')
    args = parser.parse_args()
    BASE_URL, PROJECT, COMPOSE_FILE = args.base_url, args.project, args.compose_file.resolve()
    if args.expect_empty:
        assert request('jobs') == [] and request('events') == []
    with urlopen(BASE_URL+'/', timeout=5) as response:
        html = response.read().decode()
    assert 'root' in html
    assets = re.findall(r'(?:src|href)="(/assets/[^\"]+)"', html)
    assert assets
    for asset in assets:
        with urlopen(BASE_URL+asset,timeout=5) as response:
            assert response.status == 200 and response.read()
    health = request('health')
    assert health['worker'] and health['scope'] == 'synthetic-only'
    try:
        request('jobs', {})
        raise AssertionError('unauthorized job accepted')
    except HTTPError as error:
        assert error.code == 403
        denied = json.load(error)
    auth = request('authorizations', {'actor':'Synthetic integration operator','accepted':True})
    job = request('jobs', {'authorization_id':auth['id']})
    for _ in range(30):
        result = next(j for j in request('jobs') if j['id'] == job['id'])
        if result['state'] == 'COMPLETED':
            break
        time.sleep(0.5)
    assert result['state'] == 'COMPLETED' and result['attempts'] == 1
    events = [e for e in request('events') if e['job_id'] == job['id']]
    assert sum(e['kind'] == 'COMPLETED' for e in events) == 1
    assert any(e['kind'] == 'DENIED' for e in request('events'))
    network = docker('exec',PROJECT+'-worker-1','python','-c',
        "import socket; s=socket.socket(); s.settimeout(2); assert s.connect_ex(('192.0.2.1',443)) == 101; print('ENETUNREACH')")
    docker('compose','stop')
    docker('compose','start','--wait')
    after = next(j for j in request('jobs') if j['id'] == job['id'])
    after_events = [e for e in request('events') if e['job_id'] == job['id']]
    assert after == result and after_events == events
    record = {'executed_at_utc':datetime.now(timezone.utc).isoformat(),
              'engine':docker('version','--format','{{.Server.Version}}'),
              'compose':docker('compose','version','--short'),
              'project':PROJECT, 'base_url':BASE_URL, 'empty_initial_database':args.expect_empty,
              'frontend_assets_served':assets, 'authorization':auth,
              'health':health, 'denied':denied, 'job':after,
              'events':after_events, 'worker_network_probe':network,
              'stop_start_persistence':'PASS',
              'runtime_controls':docker('inspect',PROJECT+'-worker-1','--format',
                '{{.Config.User}} {{.HostConfig.NetworkMode}} {{.HostConfig.ReadonlyRootfs}} {{json .HostConfig.CapDrop}} {{json .HostConfig.SecurityOpt}}')}
    target = args.output
    target.write_text(json.dumps(record, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    print('PASS: authorized fixture, audited denial, exclusive result, network rejection, Stop/Start persistence')
    print(target)

if __name__ == '__main__':
    main()

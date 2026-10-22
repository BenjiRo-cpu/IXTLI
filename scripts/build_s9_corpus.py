"""Reproduce the frozen offline corpus; never train or evaluate predictions.

Set PYTHONPATH=backend/src. Default audits the committed corpus. --write needs
an explicit, new output directory; existing files are never overwritten.
"""
import argparse
import hashlib
import json
import random
from copy import deepcopy
from datetime import datetime, timedelta, timezone
from pathlib import Path

from ixtli.corpus_audit import (CLAIMS, INPUT_VERSION, PARTITIONS, VERSION,
                              audit, canonical, digest, inspect_input, protocol)


def opaque(value):
    return hashlib.sha256(value.encode()).hexdigest()[:24]


def generate():
    inputs, oracle, manifest = [], [], []
    seed = protocol()['seed']
    for cap, (code, asset) in CLAIMS.items():
        for partition, count in PARTITIONS.items():
            for number in range(count):
                nonce = opaque(f'{seed}:{cap}:{partition}:{number}')
                rng = random.Random(int(nonce, 16))
                groups = 1 + number % 2
                # Independent latent world and simulated measurement errors.
                # Select reports supporting a candidate assertion, not its truth.
                # Conditional selection and 3/4 accuracy are declared synthetic
                # design assumptions, never measured provider quality.
                for _ in range(10000):
                    world = bool(rng.getrandbits(1))
                    reports = [world if rng.randrange(4) != 0 else not world for _ in range(groups)]
                    if all(reports):
                        break
                else:
                    raise RuntimeError('Scenario construction exhausted')
                offset = int(opaque(nonce + ':date'), 16) % 86400
                observed = (datetime(2026, 10, 21, tzinfo=timezone.utc) + timedelta(seconds=offset)).isoformat().replace('+00:00', 'Z')
                observations = [dict(source_id=opaque(nonce + f':source:{i}'),
                                     dependence_group=opaque(nonce + f':group:{i}'), observed_at=observed,
                                     report=reports[i], coverage='COMPLETE') for i in range(groups)]
                value = dict(version=INPUT_VERSION, synthetic=True, asset=asset, capability=cap,
                             assertion_code=code, current_posture='UNKNOWN',
                             reference_at=protocol()['reference_at'], expires_at='2026-10-29T12:00:00Z',
                             observations=observations)
                case_id = opaque(nonce + ':case')
                support = 'NOT_APPLICABLE' if cap in ('asset_correlation', 'certificates_ct') else 'NOT_ESTABLISHED'
                inputs.append(value)
                oracle.append(dict(case_id=case_id, valid_observed_assertion=world, world_assertion_present=world,
                                   severity_support=support, exposure_support=support))
                manifest.append(dict(case_id=case_id, input_index=len(inputs) - 1,
                                     family_id=opaque(nonce + ':family'), partition=partition,
                                     input_sha256=digest(value), source_groups=sorted(obs['dependence_group'] for obs in observations),
                                     synthetic_independence=True, family_weight=1))
    # Deterministic opaque ordering; input position no longer encodes partition.
    order = sorted(range(len(inputs)), key=lambda i: opaque(manifest[i]['case_id'] + ':order'))
    inputs, oracle, manifest = ([rows[i] for i in order] for rows in (inputs, oracle, manifest))
    for index, entry in enumerate(manifest):
        entry['input_index'] = index
    base = deepcopy(inputs[0])
    base['observations'] = [base['observations'][0]]
    eligibility, invalid = [], []
    variants = [('complete-single', deepcopy(base))]
    duplicate = deepcopy(base)
    duplicate['observations'].append(duplicate['observations'][0] | {'source_id': opaque('duplicate-copy')})
    variants.append(('dependent-copy', duplicate))
    independent = deepcopy(base)
    independent['observations'].append(independent['observations'][0] | {'source_id': opaque('independent-copy'), 'dependence_group': opaque('independent-group')})
    variants.append(('independent-corroboration', independent))
    # Expected eligibility is written explicitly below, not predicted probabilities.
    for name, patch in [('partial', {'coverage': 'PARTIAL'}), ('unavailable', {'coverage': 'UNAVAILABLE'}),
                        ('unknown-report', {'report': None}), ('conflict', {'report': False})]:
        value = deepcopy(base)
        value['observations'][0].update(patch)
        variants.append((name, value))
    expired = deepcopy(base) | {'expires_at': '2026-10-22T12:00:00Z'}
    variants.append(('expired', expired))
    expected = {
        'complete-single': (True, None, 'single', 1), 'dependent-copy': (True, None, 'single', 1),
        'independent-corroboration': (True, None, 'corroborated', 2),
        'partial': (False, 'COVERAGE_INCOMPLETE', 'single', 1),
        'unavailable': (False, 'COVERAGE_INCOMPLETE', 'single', 1),
        'unknown-report': (False, 'REPORT_UNKNOWN', 'single', 1),
        'conflict': (False, 'REPORT_CONFLICT', 'single', 1),
        'expired': (False, 'EVIDENCE_EXPIRED', 'single', 1),
    }
    for name, value in variants:
        eligible, reason, stratum, groups = expected[name]
        eligibility.append(dict(name=name, input=value, expected=dict(eligible=eligible, reason=reason, stratum=stratum, independent_groups=groups)))
    for name, patch in [('label-leak', {'expected_valid': True}), ('secret-field', {'password': 'EXAMPLE-NOT-A-CREDENTIAL'}),
                        ('wrong-resource', {'asset': 'outside.example.test'}), ('fake-real', {'synthetic': False}),
                        ('business-claim', {'business_criticality': 'HIGH'}), ('unknown-version', {'version': 'unknown'})]:
        invalid.append(dict(name=name, input=deepcopy(base) | patch))
    future = deepcopy(base)
    future['observations'][0]['observed_at'] = '2026-10-23T12:00:00Z'
    invalid.append(dict(name='future-observation', input=future))
    bad_bool = deepcopy(base)
    bad_bool['observations'][0]['report'] = 1
    invalid.append(dict(name='numeric-report', input=bad_bool))
    return {'inputs.json': inputs, 'oracle.json': oracle, 'manifest.json': manifest,
            'protocol.json': protocol(), 'supplemental.json': dict(eligibility=eligibility, invalid=invalid)}


def write_new(root):
    root = Path(root)
    root.mkdir(parents=True, exist_ok=False)
    values = generate()
    hashes = {}
    for name, value in values.items():
        encoded = canonical(value) + b'\n'
        (root / name).write_bytes(encoded)
        hashes[name] = hashlib.sha256(encoded).hexdigest()
    (root / 'freeze.json').write_bytes(canonical({'version': VERSION, 'files': hashes}) + b'\n')
    return audit(root)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', type=Path, help='New exclusive destination for deterministic generation')
    parser.add_argument('--audit', type=Path, default=Path('tests/fixtures/s9/v1'))
    args = parser.parse_args()
    print(json.dumps(write_new(args.write) if args.write else audit(args.audit), sort_keys=True))

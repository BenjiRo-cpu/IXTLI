"""Offline, exact-record posture, not a mail authentication implementation."""
import base64
import ipaddress
import re
from .passive_contracts import Check, MailDataset, MailDetails, aggregate, seconds, validate_snapshot

def tags(record):
    values = {}
    for part in record.split(';'):
        if not part.strip():
            continue
        if '=' not in part:
            raise ValueError('Tag inválido')
        name, value = (v.strip() for v in part.split('=', 1))
        if not re.fullmatch('[a-z][a-z0-9]*', name) or name in values:
            raise ValueError('Tag duplicado o inválido')
        values[name] = value
    return values

def spf(records):
    candidates = [v for v in records if re.match(r'^v=spf1(?:\s|$)', v, re.I)]
    if len(candidates) > 1:
        return dict(status='FOUND', reason='MULTIPLE_SPF')
    if not candidates:
        return dict(status='UNKNOWN', reason='UNSUPPORTED')
    terms = candidates[0].split()[1:]
    if not terms or len(terms) > 40:
        return dict(status='UNKNOWN', reason='UNSUPPORTED')
    policy, dependencies, modifiers = None, False, set()
    for index, term in enumerate(terms):
        if '=' in term:
            name, value = term.split('=', 1)
            if name not in ('redirect', 'exp') or name in modifiers or not re.fullmatch(r'[a-zA-Z0-9.-]+', value):
                return dict(status='UNKNOWN', reason='UNSUPPORTED')
            modifiers.add(name)
            dependencies |= name == 'redirect'
            continue
        qualifier = term[0] if term[0] in '+-~?' else '+'
        mechanism = term[1:] if term[0] in '+-~?' else term
        if mechanism == 'all':
            if policy is not None or any('=' not in t for t in terms[index+1:]):
                return dict(status='UNKNOWN', reason='UNSUPPORTED')
            policy = qualifier
        elif mechanism.startswith(('ip4:', 'ip6:')):
            try:
                network = ipaddress.ip_network(mechanism.split(':', 1)[1], strict=False)
                if network.version != (4 if mechanism.startswith('ip4:') else 6):
                    raise ValueError('Familia inválida')
            except ValueError:
                return dict(status='UNKNOWN', reason='UNSUPPORTED')
        elif re.fullmatch(r'(?:include|exists):[a-zA-Z0-9.-]+|(?:a|mx|ptr)(?::[a-zA-Z0-9.-]+)?', mechanism):
            dependencies = True
        else:
            return dict(status='UNKNOWN', reason='UNSUPPORTED')
    if dependencies:
        return dict(status='UNKNOWN', reason='DEPENDENCY_UNKNOWN', policy=policy)
    if policy is None:
        return dict(status='UNKNOWN', reason='UNSUPPORTED')
    return dict(status='FOUND' if policy == '+' else 'NO_SIGNAL',
                reason='PERMISSIVE_SPF' if policy == '+' else 'SUPPORTED_SNAPSHOT', policy=policy)

def dmarc(record):
    values = tags(record)
    if not record.lstrip().startswith('v=DMARC1;') and record.strip() != 'v=DMARC1':
        raise ValueError('Versión DMARC inválida')
    policy, testing = values.get('p', 'none'), values.get('t', 'n')
    if policy not in ('none', 'quarantine', 'reject') or testing not in ('y', 'n'):
        raise ValueError('Política inválida')
    for key in ('sp', 'np'):
        if key in values and values[key] not in ('none', 'quarantine', 'reject'):
            raise ValueError('Política inválida')
    if values.get('aspf', 'r') not in ('r', 's') or values.get('adkim', 'r') not in ('r', 's'):
        raise ValueError('Alineación inválida')
    return dict(status='FOUND' if policy == 'none' or testing == 'y' else 'NO_SIGNAL',
                reason='NO_ENFORCEMENT' if policy == 'none' else 'TESTING_POLICY' if testing == 'y' else 'SUPPORTED_SNAPSHOT',
                policy=policy, testing=testing == 'y', legacy_pct_ignored='pct' in values,
                alignment_spf=values.get('aspf', 'r'), alignment_dkim=values.get('adkim', 'r'))

def dkim(record, bits):
    values = tags(record)
    if values.get('v', 'DKIM1') != 'DKIM1' or 'p' not in values:
        raise ValueError('Registro DKIM inválido')
    algorithm = values.get('k', 'rsa')
    if algorithm not in ('rsa', 'ed25519'):
        return dict(status='UNKNOWN', reason='UNSUPPORTED', key_type='unknown')
    meta = dict(key_type=algorithm, reported_key_bits=bits)
    if not values['p']:
        return dict(status='FOUND', reason='REVOKED_SELECTOR', **meta)
    try:
        public = base64.b64decode(values['p'], validate=True)
    except ValueError:
        return dict(status='UNKNOWN', reason='UNSUPPORTED', **meta)
    if not public or 'h' in values and 'sha256' not in values['h'].split(':'):
        return dict(status='UNKNOWN', reason='UNSUPPORTED', **meta)
    if algorithm == 'ed25519':
        return dict(status='NO_SIGNAL' if len(public) == 32 and bits in (None, 256) else 'UNKNOWN',
                    reason='SUPPORTED_SNAPSHOT' if len(public) == 32 and bits in (None, 256) else 'UNSUPPORTED', **meta)
    if bits is None:
        return dict(status='UNKNOWN', reason='INCOMPLETE', **meta)
    return dict(status='FOUND' if bits < 2048 else 'NO_SIGNAL',
                reason='WEAK_RSA' if bits < 1024 else 'RSA_RECOMMENDATION' if bits < 2048 else 'SUPPORTED_SNAPSHOT', **meta)

class EmailPostureAdapter:
    def evaluate(self, dataset: MailDataset, authorized_asset: str, as_of: str):
        from .adapters import Result
        cutoff = validate_snapshot(dataset, authorized_asset, as_of)
        rows = [r for r in dataset.observations if r.asset == authorized_asset]
        checks = []
        for kind, selector in [('SPF', None), ('DMARC', None), *[('DKIM', s) for s in dataset.known_selectors]]:
            matching = [r for r in rows if r.kind == kind and r.selector == selector]
            if not matching:
                checks.append(Check(kind=kind, selector=selector, status='UNKNOWN', reason='INCOMPLETE', coverage=dataset.coverage))
                continue
            latest = max(seconds(r.observed_at) for r in matching)
            current = [r for r in matching if seconds(r.observed_at) == latest]
            row = current[0]
            value = dict(kind=kind, selector=selector, observed_at=row.observed_at, coverage=dataset.coverage)
            if len({r.model_dump_json() for r in current}) > 1:
                answer = dict(status='UNKNOWN', reason='CONFLICT')
            elif cutoff - latest > 30*86400:
                answer = dict(status='UNKNOWN', reason='STALE')
            elif row.state == 'UNAVAILABLE' or dataset.coverage != 'COMPLETE':
                answer = dict(status='UNKNOWN', reason='INCOMPLETE')
            elif row.state == 'ABSENT':
                answer = dict(status='FOUND' if kind in ('SPF', 'DKIM') else 'UNKNOWN', reason='ABSENT_RECORD')
            else:
                records = [''.join(fragments) for fragments in row.records]
                try:
                    answer = spf(records) if kind == 'SPF' else (
                        dmarc(records[0]) if kind == 'DMARC' and len(records) == 1 else
                        dkim(records[0], row.reported_key_bits) if kind == 'DKIM' and len(records) == 1 else
                        dict(status='UNKNOWN', reason='UNSUPPORTED'))
                except ValueError:
                    answer = dict(status='UNKNOWN', reason='UNSUPPORTED')
            checks.append(Check(**value, **answer))
        if not dataset.known_selectors:
            checks.append(Check(kind='DKIM', status='UNKNOWN', reason='MISSING_SELECTOR', coverage=dataset.coverage))
        status, reason = aggregate([c.status for c in checks], dataset.coverage == 'COMPLETE')
        return Result(capability='email_posture', status=status, reason=reason,
                      matched_assets=[authorized_asset] if rows else [], rejected_out_of_scope=len(dataset.observations)-len(rows),
                      observation_count=len(rows), observation_dates=sorted({r.observed_at for r in rows}),
                      details=MailDetails(coverage=dataset.coverage, checks=checks), envelope_version=1,
                      policy_version='passive-snapshot-v1')

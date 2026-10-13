"""Owned inputs only. Expected labels are exclusively in the tests."""
from .passive_contracts import MailDataset, ServicesDataset

OBSERVED = '2026-10-12T18:00:00Z'
OLD = '2026-01-01T00:00:00Z'

def fixture(operation, scenario, asset):
    base = dict(synthetic=True, asset=asset, exported_at=OBSERVED, as_of=OBSERVED, coverage='COMPLETE')
    if operation == 'email_posture':
        recent = OLD if scenario == 'ambiguous' else OBSERVED
        rows = [dict(asset=asset, kind='SPF', observed_at=recent,
                     records=[['v=spf1 ', '+all' if scenario == 'positive' else 'ip4:192.0.2.0/24 -all']]),
                dict(asset=asset, kind='DMARC', observed_at=recent,
                     records=[['v=DMARC1; p=none' if scenario == 'positive' else 'v=DMARC1; p=reject; t=n']])]
        if scenario != 'ambiguous':
            rows.append(dict(asset=asset, kind='DKIM', selector='selector1', observed_at=recent,
                             records=[['v=DKIM1; k=rsa; p=c3ludGhldGljLXB1YmxpYw==']], reported_key_bits=2048))
        return MailDataset(**base, source='owned-mail-export-v1', known_selectors=[] if scenario == 'ambiguous' else ['selector1'],
                           observations=rows)
    if operation != 'indexed_services':
        raise ValueError('Operación fuera de fixture S6')
    row = dict(asset=asset, source_record_id='idx-1', port=23 if scenario == 'positive' else 443,
               transport='tcp', service='telnet' if scenario == 'positive' else 'https',
               product='TelnetServer' if scenario == 'positive' else 'nginx',
               version='1.0' if scenario == 'positive' else '1.24.0',
               observed_at=OLD if scenario == 'ambiguous' else OBSERVED)
    neighbour = dict(row, asset='192.0.2.11', source_record_id='idx-2')
    return ServicesDataset(**base, source='owned-services-export-v1', observations=[row, neighbour])

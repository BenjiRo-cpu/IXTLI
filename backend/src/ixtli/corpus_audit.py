"""Offline S9 experiment audit. Stdlib only; no fitting, inference or runtime I/O.

Synthetic dependence groups are experimental assertions, not independently
verified provider lineage. Hashes detect drift relative to a trusted freeze;
they are not signatures and cannot authenticate a rewritten freeze file.
"""
import hashlib
import json
import re
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

VERSION = 's9-corpus-v1'
INPUT_VERSION = 's9-confidence-input-v1'
PARTITIONS = {'development': 30, 'calibration': 15, 'evaluation': 15}
CLAIMS = {
    'asset_correlation': ('ASSET_ASSOCIATION', 'demo.example.test'),
    'certificates_ct': ('CT_HISTORICAL_SIGNAL', 'demo.example.test'),
    'email_posture': ('MAIL_RECORD_SIGNAL', 'demo.example.test'),
    'indexed_services': ('SERVICE_INDEX_SIGNAL', '192.0.2.10'),
    'identity_exposure': ('IDENTITY_REPORTED_EXPOSURE', 'identity:synthetic/persona-01'),
    'repository_signals': ('REPOSITORY_REDACTED_SIGNAL', 'repo:synthetic/demo'),
}
FILES = ('inputs.json', 'oracle.json', 'manifest.json', 'protocol.json', 'supplemental.json')
HEX = re.compile(r'^[0-9a-f]{64}$')
OPAQUE = re.compile(r'^[0-9a-f]{24}$')


class AuditError(ValueError):
    """Errors use fixed messages, never echo untrusted data."""


def require(condition, message):
    if not condition:
        raise AuditError(message)


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=True, allow_nan=False).encode()


def digest(value):
    return hashlib.sha256(canonical(value)).hexdigest()


def keys(value, expected):
    require(type(value) is dict and set(value) == set(expected), 'Fields outside experiment contract')


def date(value):
    require(type(value) is str, 'Invalid experiment timestamp')
    try:
        parsed = datetime.fromisoformat(value.replace('Z', '+00:00'))
        require(parsed.tzinfo is not None and parsed.utcoffset().total_seconds() == 0,
                'Experiment timestamps require UTC')
        require(parsed.isoformat().replace('+00:00', 'Z') == value, 'Noncanonical experiment timestamp')
        return parsed.timestamp()
    except (ValueError, TypeError, OverflowError):
        raise AuditError('Invalid experiment timestamp') from None


def inspect_input(value):
    """Validate input and describe eligibility, not probability or priority."""
    keys(value, ('version', 'synthetic', 'asset', 'capability', 'assertion_code',
                 'current_posture', 'reference_at', 'expires_at', 'observations'))
    require(value['version'] == INPUT_VERSION and value['synthetic'] is True
            and value['current_posture'] == 'UNKNOWN', 'Unsupported experiment input')
    cap = value['capability']
    require(type(cap) is str and cap in CLAIMS, 'Unknown experimental capability')
    require((value['assertion_code'], value['asset']) == CLAIMS[cap], 'Experimental scope mismatch')
    cutoff, expiry = date(value['reference_at']), date(value['expires_at'])
    observations = value['observations']
    require(type(observations) is list and 1 <= len(observations) <= 4, 'Invalid observation count')
    ids, groups, coverage = set(), defaultdict(set), set()
    for obs in observations:
        keys(obs, ('source_id', 'dependence_group', 'observed_at', 'report', 'coverage'))
        for field in ('source_id', 'dependence_group'):
            require(type(obs[field]) is str and OPAQUE.fullmatch(obs[field]), 'Nonopaque experiment source')
        require(obs['source_id'] not in ids, 'Repeated observation locator')
        ids.add(obs['source_id'])
        observed = date(obs['observed_at'])
        require(observed <= cutoff, 'Future observation')
        require(expiry > observed, 'Expiry before observed evidence')
        require(obs['report'] is None or type(obs['report']) is bool, 'Invalid observed report')
        require(type(obs['coverage']) is str and obs['coverage'] in ('COMPLETE', 'PARTIAL', 'UNAVAILABLE'),
                'Unknown coverage')
        groups[obs['dependence_group']].add(obs['report'])
        coverage.add(obs['coverage'])
    if expiry <= cutoff:
        reason = 'EVIDENCE_EXPIRED'
    elif coverage != {'COMPLETE'}:
        reason = 'COVERAGE_INCOMPLETE'
    elif any(None in reports for reports in groups.values()):
        reason = 'REPORT_UNKNOWN'
    elif any(reports != {True} for reports in groups.values()):
        reason = 'REPORT_CONFLICT'
    else:
        reason = None
    return {'eligible': reason is None, 'reason': reason,
            'stratum': 'single' if len(groups) == 1 else 'corroborated',
            'independent_groups': len(groups)}


def protocol():
    """Predeclared procedure; no parameters fitted or metrics computed here."""
    return {
        'version': VERSION, 'input_version': INPUT_VERSION,
        'reference_at': '2026-10-22T12:00:00Z',
        'scope': 'synthetic-observed-assertion-not-current-compromise',
        'partition_counts_per_capability': PARTITIONS,
        'world_design': 'fair-binary-world; independent-simulated-report-correctness-3/4; condition-on-positive-reports',
        'independence': 'declared-synthetic-groups-not-provider-facts',
        'seed': 'ixtli-s9-corpus-v1-20261022',
        'unit_of_partition': 'scenario-family-and-source-provenance',
        'family_weight': 'one-total; variants-share-equally',
        'development_estimator': '(weighted-positive-families+1)/(weighted-families+2)',
        'strata': 'capability-cross-single-or-corroborated-independent-groups',
        'minimum_development_families': 10,
        'missing_class_or_support': 'abstain-no-extrapolation',
        'isotonic': 'calibration-only; weighted-PAVA; pool-equal-input-probabilities-before-monotonic-merges',
        'isotonic_domain': 'one-global-map-over-supported-development-strata',
        'isotonic_lookup': 'clamp-to-endpoints; piecewise-linear-between-pooled-input-means',
        'calibration_missing_class': 'no-calibrated-profile',
        'baseline': 'development-prevalence-frozen-before-evaluation',
        'evaluation': 'F7-only; no-fitting-or-model-selection-with-final-labels',
        'metrics': ['Brier', 'reliability-diagram', 'coverage', 'abstentions', 'per-capability-support'],
        'reliability_bins': 'ten-fixed-equal-width-bins; one-in-last-bin; empty-bins-not-estimable',
        'abstention_metrics': 'not-correct-not-zero; report-numerator-and-eligible-denominator',
        'sensitivity': 'F4; no-severity-exposure-or-ranking-in-F2',
        'freshness': 'retention-is-not-freshness; target-is-the-dated-observation-not-live-state',
        'test_visibility': 'versioned-public-synthetic-labels; held-out-procedure-not-blinded-study',
        'expert_review': 'not-performed',
    }


def _pairs(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, 'Duplicate JSON key')
        result[key] = value
    return result


def load_json(path):
    require(path.is_file() and path.stat().st_size <= 5_000_000, 'Experiment file missing or too large')
    try:
        return json.loads(path.read_text(encoding='utf-8'), object_pairs_hook=_pairs,
                          parse_constant=lambda _: require(False, 'Nonfinite JSON number'))
    except (UnicodeError, json.JSONDecodeError):
        raise AuditError('Invalid experiment JSON') from None


def audit(root):
    root = Path(root)
    freeze = load_json(root / 'freeze.json')
    keys(freeze, ('version', 'files'))
    require(freeze['version'] == VERSION, 'Unknown freeze version')
    keys(freeze['files'], FILES)
    data = {}
    for name in FILES:
        path = root / name
        expected = freeze['files'][name]
        require(type(expected) is str and HEX.fullmatch(expected), 'Invalid freeze digest')
        value = load_json(path)
        require(hashlib.sha256(path.read_bytes()).hexdigest() == expected, 'Frozen file changed')
        data[name] = value
    require(data['protocol.json'] == protocol(), 'Protocol drift')
    inputs, oracle, manifest = data['inputs.json'], data['oracle.json'], data['manifest.json']
    require(type(inputs) is list and type(oracle) is list and type(manifest) is list,
            'Invalid corpus collections')
    require(len(inputs) == len(oracle) == len(manifest) == 360, 'Invalid corpus size')
    seen_cases, seen_families, seen_inputs = set(), {}, set()
    seen_sources, seen_groups = set(), set()
    counts, supports = Counter(), defaultdict(lambda: {'families': set(), 'positive': 0, 'negative': 0})
    for index, (value, truth, entry) in enumerate(zip(inputs, oracle, manifest)):
        result = inspect_input(value)
        require(result['eligible'], 'Scored input must be eligible')
        require(value['reference_at'] == protocol()['reference_at'], 'Experiment reference date drift')
        keys(entry, ('case_id', 'input_index', 'family_id', 'partition', 'input_sha256',
                     'source_groups', 'synthetic_independence', 'family_weight'))
        keys(truth, ('case_id', 'valid_observed_assertion', 'world_assertion_present',
                     'severity_support', 'exposure_support'))
        require(type(entry['input_index']) is int and entry['input_index'] == index, 'Manifest input mismatch')
        require(type(entry['case_id']) is str and OPAQUE.fullmatch(entry['case_id'])
                and entry['case_id'] not in seen_cases, 'Repeated or nonopaque case')
        require(type(entry['family_id']) is str and OPAQUE.fullmatch(entry['family_id']), 'Invalid family')
        require(entry['case_id'] == truth['case_id'], 'Oracle alignment mismatch')
        require(type(truth['valid_observed_assertion']) is bool
                and type(truth['world_assertion_present']) is bool
                and truth['valid_observed_assertion'] == truth['world_assertion_present'], 'Invalid synthetic oracle')
        expected_support = 'NOT_APPLICABLE' if value['capability'] in ('asset_correlation', 'certificates_ct') else 'NOT_ESTABLISHED'
        require(truth['severity_support'] == truth['exposure_support'] == expected_support, 'Invented S/E support')
        partition = entry['partition']
        require(type(partition) is str and partition in PARTITIONS, 'Unknown partition')
        require(entry['synthetic_independence'] is True and type(entry['family_weight']) is int
                and entry['family_weight'] == 1, 'Invalid experimental weight or provenance')
        # v1 has exactly one scored case per family; later variants need a new
        # protocol and audited weights, not an unnoticed increase in sample size.
        require(entry['family_id'] not in seen_families, 'Repeated scenario family')
        seen_families[entry['family_id']] = partition
        seen_cases.add(entry['case_id'])
        fingerprint = digest(value)
        require(fingerprint == entry['input_sha256'] and fingerprint not in seen_inputs, 'Input drift or duplicate input')
        seen_inputs.add(fingerprint)
        groups = sorted({obs['dependence_group'] for obs in value['observations']})
        require(entry['source_groups'] == groups, 'Provenance group mismatch')
        for group in groups:
            require(group not in seen_groups, 'Provenance crosses families or partitions')
            seen_groups.add(group)
        for obs in value['observations']:
            source = obs['source_id']
            require(source not in seen_sources, 'Source crosses families or partitions')
            seen_sources.add(source)
        cap = value['capability']
        counts[(cap, partition)] += 1
        if partition == 'development':
            support = supports[(cap, result['stratum'])]
            support['families'].add(entry['family_id'])
            support['positive' if truth['valid_observed_assertion'] else 'negative'] += 1
    for cap in CLAIMS:
        for partition, count in PARTITIONS.items():
            require(counts[(cap, partition)] == count, 'Partition count mismatch')
    supplemental = data['supplemental.json']
    keys(supplemental, ('eligibility', 'invalid'))
    require(type(supplemental['eligibility']) is list and len(supplemental['eligibility']) >= 6
            and type(supplemental['invalid']) is list and len(supplemental['invalid']) >= 6,
            'Missing supplemental coverage')
    for case in supplemental['eligibility']:
        keys(case, ('name', 'input', 'expected'))
        keys(case['expected'], ('eligible', 'reason', 'stratum', 'independent_groups'))
        require(type(case['expected']['eligible']) is bool
                and type(case['expected']['independent_groups']) is int, 'Invalid eligibility oracle types')
        require(inspect_input(case['input']) == case['expected'], 'Supplemental eligibility mismatch')
    for case in supplemental['invalid']:
        keys(case, ('name', 'input'))
        try:
            inspect_input(case['input'])
        except AuditError:
            pass
        else:
            raise AuditError('Invalid supplemental input accepted')
    return {'version': VERSION, 'cases': len(inputs), 'families': len(seen_families),
            'partitions': {part: sum(count for (cap, p), count in counts.items() if p == part) for part in PARTITIONS},
            'supplemental': {name: len(cases) for name, cases in supplemental.items()},
            'development_support': {cap + ':' + stratum: {
                'families': len(row['families']), 'positive': row['positive'], 'negative': row['negative'],
                'estimable': len(row['families']) >= 10 and row['positive'] > 0 and row['negative'] > 0}
                for (cap, stratum), row in sorted(supports.items())},
            'fit_performed': False, 'evaluation_metrics_computed': False,
            'freeze_sha256': hashlib.sha256((root / 'freeze.json').read_bytes()).hexdigest()}

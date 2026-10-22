"""Offline synthetic confidence. No policy authority or final evaluation."""
from fractions import Fraction
from pathlib import Path

from .corpus_audit import (CLAIMS, AuditError, audit, digest, inspect_input,
                           keys, load_json, require)

FREEZE = '39c7b3245b5995d783c77b9dcea40b0e3df65c4055618d594cbebc264af2e7a1'
METHOD = 'laplace-pava-rational-v1'
TRUSTED_PROFILE = '72aabc3576404105107093c22a6f69e2af27f65f9eac1ec44c89c8f2cfe86e78'


def rational(value):
    return [value.numerator, value.denominator]


def fraction(value):
    require(type(value) is list and len(value) == 2 and all(type(v) is int for v in value)
            and 0 < value[1] <= 10**12 and 0 <= value[0] <= value[1], 'Invalid profile fraction')
    result = Fraction(*value)
    require(rational(result) == value, 'Noncanonical profile fraction')
    return result


def pava(rows):
    """(x,y,weight) -> block mean knots; pool exact ties before merges."""
    grouped = {}
    for x, y, weight in rows:
        require(isinstance(x, Fraction) and isinstance(y, Fraction) and isinstance(weight, Fraction)
                and 0 <= x <= 1 and 0 <= y <= 1 and weight > 0, 'Invalid isotonic row')
        sy, sw = grouped.get(x, (Fraction(0), Fraction(0)))
        grouped[x] = (sy + y * weight, sw + weight)
    blocks = []
    for x, (sy, sw) in sorted(grouped.items()):
        blocks.append([x * sw, sy, sw])
        while len(blocks) > 1 and blocks[-2][1] / blocks[-2][2] > blocks[-1][1] / blocks[-1][2]:
            b = blocks.pop()
            a = blocks.pop()
            blocks.append([a[i] + b[i] for i in range(3)])
    return [(sx / sw, sy / sw) for sx, sy, sw in blocks]


def interpolate(knots, value):
    require(bool(knots), 'Missing isotonic map')
    if value <= knots[0][0]:
        return knots[0][1]
    for (x0, y0), (x1, y1) in zip(knots, knots[1:]):
        if value <= x1:
            return y0 + (value - x0) * (y1 - y0) / (x1 - x0)
    return knots[-1][1]


def project_training(values, truth, manifest):
    """Called after corpus audit; no evaluation labels leave the projection."""
    views = {'development': [], 'calibration': []}
    for value, label, entry in zip(values, truth, manifest):
        if entry['partition'] in views:
            views[entry['partition']].append({'partition': entry['partition'], 'input': value,
                                             'valid': label['valid_observed_assertion']})
    return views


def training_views(root):
    """Production fit entry: enforce the trusted F2 freeze, not a reseal."""
    root = Path(root)
    require(audit(root)['freeze_sha256'] == FREEZE, 'Untrusted corpus freeze')
    return project_training(*(load_json(root / name) for name in ('inputs.json', 'oracle.json', 'manifest.json')))


def fit(development, calibration):
    counts = {cap + ':' + s: [0, 0] for cap in CLAIMS for s in ('single', 'corroborated')}
    seen_inputs, seen_sources, seen_groups = set(), set(), set()
    for partition, rows in [('development', development), ('calibration', calibration)]:
        require(type(rows) is list, 'Invalid training partition')
        for row in rows:
            keys(row, ('partition', 'input', 'valid'))
            require(row['partition'] == partition and type(row['valid']) is bool, 'Wrong training partition')
            result = inspect_input(row['input'])
            require(result['eligible'], 'Ineligible training input')
            fingerprint = digest(row['input'])
            sources = {obs['source_id'] for obs in row['input']['observations']}
            groups = {obs['dependence_group'] for obs in row['input']['observations']}
            require(fingerprint not in seen_inputs and not sources & seen_sources and not groups & seen_groups,
                    'Repeated or shared training provenance')
            seen_inputs.add(fingerprint)
            seen_sources.update(sources)
            seen_groups.update(groups)
            if partition == 'development':
                counts[row['input']['capability'] + ':' + result['stratum']][int(row['valid'])] += 1
    strata = {}
    for key, (negative, positive) in counts.items():
        supported = positive + negative >= 10 and min(positive, negative) > 0
        strata[key] = {'positive': positive, 'negative': negative,
                       'probability': rational(Fraction(positive + 1, positive + negative + 2)) if supported else None}
    rows, labels = [], set()
    for row in calibration:
        result = inspect_input(row['input'])
        prob = strata[row['input']['capability'] + ':' + result['stratum']]['probability']
        if prob is not None:
            rows.append((fraction(prob), Fraction(int(row['valid'])), Fraction(1)))
            labels.add(row['valid'])
    require(labels == {False, True}, 'Calibration needs both classes')
    total = sum(sum(v) for v in counts.values())
    require(total > 0, 'Missing development data')
    profile = {'version': 's9-experimental-v1', 'method': METHOD, 'freeze_sha256': FREEZE,
               'status': 'SYNTHETIC_FIT_NOT_FINAL_VALIDATED',
               'development_sha256': digest(development), 'calibration_sha256': digest(calibration),
               'baseline': rational(Fraction(sum(v[1] for v in counts.values()), total)),
               'strata': strata, 'knots': [[rational(x), rational(y)] for x, y in pava(rows)],
               'calibration_used': len(rows)}
    return profile | {'profile_sha256': digest(profile)}


def validate_profile(profile, expected_digest=TRUSTED_PROFILE):
    keys(profile, ('version', 'method', 'freeze_sha256', 'status', 'development_sha256',
                   'calibration_sha256', 'baseline', 'strata', 'knots', 'calibration_used', 'profile_sha256'))
    require(profile['version'] == 's9-experimental-v1' and profile['method'] == METHOD
            and profile['freeze_sha256'] == FREEZE
            and profile['status'] == 'SYNTHETIC_FIT_NOT_FINAL_VALIDATED', 'Unsupported profile')
    from .corpus_audit import HEX
    for key in ('development_sha256', 'calibration_sha256', 'profile_sha256'):
        require(type(profile[key]) is str and HEX.fullmatch(profile[key]), 'Invalid profile digest')
    require(digest({k: v for k, v in profile.items() if k != 'profile_sha256'}) == profile['profile_sha256'], 'Profile drift')
    require(profile['profile_sha256'] == expected_digest, 'Untrusted profile digest')
    keys(profile['strata'], (cap + ':' + s for cap in CLAIMS for s in ('single', 'corroborated')))
    for row in profile['strata'].values():
        keys(row, ('positive', 'negative', 'probability'))
        require(all(type(row[k]) is int and 0 <= row[k] <= 180 for k in ('positive', 'negative')), 'Invalid support')
        p, n = row['positive'], row['negative']
        supported = p + n >= 10 and min(p, n) > 0
        require((row['probability'] is not None) == supported, 'Unsupported stratum cannot predict')
        if supported:
            require(fraction(row['probability']) == Fraction(p + 1, p + n + 2), 'Inconsistent Laplace value')
    total = sum(r['positive'] + r['negative'] for r in profile['strata'].values())
    require(total > 0 and fraction(profile['baseline']) == Fraction(sum(r['positive'] for r in profile['strata'].values()), total), 'Invalid baseline')
    require(type(profile['calibration_used']) is int and 2 <= profile['calibration_used'] <= 90, 'Invalid calibration support')
    require(type(profile['knots']) is list and 1 <= len(profile['knots']) <= 90, 'Invalid map')
    knots = []
    for knot in profile['knots']:
        require(type(knot) is list and len(knot) == 2, 'Invalid knot')
        knots.append((fraction(knot[0]), fraction(knot[1])))
    require(all(x0 < x1 and y0 <= y1 for (x0, y0), (x1, y1) in zip(knots, knots[1:])), 'Nonmonotonic map')
    return knots


def predict(value, profile):
    """Pure experimental C; never S/E/P, permissions or current posture."""
    try:
        eligible = inspect_input(value)
    except (AuditError, TypeError, KeyError):
        return {'confidence': None, 'reason': 'INPUT_INVALID'}
    if not eligible['eligible']:
        return {'confidence': None, 'reason': eligible['reason']}
    try:
        knots = validate_profile(profile)
    except (AuditError, TypeError, KeyError, ValueError, OverflowError):
        return {'confidence': None, 'reason': 'PROFILE_INVALID'}
    prob = profile['strata'][value['capability'] + ':' + eligible['stratum']]['probability']
    if prob is None:
        return {'confidence': None, 'reason': 'STRATUM_UNSUPPORTED'}
    return {'confidence': float(interpolate(knots, fraction(prob))), 'reason': None}


def fit_corpus(root):
    views = training_views(root)
    return fit(views['development'], views['calibration'])

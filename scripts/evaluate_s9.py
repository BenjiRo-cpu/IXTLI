"""Frozen S9 final evaluation, offline only; never imported by runtime."""
import argparse
from collections import Counter
from fractions import Fraction
import hashlib
import math
from pathlib import Path

from ixtli.confidence import FREEZE, TRUSTED_PROFILE, fraction, predict, validate_profile
from ixtli.corpus_audit import CLAIMS, audit, canonical, inspect_input, load_json, require

ROOT = Path(__file__).resolve().parents[1]
ADDENDUM = '8bcd9bed3478d325c10e6d490c0bbb42bb6c53ce66764b94d3950d88c3b819e8'


def ratio(n, d):
    return n / d if d else None


def summarize(rows, baseline):
    """Each row has one family; abstentions stay outside score denominators."""
    covered = [r for r in rows if r['probability'] is not None]
    counts = Counter()
    for row in covered:
        positive = row['probability'] >= Fraction(1, 2)
        counts[('t' if positive == row['truth'] else 'f') + ('p' if positive else 'n')] += 1
    tp, fp, tn, fn = (counts[k] for k in ('tp', 'fp', 'tn', 'fn'))
    precision, recall, f1 = ratio(tp, tp+fp), ratio(tp, tp+fn), ratio(2*tp, 2*tp+fp+fn)
    both = {r['truth'] for r in covered} == {False, True}
    applicable = both and all(v is not None for v in (precision, recall, f1))
    model_sum = sum(((r['probability']-int(r['truth']))**2 for r in covered), Fraction())
    base_sum = sum(((baseline-int(r['truth']))**2 for r in covered), Fraction())
    bins = []
    for index in range(10):
        members = [r for r in covered if min(9, int(r['probability']*10)) == index]
        bins.append({'lower': index/10, 'upper': (index+1)/10, 'upper_inclusive': index == 9,
                     'n': len(members),
                     'mean_prediction': float(sum((r['probability'] for r in members), Fraction())/len(members)) if members else None,
                     'positive_fraction': ratio(sum(r['truth'] for r in members), len(members))})
    return {'total': len(rows), 'covered': len(covered), 'abstained': len(rows)-len(covered),
            'coverage': ratio(len(covered), len(rows)),
            'abstention_reasons': dict(sorted(Counter(r['reason'] for r in rows if r['probability'] is None).items())),
            'excluded_positive': sum(r['truth'] for r in rows if r['probability'] is None),
            'excluded_negative': sum(not r['truth'] for r in rows if r['probability'] is None),
            'covered_positive': tp+fn, 'covered_negative': tn+fp,
            'confusion': {'tp': tp, 'fp': fp, 'tn': tn, 'fn': fn},
            'precision': precision, 'recall': recall, 'f1': f1,
            'binary_gate_applicable': applicable,
            'binary_gate_pass': precision >= .90 and recall >= .80 and f1 >= .85 if applicable else None,
            'brier': {'n': len(covered), 'model_sum_squared_error': float(model_sum),
                      'baseline_sum_squared_error': float(base_sum),
                      'model': float(model_sum/len(covered)) if covered else None,
                      'baseline': float(base_sum/len(covered)) if covered else None,
                      'improvement_gate_pass': model_sum < base_sum if covered else None},
            'reliability_bins': bins}


def evaluate(corpus, profile_path, predictor=predict):
    require(hashlib.sha256((ROOT/'docs/requirements/S9_fase_7_adenda_v1.md').read_bytes()).hexdigest() == ADDENDUM,
            'Evaluation addendum drift')
    audited = audit(corpus)
    require(audited['freeze_sha256'] == FREEZE, 'Untrusted corpus freeze')
    profile = load_json(profile_path)
    validate_profile(profile)
    values, manifest = (load_json(corpus/name) for name in ('inputs.json', 'manifest.json'))
    selected = [(v, m) for v, m in zip(values, manifest) if m['partition'] == 'evaluation']
    require(len(selected) == 90, 'Wrong evaluation size')
    # No oracle or manifest is passed to predictor. All predictions precede oracle loading here.
    predictions = [predictor(value, profile) for value, _ in selected]
    for result in predictions:
        p = result['confidence']
        require(p is None or (type(p) in (int, float) and math.isfinite(p) and 0 <= p <= 1), 'Invalid prediction')
        require((p is None) == (result['reason'] is not None), 'Invalid abstention')
    oracle = load_json(corpus/'oracle.json')
    # Manifest input_index is checked by audit; join labels using the input order, never predictor output.
    labels = [label for label, m in zip(oracle, manifest) if m['partition'] == 'evaluation']
    rows = []
    for (value, _), result, label in zip(selected, predictions, labels):
        rows.append({'capability': value['capability'], 'stratum': inspect_input(value)['stratum'],
                     'probability': Fraction(str(result['confidence'])) if result['confidence'] is not None else None,
                     'truth': label['valid_observed_assertion'], 'reason': result['reason']})
    baseline = fraction(profile['baseline'])
    return {'version': 's9-final-evaluation-v1', 'synthetic_only': True,
            'freeze_sha256': FREEZE, 'profile_sha256': TRUSTED_PROFILE, 'addendum_sha256': ADDENDUM,
            'predictor_source_sha256': hashlib.sha256((ROOT/'backend/src/ixtli/confidence.py').read_bytes()).hexdigest(),
            'evaluator_source_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            'baseline_development': float(baseline), 'threshold': .5,
            'overall': summarize(rows, baseline),
            'capabilities': {cap: summarize([r for r in rows if r['capability'] == cap], baseline) for cap in CLAIMS},
            'strata': {cap+':'+s: summarize([r for r in rows if r['capability'] == cap and r['stratum'] == s], baseline)
                       for cap in CLAIMS for s in ('single', 'corroborated')},
            'operational_confidence_enabled': False, 'numeric_rubric_enabled': False,
            'expert_validated': False, 'risk_ranking_validated': False}


def figure(report):
    """Standalone SVG of fixed bins, including explicit empty bins and sample sizes."""
    bins = report['overall']['reliability_bins']
    marks = []
    for i, row in enumerate(bins):
        x = 80+(i+.5)*44
        if row['n']:
            y = 500-440*row['positive_fraction']
            marks.append(f'<circle cx="{80+440*row["mean_prediction"]:.2f}" cy="{y:.2f}" r="6" fill="#7442b5"/>')
        marks.append(f'<text x="{x}" y="525" text-anchor="middle" font-size="11">n={row["n"]}</text>')
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="700" height="650" viewBox="0 0 700 650">'
            '<rect width="700" height="650" fill="white"/><g font-family="sans-serif" fill="#25202e">'
            '<text x="40" y="30" font-size="21">S9 · Confiabilidad sintética final</text>'
            '<text x="40" y="53" font-size="13">90 casos · 10 intervalos fijos · sin reajuste posterior</text>'
            '<path d="M80 60V500H520M80 500L520 60" stroke="#aaa" fill="none"/>'
            + ''.join(marks) + '<text x="180" y="565">Probabilidad estimada → (0 a 1)</text>'
            '<text x="20" y="595">Eje vertical: fracción positiva (0 abajo, 1 arriba). Vacíos: n=0.</text>'
            f'<text x="20" y="620">Cubiertos: {report["overall"]["covered"]}/90. Abstenciones fuera de métricas.</text>'
            '</g></svg>')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    report = evaluate(ROOT/'tests/fixtures/s9/v1', ROOT/'docs/evidence/S9_confidence_profile_v1.json')
    args.output.mkdir(exist_ok=False, parents=True)
    (args.output/'metrics.json').write_bytes(canonical(report)+b'\n')
    (args.output/'reliability.svg').write_text(figure(report), encoding='utf-8')
    print('Frozen evaluation written; product flags unchanged.')

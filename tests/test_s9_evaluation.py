"""Independent arithmetic and predictor-boundary checks; no fitting."""
import importlib.util
from fractions import Fraction as F
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('s9_evaluate', ROOT/'scripts/evaluate_s9.py')
evaluation = importlib.util.module_from_spec(spec)
spec.loader.exec_module(evaluation)


def row(p, truth, reason=None):
    return {'probability': None if p is None else F(p), 'truth': truth, 'reason': reason}


def test_independent_confusion_brier_and_abstention_denominators():
    result = evaluation.summarize([row('1', True), row('0.5', False), row('0.1', False),
                                   row('0.4', True), row(None, True, 'unsupported')], F(1, 2))
    assert result['total'] == 5 and result['covered'] == 4 and result['coverage'] == .8
    assert result['confusion'] == {'tp': 1, 'fp': 1, 'tn': 1, 'fn': 1}
    assert result['precision'] == result['recall'] == result['f1'] == .5
    assert result['brier']['model'] == pytest.approx(.155)
    assert result['brier']['baseline'] == .25
    assert result['brier']['n'] == 4 and result['excluded_positive'] == 1
    assert result['binary_gate_pass'] is False


def test_bins_include_one_and_half_open_boundaries_and_empty_bins():
    result = evaluation.summarize([row('0', False), row('0.1', True), row('1', True)], F(1, 2))
    bins = result['reliability_bins']
    assert len(bins) == 10
    assert [b['n'] for b in bins] == [1, 1, 0, 0, 0, 0, 0, 0, 0, 1]
    assert bins[2]['mean_prediction'] is bins[2]['positive_fraction'] is None
    assert bins[9]['upper_inclusive'] and bins[9]['mean_prediction'] == 1


def test_empty_or_single_class_is_undefined_not_passed():
    for rows in ([], [row(None, True, 'unsupported')], [row('1', True)]):
        result = evaluation.summarize(rows, F(1, 2))
        assert not result['binary_gate_applicable']
        assert result['binary_gate_pass'] is None
    empty = evaluation.summarize([], F(1, 2))
    assert empty['brier']['model'] is empty['brier']['improvement_gate_pass'] is None


def test_oracle_not_loaded_until_all_predictor_calls(monkeypatch):
    # Fabricated 90 inputs, not the frozen evaluation data or labels.
    manifest = [{'partition': 'evaluation'} for _ in range(90)]
    values = [{'capability': 'email_posture'} for _ in range(90)]
    calls = []
    real_load = evaluation.load_json

    def load(path):
        if path.name == 'inputs.json': return values
        if path.name == 'manifest.json': return manifest
        if path.name == 'oracle.json':
            assert len(calls) == 90
            return [{'valid_observed_assertion': bool(i % 2)} for i in range(90)]
        return real_load(path)

    def predictor(value, profile):
        assert set(value) == {'capability'}
        assert profile['profile_sha256'] == evaluation.TRUSTED_PROFILE
        calls.append(True)
        return {'confidence': .6, 'reason': None}

    monkeypatch.setattr(evaluation, 'load_json', load)
    monkeypatch.setattr(evaluation, 'audit', lambda _: {'freeze_sha256': evaluation.FREEZE})
    monkeypatch.setattr(evaluation, 'inspect_input', lambda _: {'stratum': 'single'})
    result = evaluation.evaluate(ROOT, ROOT/'docs/evidence/S9_confidence_profile_v1.json', predictor)
    assert result['overall']['covered'] == 90
    assert not result['operational_confidence_enabled']


@pytest.mark.parametrize('p', [float('nan'), float('inf'), -.1, 1.1, True])
def test_invalid_predictions_are_rejected_before_scoring(monkeypatch, p):
    original = evaluation.load_json
    def load(path):
        if path.name == 'inputs.json': return [{}]*90
        if path.name == 'manifest.json': return [{'partition': 'evaluation'}]*90
        if path.name == 'oracle.json': raise AssertionError('Oracle must not load')
        return original(path)
    monkeypatch.setattr(evaluation, 'load_json', load)
    monkeypatch.setattr(evaluation, 'audit', lambda _: {'freeze_sha256': evaluation.FREEZE})
    with pytest.raises(ValueError, match='Invalid prediction'):
        evaluation.evaluate(ROOT, ROOT/'docs/evidence/S9_confidence_profile_v1.json',
                            lambda *_: {'confidence': p, 'reason': None})

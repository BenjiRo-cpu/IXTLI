"""Explicit offline fit; no prediction on final evaluation rows."""
import argparse
from pathlib import Path
from ixtli.confidence import fit_corpus, validate_profile
from ixtli.corpus_audit import canonical

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--corpus', type=Path, default=Path('tests/fixtures/s9/v1'))
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    profile = fit_corpus(args.corpus)
    validate_profile(profile)
    with args.output.open('xb') as handle:
        handle.write(canonical(profile) + b'\n')
    print('Experimental profile written; no final evaluation performed.')

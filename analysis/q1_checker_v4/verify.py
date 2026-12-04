"""DLV-06/11: regenerate the sealed challenge in scratch and check full outputs.

No original research inputs, workbench imports, credentials or network required.
The formerly unexposed cases are now published development/replay cases.
"""
import argparse
import hashlib
import importlib.abc
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))


def sealed_text_matches(data, original, portable):
    if len(data) == original['bytes'] and hashlib.sha256(data).hexdigest() == original['sha256']:
        return True
    normalized = data.replace(b'\r\n', b'\n')
    return (len(normalized) == portable['bytes'] and
            hashlib.sha256(normalized).hexdigest() == portable['sha256'])


class BlockPrivateImports(importlib.abc.MetaPathFinder):
    def find_spec(self, fullname, path=None, target=None):
        if fullname.split('.')[0] in {'ipops', 'crucis_causal', 'workbench', 'research_workbench'}:
            raise ImportError('source-repository import blocked: ' + fullname)
        return None


def verify():
    blocker = BlockPrivateImports()
    sys.meta_path.insert(0, blocker)
    try:
        import prior_complete
        import shared_complete
        import reference_complete
        seal = json.loads((HERE / 'challenge' / 'seal.json').read_text(encoding='utf8'))
        portable = json.loads((HERE / 'challenge' / 'portable-seal.json').read_text(encoding='utf8'))
        if hashlib.sha256((HERE / 'challenge' / 'seal.json').read_bytes()).hexdigest() != portable['original_seal_sha256']:
            raise ValueError('original seal identity')
        with tempfile.TemporaryDirectory(prefix='q1-v4-challenge-') as scratch:
            root = Path(scratch)
            shutil.copyfile(HERE / 'challenge' / 'construct.py', root / 'construct.py')
            subprocess.run([sys.executable, '-I', '-B', str(root / 'construct.py')],
                           cwd=root, check=True, capture_output=True, timeout=30)
            for name, pin in seal['files'].items():
                data = (root / name).read_bytes()
                if not sealed_text_matches(data, pin, portable['files'][name]):
                    raise ValueError('challenge seal mismatch: ' + name)
            cases = json.loads((root / 'inputs.json').read_text(encoding='utf8'))['cases']
            expected = {x['id']: x for x in
                        json.loads((root / 'expected.json').read_text(encoding='utf8'))['cases']}
            results = {}
            failures = []
            for name, method in [('prior', prior_complete.assess), ('shared', shared_complete.assess),
                                 ('reference', reference_complete.assess)]:
                matched = 0
                for row in cases:
                    gold = expected[row['id']]
                    try:
                        output = method(row['input'])
                        accepted = True
                    except (ValueError, TypeError, KeyError, IndexError):
                        output = None
                        accepted = False
                    ok = accepted == gold['accepted'] and (not accepted or output == gold['output'])
                    matched += int(ok)
                    if not ok:
                        failures.append({'method': name, 'id': row['id'], 'accepted': accepted,
                                         'output': output, 'expected': gold['output']})
                results[name] = {'total': len(cases), 'matched': matched,
                                 'valid': seal['accepted_cases'], 'rejections': seal['rejected_cases']}
            return {'tickets': ['DLV-06', 'DLV-11'], 'methods': results, 'failures': failures,
                    'private_imports': 'blocked', 'binding_tests': 'separate API/unit tests',
                    'transport': 'Original byte seals or exact CRLF-to-LF text pins; values unchanged',
                    'scope': 'Finite-profile conformance, same-model independently constructed cases; '
                             'not native-system reliability, sampling accuracy or human validation.'}
    finally:
        sys.meta_path.remove(blocker)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path)
    args = parser.parse_args()
    result = verify()
    text = json.dumps(result, indent=2) + '\n'
    if args.out:
        args.out.write_text(text, encoding='utf8')
    print(text, end='')
    raise SystemExit(bool(result['failures']))

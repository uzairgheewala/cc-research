"""DLV-06/11: exercise the final calculation quickstart from detached inputs.

No provider, Native learner, private checkout, or original-evidence authentication.
"""
import hashlib
import json
from pathlib import Path, PurePosixPath
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
PAPER = ROOT / 'docs/paper/final'


def copy_inputs(source, destination):
    manifest = json.loads((source / 'calculation-files.json').read_text(encoding='utf-8'))
    names = manifest['files']
    if len(names) != len(set(names)):
        raise ValueError('duplicate calculation input')
    for name in names:
        rel = PurePosixPath(name)
        if rel.is_absolute() or '..' in rel.parts or '\\' in name:
            raise ValueError('unsafe calculation input')
        if name in {'numbers.tex', 'bounds.tex'}:
            raise ValueError('generated output is not a first-checkout input')
        original = source / name
        target = destination / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(original, target)
    shutil.copyfile(source / 'calculation-files.json', destination / 'calculation-files.json')
    return names


def main():
    with tempfile.TemporaryDirectory(prefix='q1-calculations-') as tmp:
        detached = Path(tmp)
        names = copy_inputs(PAPER, detached)
        before = {n: hashlib.sha256((detached / n).read_bytes()).hexdigest() for n in names}
        receipts = []
        for options in (['--initialize'], []):
            run = subprocess.run([sys.executable, '-I', '-B', 'check.py', *options],
                                 cwd=detached, capture_output=True, text=True, encoding='utf-8')
            if run.returncode:
                sys.stderr.write(run.stderr)
                return run.returncode
            receipts.append(json.loads(run.stdout))
        if any(hashlib.sha256((detached / n).read_bytes()).hexdigest() != pin
               for n, pin in before.items()):
            raise ValueError('initialization changed a scientific/source input')
        print(json.dumps({'status': 'passed', 'input_files': len(names),
                          'initialized_missing_outputs': True, 'read_only_recheck': True,
                          'scientific_inputs_unchanged': True,
                          'assigned_datasets': receipts[-1]['assigned_datasets'],
                          'scope': 'detached calculation quickstart; no Native or raw-source reproduction'}))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())

"""DLV-06/08/11: verify the released Q1 report and source without TeX or model calls.

This verifies bound bytes and source correspondence, not scientific authority,
original provider collection, or an independent visual/scientific review.
"""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path, PurePosixPath
import zipfile

ROOT = Path(__file__).resolve().parents[1]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def local(root, name):
    part = PurePosixPath(name)
    if part.is_absolute() or '..' in part.parts or '\\' in name:
        raise ValueError('unsafe relative release path')
    target = root.joinpath(*part.parts).resolve()
    if not target.is_relative_to(root.resolve()):
        raise ValueError('release path escapes root')
    return target


def verify(root=ROOT):
    descriptor = json.loads((root/'docs/Q1_REPORT_RELEASE.json').read_text(encoding='utf-8'))
    release = local(root, descriptor['directory'])
    if digest(release/'manifest.json') != descriptor['manifest_sha256']:
        raise ValueError('report release manifest differs')
    manifest = json.loads((release/'manifest.json').read_text(encoding='utf-8'))
    for name, pin in manifest['artifacts'].items():
        if digest(local(release, name)) != pin['sha256']:
            raise ValueError('released artifact differs: '+name)
    if not (release/'report.pdf').read_bytes().startswith(b'%PDF-'):
        raise ValueError('released report is not a PDF')
    paper = root/'docs/paper/final'
    for name, pin in manifest['canonical_source_files'].items():
        if digest(local(paper, name)) != pin:
            raise ValueError('canonical source differs from release: '+name)
    with zipfile.ZipFile(release/'overleaf-source.zip') as archive:
        names = archive.namelist()
        if len(names) != len(set(names)) or set(names) != set(manifest['source_zip_members']):
            raise ValueError('source ZIP member inventory differs')
        for name in names:
            local(paper, name)
            raw = archive.read(name)
            if hashlib.sha256(raw).hexdigest() != manifest['source_zip_members'][name]:
                raise ValueError('source ZIP member differs: '+name)
            if name in manifest['canonical_source_files'] and raw != local(paper, name).read_bytes():
                raise ValueError('source ZIP/canonical bytes differ: '+name)
    runtime = json.loads((paper/'runtime-metadata.json').read_text(encoding='utf-8'))
    if runtime['response_model'] != 'gpt-6.1-terra-2026-10-26' or runtime['actual_request_count'] != 40:
        raise ValueError('runtime metadata binding differs')
    macros = (paper/'macros.tex').read_text(encoding='utf-8')
    for key in ('temperature', 'max_completion_tokens'):
        expected = '\\csname rtmeta@'+key+'\\endcsname{'+str(runtime[key])+'}'
        if expected not in macros:
            raise ValueError('runtime display differs: '+key)
    return {'status': 'passed', 'pdf_sha256': manifest['artifacts']['report.pdf']['sha256'],
            'source_zip_sha256': manifest['artifacts']['overleaf-source.zip']['sha256'],
            'pages': manifest['build']['pages'], 'source_files': len(manifest['canonical_source_files']),
            'source_zip_members': len(manifest['source_zip_members']),
            'scope': 'released bytes, canonical source and recorded build/review bindings; no TeX, provider or Native execution',
            'submitted': False, 'submission_status': 'not established by this verifier'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, help='optional new receipt; never overwrite')
    args = parser.parse_args()
    if args.out and args.out.exists():
        parser.error('receipt exists; choose a new --out path')
    result = verify()
    result['checked_utc'] = datetime.now(timezone.utc).isoformat()
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        with args.out.open('x', encoding='utf-8') as stream:
            json.dump(result, stream, indent=2)
            stream.write('\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()

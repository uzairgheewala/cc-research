"""DLV-11: release binding rejects corruption, traversal and source drift."""
import importlib.util
import json
from pathlib import Path
import shutil
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('report_release',ROOT/'tools/verify_final_report.py')
release=importlib.util.module_from_spec(spec)
spec.loader.exec_module(release)

class ReportReleaseTests(unittest.TestCase):
    def fixture(self):
        tmp=tempfile.TemporaryDirectory();self.addCleanup(tmp.cleanup)
        root=Path(tmp.name)
        desc=json.loads((ROOT/'docs/Q1_REPORT_RELEASE.json').read_text())
        folder=ROOT/desc['directory']
        manifest=json.loads((folder/'manifest.json').read_text())
        paths=['docs/Q1_REPORT_RELEASE.json',*[str((folder/n).relative_to(ROOT)) for n in manifest['artifacts']],
               str((folder/'manifest.json').relative_to(ROOT)),
               *['docs/paper/final/'+n for n in manifest['canonical_source_files']]]
        for n in paths:
            target=root/n;target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(ROOT/n,target)
        return root,root/desc['directory']

    def test_valid_detached_release(self):
        root,_=self.fixture();self.assertEqual(release.verify(root)['status'],'passed')

    def test_corrupted_pdf_rejected(self):
        root,folder=self.fixture();(folder/'report.pdf').write_bytes(b'%PDF-corrupt')
        with self.assertRaisesRegex(ValueError,'artifact differs'):release.verify(root)

    def test_source_drift_rejected(self):
        root,_=self.fixture();(root/'docs/paper/final/abstract-report.tex').write_text('changed')
        with self.assertRaisesRegex(ValueError,'canonical source differs'):release.verify(root)

    def test_manifest_and_path_tampering_rejected(self):
        root,folder=self.fixture();(folder/'manifest.json').write_text('{}')
        with self.assertRaisesRegex(ValueError,'manifest differs'):release.verify(root)
        for name in ('../outside','/outside','C:\\outside'):
            with self.subTest(name=name),self.assertRaises(ValueError):release.local(root,name)

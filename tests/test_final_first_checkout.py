"""DLV-06/11: first-checkout setup must not erase stale scientific output."""
import importlib.util
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('final_ci', ROOT / 'tools/check_final_ci.py')
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class FirstCheckout(unittest.TestCase):
    def run_check(self, root, *options):
        return subprocess.run([sys.executable, '-I', '-B', 'check.py', *options], cwd=root,
                              capture_output=True, text=True, encoding='utf-8', timeout=60)

    def test_missing_outputs_need_explicit_initialization(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            module.copy_inputs(module.PAPER, root)
            self.assertNotEqual(self.run_check(root).returncode, 0)
            self.assertFalse((root / 'numbers.tex').exists())
            self.assertEqual(self.run_check(root, '--initialize').returncode, 0)
            self.assertEqual(self.run_check(root).returncode, 0)

    def test_initialization_rejects_stale_output_without_partial_writes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            module.copy_inputs(module.PAPER, root)
            stale = b'% deliberately stale output\n'
            (root / 'bounds.tex').write_bytes(stale)
            result = self.run_check(root, '--initialize')
            self.assertNotEqual(result.returncode, 0)
            self.assertIn('stale generated bounds.tex', result.stderr)
            self.assertEqual((root / 'bounds.tex').read_bytes(), stale)
            self.assertFalse((root / 'numbers.tex').exists())


if __name__ == '__main__':
    unittest.main()

"""The commit gate must inspect staged bytes and leave unstaged work untouched."""
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

SPEC = importlib.util.spec_from_file_location("commit_gate", Path(__file__).resolve().parents[1] / "tools/commit_gate.py")
GATE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(GATE)


class StagedTreeGate(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="commit-gate-test-", dir=os.environ.get("MILESTONE_TEMP_DIR"))
        self.addCleanup(self.temp.cleanup)
        self.repo = Path(self.temp.name) / "sample"
        self.repo.mkdir()
        self.git("init", "--quiet")
        (self.repo / "check.py").write_text(
            "from pathlib import Path\nassert Path('value.txt').read_text() == 'good'\n", encoding="utf-8")
        (self.repo / ".commit-policy.json").write_text(json.dumps({"version": 1,
            "checks": [["{python}", "-B", "check.py"]]}), encoding="utf-8")

    def git(self, *args):
        return subprocess.check_output(["git", "-C", str(self.repo), *args], stderr=subprocess.DEVNULL,
                                       env=GATE.git_environment())

    def stage(self, value):
        (self.repo / "value.txt").write_text(value, encoding="utf-8")
        self.git("add", "--", ".commit-policy.json", "check.py", "value.txt")

    def test_unstaged_fix_cannot_hide_bad_staged_bytes(self):
        self.stage("bad")
        (self.repo / "value.txt").write_text("good", encoding="utf-8")
        with self.assertRaises(subprocess.CalledProcessError):
            GATE.validate(self.repo)
        self.assertEqual(self.git("show", ":value.txt"), b"bad")

    def test_unstaged_work_does_not_contaminate_good_staged_bytes(self):
        self.stage("good")
        (self.repo / "value.txt").write_text("unfinished", encoding="utf-8")
        index_before = self.git("write-tree")
        GATE.validate(self.repo)
        self.assertEqual(index_before, self.git("write-tree"))
        self.assertEqual((self.repo / "value.txt").read_text(), "unfinished")

    def test_policy_is_read_from_index(self):
        self.stage("bad")
        (self.repo / ".commit-policy.json").write_text(json.dumps({"version": 1, "checks": []}), encoding="utf-8")
        with self.assertRaises(subprocess.CalledProcessError):
            GATE.validate(self.repo)

    def test_absolute_archive_paths_are_rejected(self):
        from unittest.mock import patch
        import io
        import zipfile
        stream = io.BytesIO()
        with zipfile.ZipFile(stream, "w") as archive:
            archive.writestr("../escape.txt", "bad")
        with patch.object(GATE, "git", side_effect=[b"tree", stream.getvalue()]):
            with self.assertRaises(ValueError):
                GATE.extract_index(self.repo, self.repo / "export")

    def test_hook_repository_context_is_not_inherited_by_fixture_checks(self):
        from unittest.mock import patch
        check = ("import os, subprocess\n"
                 "from pathlib import Path\n"
                 "assert not any(k in os.environ for k in ('GIT_DIR','GIT_WORK_TREE','GIT_INDEX_FILE','GIT_CONFIG_COUNT'))\n"
                 "subprocess.run(['git','init','--bare','--quiet','fixture.git'],check=True)\n"
                 "assert Path('value.txt').read_text() == 'good'\n")
        (self.repo / "check.py").write_text(check, encoding="utf-8")
        self.stage("good")
        before = self.git("write-tree")
        with patch.dict(os.environ, {"GIT_DIR": str(self.repo / ".git"),
                                    "GIT_WORK_TREE": str(self.repo),
                                    "GIT_INDEX_FILE": str(self.repo / ".git/index"),
                                    "GIT_CONFIG_COUNT": "0"}):
            GATE.validate(self.repo)
        self.assertEqual(self.git("config", "--local", "core.bare").strip(), b"false")
        self.assertEqual(self.git("write-tree"), before)


if __name__ == "__main__":
    unittest.main()

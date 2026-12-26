"""Run with python3 tests/test_package.py from a Git checkout."""

import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class PackageTest(unittest.TestCase):
    def setUp(self) -> None:
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.repo = Path(temp.name)
        self.run_cmd("git", "clone", "--quiet", "--no-tags", "--no-hardlinks", str(ROOT), ".")
        self.run_cmd("git", "update-ref", "refs/remotes/upstream/master", "HEAD~1")

    def run_cmd(self, *args: str) -> str:
        return subprocess.check_output(args, cwd=self.repo, text=True).strip()

    def test_head_version(self) -> None:
        self.run_cmd("git", "tag", "1.2.3", "HEAD~1")
        self.run_cmd("git", "tag", "9.9.9", "HEAD")
        commit = self.run_cmd("git", "rev-parse", "--short", "HEAD")
        info = self.run_cmd("makepkg", "--printsrcinfo")
        self.assertIn("pkgname = libskk", info)
        self.assertIn(f"pkgver = 1.2.3.r1.g{commit}\n", info)

    def test_missing_tag(self) -> None:
        result = subprocess.run(
            ["makepkg", "--printsrcinfo"], cwd=self.repo, capture_output=True, text=True
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("git fetch upstream --tags", result.stderr)

    def test_extract_only_head(self) -> None:
        self.run_cmd("git", "tag", "1.2.3", "HEAD~1")
        source = self.repo / "libskk/state.vala"
        committed = source.read_bytes()
        source.write_text("uncommitted")
        (self.repo / "untracked").touch()
        self.run_cmd("makepkg", "--nobuild", "--nodeps")
        tree = self.repo / "src" / self.run_cmd("git", "rev-parse", "HEAD")
        self.assertEqual((tree / "libskk/state.vala").read_bytes(), committed)
        self.assertFalse((tree / "untracked").exists())
        self.assertEqual(source.read_text(), "uncommitted")


if __name__ == "__main__":
    unittest.main()

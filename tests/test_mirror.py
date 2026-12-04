import os
import tempfile
import unittest
from pathlib import Path

from packaging.version import Version

import mirror


class MirrorTest(unittest.TestCase):
    def test_tag_normalizes_to_pypi_version(self):
        self.assertEqual(Version("0.1.0-alpha.1"), Version("0.1.0a1"))

    def test_pyproject_pins_pypi_version(self):
        content = 'dependencies = [\n    "nagi-sql==0.1.0a1",\n]\n'
        updated = mirror.replace_pyproject_toml(content, Version("0.2.0"))
        self.assertIn('"nagi-sql==0.2.0"', updated)

    def test_readme_rev_uses_tag_name(self):
        content = (
            "Mirrored nagi SQL [`v0.1.0-alpha.1`](x).\n"
            "  rev: v0.1.0\n"
            'rev = "v0.1.0-alpha.1"\n'
        )
        updated = mirror.replace_readme_md(content, Version("0.2.0"), "v0.2.0")
        self.assertNotIn("alpha", updated)
        self.assertEqual(updated.count("v0.2.0"), 3)

    def test_prerelease_updates_only_pyproject(self):
        pin, rev = self._update("0.2.0a1", "v0.2.0-alpha.1", False)
        self.assertEqual((pin, rev), ("0.2.0a1", "v0.1.0"))

    def test_stable_updates_pyproject_and_readme(self):
        pin, rev = self._update("0.2.0", "v0.2.0", True)
        self.assertEqual((pin, rev), ("0.2.0", "v0.2.0"))

    def _update(self, version, tag, is_stable):
        cwd = os.getcwd()
        with tempfile.TemporaryDirectory() as tmp:
            os.chdir(tmp)
            try:
                Path("pyproject.toml").write_text('"nagi-sql==0.1.0a1"\n')
                Path("README.md").write_text("  rev: v0.1.0\n")
                mirror.update_version_in_files(Version(version), tag, is_stable)
                pin = Path("pyproject.toml").read_text().split("==")[1].split('"')[0]
                rev = Path("README.md").read_text().split("rev: ")[1].strip()
                return pin, rev
            finally:
                os.chdir(cwd)


if __name__ == "__main__":
    unittest.main()

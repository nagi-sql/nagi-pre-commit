import unittest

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
            "  rev: v0.1.0-alpha.1\n"
            'rev = "v0.1.0-alpha.1"\n'
        )
        updated = mirror.replace_readme_md(content, Version("0.2.0"), "v0.2.0")
        self.assertNotIn("alpha", updated)
        self.assertEqual(updated.count("v0.2.0"), 3)


if __name__ == "__main__":
    unittest.main()

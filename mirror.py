# /// script
# requires-python = ">=3.12"
# dependencies = [
#     "packaging",
# ]
# ///
import argparse
import json
import re
import subprocess
import urllib.request
from pathlib import Path

from packaging.version import Version

PYPI_URL = "https://pypi.org/pypi/nagi-sql/json"
PYPI_RELEASE_URL_BASE = "https://pypi.org/project/nagi-sql"
NAGI_RELEASE_URL_BASE = "https://github.com/nagi-sql/nagi-sql/releases/tag"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "version", help="nagi SQL version tag to mirror, for example v0.1.0-alpha.1"
    )
    args = parser.parse_args()

    tag_name = args.version
    if not tag_name.startswith("v"):
        tag_name = f"v{tag_name}"

    version = Version(tag_name.removeprefix("v"))

    print(f"Version to mirror: {tag_name}")
    published = fetch_published_versions()
    if version not in published:
        raise ValueError(f"nagi-sql {version} is not published on PyPI")
    # Only stable versions get a GitHub release (with notes) and a README bump.
    # Pre-releases (alpha, beta, rc) get a tag so that `rev` can pin them, nothing else.
    is_stable = not version.is_prerelease
    stable = {v for v in published if not v.is_prerelease}
    is_latest = is_stable and version == max(stable)
    latest_option = "--latest" if is_latest else "--latest=false"

    tag_exists = ref_exists(f"refs/tags/{tag_name}")
    has_release = release_exists(tag_name) if is_stable else True
    if tag_exists and has_release:
        if is_latest:
            print(f"Marking existing release {tag_name} as latest.")
            subprocess.run(["gh", "release", "edit", tag_name, "--latest"], check=True)
        else:
            print(f"{tag_name} is already mirrored. Nothing to do.")
        return

    if tag_exists:
        print(f"Tag {tag_name} already exists. Skipping commit and tag creation.")
    else:
        paths = update_version_in_files(version, tag_name, is_stable)

        subprocess.run(["git", "add", *paths], check=True)
        if has_staged_changes():
            subprocess.run(["git", "commit", "-m", f"nagi SQL {tag_name}"], check=True)
        else:
            print("Version files are already up to date.")

        subprocess.run(["git", "tag", tag_name], check=True)
        subprocess.run(["git", "push", "origin", "HEAD:refs/heads/main"], check=True)
        subprocess.run(["git", "push", "origin", f"refs/tags/{tag_name}"], check=True)

    if not is_stable:
        print(f"{tag_name} is a pre-release. Tagged without a GitHub release.")
        return

    command = [
        "gh",
        "release",
        "create",
        tag_name,
        "--title",
        tag_name,
        "--notes",
        # The notes only point at the matching nagi SQL release; the changes are described there.
        (
            f"This release is synchronized with "
            f"[nagi SQL {tag_name}]({NAGI_RELEASE_URL_BASE}/{tag_name}). "
            f"It pins nagi-sql=={version} from PyPI. "
            f"See the nagi SQL release notes for the changes."
        ),
        "--verify-tag",
        latest_option,
    ]
    subprocess.run(command, check=True)


def ref_exists(ref: str) -> bool:
    result = subprocess.run(
        ["git", "ls-remote", "--exit-code", "origin", ref],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        check=False,
    )
    if result.returncode == 0:
        return True
    if result.returncode == 2:
        return False
    result.check_returncode()
    raise AssertionError("unreachable")


def release_exists(tag_name: str) -> bool:
    result = subprocess.run(
        ["gh", "release", "view", tag_name],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        check=False,
    )
    if result.returncode == 0:
        return True
    if result.returncode == 1:
        return False
    result.check_returncode()
    raise AssertionError("unreachable")


def has_staged_changes() -> bool:
    result = subprocess.run(["git", "diff", "--cached", "--quiet"], check=False)
    if result.returncode == 0:
        return False
    if result.returncode == 1:
        return True
    result.check_returncode()
    raise AssertionError("unreachable")


def fetch_published_versions() -> set[Version]:
    with urllib.request.urlopen(PYPI_URL) as response:
        releases = json.load(response)["releases"]
    # A version with no files is yanked-empty or reserved, so it cannot be installed.
    return {Version(v) for v, files in releases.items() if files}


def replace_pyproject_toml(content: str, version: Version) -> str:
    return re.sub(r'"nagi-sql==.*"', f'"nagi-sql=={version}"', content)


def replace_readme_md(content: str, version: Version, tag_name: str) -> str:
    content = re.sub(r"rev: v\S+", f"rev: {tag_name}", content)
    content = re.sub(r'rev = "v[^"]+"', f'rev = "{tag_name}"', content)
    return re.sub(
        r"Mirrored nagi SQL .+",
        lambda _: (
            f"Mirrored nagi SQL [`{tag_name}`]({PYPI_RELEASE_URL_BASE}/{version}/)."
        ),
        content,
    )


def update_version_in_files(
    version: Version, tag_name: str, is_stable: bool
) -> tuple[str, ...]:
    pyproject = Path("pyproject.toml")
    pyproject.write_text(replace_pyproject_toml(pyproject.read_text(), version))
    if not is_stable:
        return ("pyproject.toml",)
    readme = Path("README.md")
    readme.write_text(replace_readme_md(readme.read_text(), version, tag_name))
    return ("pyproject.toml", "README.md")


if __name__ == "__main__":
    main()

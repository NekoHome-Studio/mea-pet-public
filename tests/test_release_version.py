"""Release version gate: static source reads, canonical tags and dependency-free CLI."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scripts.check_release_version import (  # noqa: E402
    read_source_version,
    validate_release,
)

SCRIPT = ROOT / "scripts" / "check_release_version.py"


@pytest.mark.parametrize(
    ("version", "prerelease"),
    [
        ("0.0.0", False),
        ("1.7.0", False),
        ("12.30.400", False),
        ("1.7.0a0", True),
        ("1.7.0a1", True),
        ("1.7.0b12", True),
        ("1.7.0rc1", True),
        ("1.7.0rc10", True),
    ],
)
def test_validate_release_accepts_canonical_versions(version, prerelease):
    assert validate_release(f"v{version}", version) == (version, prerelease)


@pytest.mark.parametrize(
    "tag",
    [
        "", "1.7.0", "V1.7.0", "vv1.7.0", "v1", "v1.7", "v1.7.0.1",
        "v01.7.0", "v1.07.0", "v1.7.00", "v1.7.0a01", "v1.7.0b00",
        "v1.7.0rc01", "v1.7.0a", "v1.7.0b", "v1.7.0rc", "v1.7.0RC1",
        "v1.7.0-alpha1", "v1.7.0-rc.1", "v1.7.0c1", "v1.7.0rc1b2",
        "v1.7.0.dev1", "v1.7.0dev1", "v1.7.0rc1.dev1",
        "v1.7.0.post1", "v1.7.0post1", "v1.7.0+local", "v1!1.7.0",
        " v1.7.0", "v1.7.0 ", "v1.7.0\n", "v1.7.0\r\n",
        "v1.7.0\nprerelease=false", "v1.7.0\t", "v1.7.0\x00",
        "v１.7.0", "v1.٧.0", "v-1.7.0", "v+1.7.0",
    ],
)
def test_validate_release_rejects_malformed_or_nonrelease_tags(tag):
    with pytest.raises(ValueError, match="Invalid release tag"):
        validate_release(tag, tag.removeprefix("v"))


@pytest.mark.parametrize(
    "source_version",
    ["1.6.3", "1.7.0.dev1", "1.7.0rc1", "v1.7.0", "1.7.0\n", " 1.7.0"],
)
def test_validate_release_requires_exact_source_version(source_version):
    with pytest.raises(ValueError, match="Version mismatch"):
        validate_release("v1.7.0", source_version)


def test_candidate_tag_requires_candidate_source_version():
    with pytest.raises(ValueError, match="Version mismatch"):
        validate_release("v1.7.0rc1", "1.7.0")


@pytest.mark.parametrize(
    "source",
    [
        '__version__ = "1.7.0"\n',
        '__version__: str = "1.7.0"\n',
        'def helper():\n    __version__ = "ignored"\n__version__ = "1.7.0"\n',
    ],
)
def test_read_source_version_reads_only_top_level_literal(tmp_path, source):
    path = tmp_path / "source.py"
    path.write_text(source, encoding="utf-8")
    assert read_source_version(path) == "1.7.0"


def test_read_source_version_never_executes_source(tmp_path):
    marker = tmp_path / "executed.txt"
    source = tmp_path / "source.py"
    source.write_text(
        "from pathlib import Path\n"
        f"Path({str(marker)!r}).write_text('executed')\n"
        "import nonexistent_release_check_dependency\n"
        'raise RuntimeError("source must not execute")\n'
        '__version__ = "1.7.0rc1"\n',
        encoding="utf-8",
    )
    assert read_source_version(source) == "1.7.0rc1"
    assert not marker.exists()


@pytest.mark.parametrize(
    "source",
    [
        "",
        'def helper():\n    __version__ = "1.7.0"\n',
        'if True:\n    __version__ = "1.7.0"\n',
        '__version__ = "1.7.0"\n__version__ = "1.7.0"\n',
        '__version__ = "1.7.0"\n__version__: str = "1.7.1"\n',
        '__version__, other = ("1.7.0", None)\n',
        '__version__ = "1.7.0"\n__version__, other = ("1.7.1", None)\n',
        '__version__ = str("1.7.0")\n',
        '__version__ = "1.7." + "0"\n',
        '__version__ = f"1.7.0"\n',
        '__version__ = b"1.7.0"\n',
        "__version__ = 170\n",
        "__version__: str\n",
        '__version__ += "1.7.0"\n',
        '__version__ = "1.7.0"\n__version__ += "rc1"\n',
        '__version__ = "1.7.0\n',
    ],
)
def test_read_source_version_rejects_missing_ambiguous_or_dynamic_values(tmp_path, source):
    path = tmp_path / "source.py"
    path.write_text(source, encoding="utf-8")
    with pytest.raises(ValueError, match="source.py"):
        read_source_version(path)


def test_read_source_version_explains_missing_file(tmp_path):
    with pytest.raises(ValueError, match="Cannot read source version"):
        read_source_version(tmp_path / "missing.py")


def _run_cli(tmp_path, *args, script=SCRIPT):
    return subprocess.run(
        [sys.executable, "-S", str(script), *map(str, args)],
        cwd=tmp_path, capture_output=True, text=True, encoding="utf-8", timeout=15,
    )


@pytest.mark.parametrize(("version", "prerelease"), [("1.7.0", "false"), ("1.7.0rc1", "true")])
def test_cli_runs_without_site_packages_and_appends_github_outputs(tmp_path, version, prerelease):
    source = tmp_path / "source.py"
    source.write_text(
        f'import nonexistent_release_check_dependency\n__version__ = "{version}"\n',
        encoding="utf-8",
    )
    output = tmp_path / "github-output.txt"
    existing = b"existing=kept\r\n"
    output.write_bytes(existing)
    result = _run_cli(
        tmp_path, f"v{version}", "--source", source, "--github-output", output,
    )
    expected = f"version={version}\nprerelease={prerelease}\n"
    assert result.returncode == 0, result.stderr
    assert result.stdout == expected
    assert result.stderr == ""
    assert output.read_bytes() == existing + expected.encode("utf-8")


def test_cli_default_source_is_relative_to_script_not_working_directory(tmp_path):
    repository = tmp_path / "repository"
    script = repository / "scripts" / SCRIPT.name
    script.parent.mkdir(parents=True)
    script.write_bytes(SCRIPT.read_bytes())
    source = repository / "meapet" / "__init__.py"
    source.parent.mkdir()
    source.write_text('__version__ = "1.7.0"\n', encoding="utf-8")
    result = _run_cli(tmp_path, "v1.7.0", script=script)
    assert result.returncode == 0, result.stderr
    assert result.stdout == "version=1.7.0\nprerelease=false\n"


@pytest.mark.parametrize("already_exists", [False, True])
@pytest.mark.parametrize(
    ("tag", "source_text", "reason"),
    [
        ("v1.7.0\n", '__version__ = "1.7.0"\n', "Invalid release tag"),
        ("v1.7.0", '__version__ = "1.7.0.dev1"\n', "Version mismatch"),
        ("v1.7.0", '__version__ = version_factory()\n', "literal string"),
        ("v1.7.0", None, "Cannot read source version"),
    ],
)
def test_cli_validation_failure_does_not_touch_github_output(
    tmp_path, already_exists, tag, source_text, reason,
):
    source = tmp_path / "source.py"
    if source_text is not None:
        source.write_text(source_text, encoding="utf-8")
    output = tmp_path / "github-output.txt"
    existing = b"existing=untouched\r\n"
    if already_exists:
        output.write_bytes(existing)
    result = _run_cli(tmp_path, tag, "--source", source, "--github-output", output)
    assert result.returncode != 0
    assert result.stdout == ""
    assert "Release version check failed:" in result.stderr
    assert reason in result.stderr
    if already_exists:
        assert output.read_bytes() == existing
    else:
        assert not output.exists()


def test_cli_reports_output_write_error(tmp_path):
    source = tmp_path / "source.py"
    source.write_text('__version__ = "1.7.0"\n', encoding="utf-8")
    result = _run_cli(tmp_path, "v1.7.0", "--source", source, "--github-output", tmp_path)
    assert result.returncode != 0
    assert result.stdout == ""
    assert "Release version check failed:" in result.stderr

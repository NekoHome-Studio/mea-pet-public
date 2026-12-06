"""Validate a release tag against the source version before installing dependencies.

Only the Python standard library is used. The application package is never imported.
"""

from __future__ import annotations

import argparse
import ast
import re
import sys
from pathlib import Path

_NUMBER = r"(?:0|[1-9][0-9]*)"
_RELEASE_TAG = re.compile(
    rf"v(?P<version>{_NUMBER}\.{_NUMBER}\.{_NUMBER}"
    rf"(?P<prerelease>(?:a|b|rc){_NUMBER})?)"
)
_DEFAULT_SOURCE = Path(__file__).resolve().parents[1] / "meapet" / "__init__.py"


def read_source_version(path: Path) -> str:
    """Read exactly one top-level literal __version__ assignment without execution."""
    try:
        source = path.read_text(encoding="utf-8-sig")
        tree = ast.parse(source, filename=str(path))
    except (OSError, UnicodeError, SyntaxError) as exc:
        raise ValueError(f"Cannot read source version from {path}: {exc}") from exc

    values: list[ast.expr | None] = []
    for statement in tree.body:
        if isinstance(statement, ast.Assign):
            for target in statement.targets:
                for name in ast.walk(target):
                    if (
                        isinstance(name, ast.Name)
                        and name.id == "__version__"
                        and isinstance(name.ctx, ast.Store)
                    ):
                        values.append(statement.value if name is target else None)
        elif isinstance(statement, ast.AnnAssign):
            if isinstance(statement.target, ast.Name) and statement.target.id == "__version__":
                values.append(statement.value)
        elif isinstance(statement, ast.AugAssign):
            if isinstance(statement.target, ast.Name) and statement.target.id == "__version__":
                raise ValueError(
                    f"{path}: __version__ must be a literal string assignment, not augmented"
                )

    if len(values) != 1:
        raise ValueError(
            f"{path}: expected exactly one top-level __version__ assignment; "
            f"found {len(values)}"
        )
    value = values[0]
    if not isinstance(value, ast.Constant) or not isinstance(value.value, str):
        raise ValueError(f"{path}: __version__ must be a literal string")
    return value.value


def validate_release(tag: str, source_version: str) -> tuple[str, bool]:
    """Return (version, prerelease) for an exact canonical tag/source match."""
    match = _RELEASE_TAG.fullmatch(tag) if isinstance(tag, str) else None
    if match is None:
        raise ValueError(
            f"Invalid release tag {tag!r}: expected vMAJOR.MINOR.PATCH with an "
            "optional aN, bN or rcN suffix; numbers must not have leading zeros "
            "and dev/post/local/epoch versions are not allowed"
        )
    version = match.group("version")
    if source_version != version:
        raise ValueError(
            f"Version mismatch: tag {tag!r} requires source __version__={version!r}, "
            f"but found {source_version!r}"
        )
    return version, match.group("prerelease") is not None


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tag", help="Release tag, e.g. v1.7.0 or v1.7.0rc1")
    parser.add_argument(
        "--source", type=Path, default=_DEFAULT_SOURCE,
        help="Python source containing __version__ (default: repository meapet/__init__.py)",
    )
    parser.add_argument(
        "--github-output", type=Path,
        help="Append version and prerelease outputs to this file after validation",
    )
    args = parser.parse_args(argv)
    try:
        version, prerelease = validate_release(args.tag, read_source_version(args.source))
        outputs = f"version={version}\nprerelease={str(prerelease).lower()}\n"
        if args.github_output is not None:
            with args.github_output.open("a", encoding="utf-8", newline="\n") as output:
                output.write(outputs)
    except (OSError, ValueError) as exc:
        print(f"Release version check failed: {exc}", file=sys.stderr)
        return 1
    print(outputs, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

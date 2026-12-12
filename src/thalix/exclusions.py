"""Decide which changed files are left out of the review (the changeset context).

Exclusion is deterministic on purpose: it uses only paths, git's own binary
markers, `.gitattributes`, and file headers. No LLM is involved, so the same
diff always yields the same result and the reason is always recorded.

Manifests (pyproject.toml, package.json, ...) are never excluded: they state
the human's intent about dependencies. Lockfiles are excluded because they are
machine-resolved and mostly noise for code review; dependency changes are a
separate concern.
"""

from __future__ import annotations

import tomllib
from collections.abc import Callable
from dataclasses import dataclass
from fnmatch import fnmatch
from pathlib import Path, PurePosixPath


@dataclass(frozen=True)
class ExclusionConfig:
    """Glob patterns per exclusion category. Each field is one reason code."""

    lockfile: tuple[str, ...]
    generated_dir: tuple[str, ...]
    minified: tuple[str, ...]
    generated_code: tuple[str, ...]


def default_config() -> ExclusionConfig:
    return ExclusionConfig(
        lockfile=(
            "uv.lock",
            "package-lock.json",
            "yarn.lock",
            "pnpm-lock.yaml",
            "poetry.lock",
        ),
        generated_dir=(
            "dist/*",
            "build/*",
            "node_modules/*",
            "__pycache__/*",
        ),
        minified=(
            "*.min.js",
            "*.min.css",
            "*.map",
        ),
        generated_code=(
            "*.pb.go",
            "*_pb2.py",
            "*.generated.*",
        ),
    )


def load_config(path: Path) -> ExclusionConfig:
    """Load overrides from a TOML file's `[exclusions]` table.

    A category present in the file replaces its defaults entirely; it is not
    merged. Replacing keeps the effective list easy to reason about: what you
    see in the file is exactly what applies. A missing file means defaults.
    Malformed TOML raises ValueError naming the file, so a typo is never
    silently ignored.
    """
    defaults = default_config()
    if not path.exists():
        return defaults

    try:
        with path.open("rb") as f:
            data = tomllib.load(f)
    except tomllib.TOMLDecodeError as exc:
        raise ValueError(f"Malformed TOML in {path}: {exc}") from exc

    exclusions = data.get("exclusions")
    if not isinstance(exclusions, dict):
        return defaults

    def _get_tuple(key: str, fallback: tuple[str, ...]) -> tuple[str, ...]:
        if key not in exclusions:
            return fallback
        val = exclusions[key]
        if isinstance(val, list):
            return tuple(str(item) for item in val)
        return fallback

    return ExclusionConfig(
        lockfile=_get_tuple("lockfile", defaults.lockfile),
        generated_dir=_get_tuple("generated_dir", defaults.generated_dir),
        minified=_get_tuple("minified", defaults.minified),
        generated_code=_get_tuple("generated_code", defaults.generated_code),
    )


def is_binary_diff(section: str) -> bool:
    """Return True if a diff section is binary, judged from git's own markers.

    We rely on git's output instead of sniffing file bytes: git already made
    that decision, and the diff text is the only input this layer receives.
    """
    for line in section.splitlines():
        if line == "GIT binary patch":
            return True
        if line.startswith("Binary files ") and line.endswith(" differ"):
            return True
    return False


def _matches_pattern(path: str, pattern: str) -> bool:
    """Match a pattern against the whole path, the basename, or any trailing subpath.

    Trailing subpaths let a pattern such as `dist/*` match `packages/a/dist/x.js`
    without the user writing a leading `**/`. Note that fnmatch's `*` also
    crosses `/`, so `dist/*` matches anything below `dist/`.
    """
    posix = PurePosixPath(path)
    basename = posix.name
    if fnmatch(path, pattern) or fnmatch(basename, pattern):
        return True
    parts = posix.parts
    for i in range(1, len(parts)):
        subpath = "/".join(parts[i:])
        if fnmatch(subpath, pattern):
            return True
    return False


def _matches_any(path: str, patterns: tuple[str, ...]) -> bool:
    return any(_matches_pattern(path, pattern) for pattern in patterns)


def exclusion_reason(
    path: str,
    *,
    binary: bool,
    linguist_generated: bool,
    header: str,
    config: ExclusionConfig,
) -> str | None:
    """Return the reason a file is excluded, or None if it stays in the review.

    Checks run in a fixed order and the first match wins. The strongest signals
    come first: a binary file or an explicit `linguist-generated` mark, and an
    in-file marker such as "DO NOT EDIT" (the author said so). Path patterns
    come last, since they are guesses from the name alone. This way the
    reported reason is the most specific one available.
    """
    if binary:
        return "binary"
    if linguist_generated:
        return "linguist_generated"
    if "DO NOT EDIT" in header or "Code generated" in header:
        return "generated_marker"
    if _matches_any(path, config.lockfile):
        return "lockfile"
    if _matches_any(path, config.generated_dir):
        return "generated_dir"
    if _matches_any(path, config.minified):
        return "minified"
    if _matches_any(path, config.generated_code):
        return "generated_code"
    return None


def parse_linguist_generated(gitattributes_text: str) -> Callable[[str], bool]:
    """Build a predicate from `.gitattributes` lines marked `linguist-generated`.

    Follows the same convention GitHub uses, so repositories that already
    declare generated files are respected without extra configuration.
    Limitation: git's last-matching-line precedence is not implemented. A later
    `linguist-generated=false` line does not cancel an earlier match.
    """
    patterns: list[str] = []
    for raw_line in gitattributes_text.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split()
        if len(parts) < 2:
            continue
        pattern = parts[0]
        attrs = parts[1:]
        if "linguist-generated=false" in attrs:
            continue
        if "linguist-generated" in attrs or "linguist-generated=true" in attrs:
            patterns.append(pattern)

    def _is_generated(path: str) -> bool:
        basename = PurePosixPath(path).name
        return any(fnmatch(path, pat) or fnmatch(basename, pat) for pat in patterns)

    return _is_generated

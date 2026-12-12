"""Parse unified diffs into a lossless, deterministic changeset context.

This module belongs to the changeset context layer. It is completely
deterministic and involves no LLM: the same diff text always produces the same
structure and exclusion decisions. Output is lossless for included files.

Known limitation: `.gitattributes` is not available from the diff text alone,
so `linguist-generated` attributes are not applied here.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from thalix.changeset.exclusion import (
    ExclusionConfig,
    default_config,
    exclusion_reason,
    is_binary_diff,
)

_DIFF_HEADER_RE = re.compile(r"^diff --git a/(?P<old>.+) b/(?P<new>.+)$")
_HUNK_HEADER_RE = re.compile(r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@")


@dataclass(frozen=True)
class Line:
    """A single line within a diff hunk, preserving old and new line numbers."""

    type: str
    old_line: int | None
    new_line: int | None
    text: str


@dataclass(frozen=True)
class Hunk:
    """A contiguous block of changes within a file diff."""

    old_start: int
    old_count: int
    new_start: int
    new_count: int
    lines: tuple[Line, ...]


@dataclass(frozen=True)
class FileDiff:
    """Parsed diff representation for a single file."""

    path: str
    old_path: str | None
    status: str
    binary: bool
    hunks: tuple[Hunk, ...]
    additions: int
    deletions: int


def _split_sections(text: str) -> list[str]:
    """Split unified diff text into per-file sections at `diff --git` lines."""
    sections: list[str] = []
    current: list[str] = []
    for line in text.splitlines():
        if line.startswith("diff --git "):
            if current:
                sections.append("\n".join(current))
                current = []
        if current or line.startswith("diff --git "):
            current.append(line)
    if current:
        sections.append("\n".join(current))
    return sections


def _parse_section(section: str) -> FileDiff:
    """Parse a single `diff --git` section into a FileDiff."""
    lines = section.splitlines()
    header_match = _DIFF_HEADER_RE.match(lines[0])
    if not header_match:
        raise ValueError(f"Unparseable diff header: {lines[0]!r}")

    path = header_match.group("new")
    old_path: str | None = None
    status = "modified"
    rename_from: str | None = None
    rename_to: str | None = None

    for line in lines[1:]:
        if line.startswith("@@"):
            break
        if line.startswith("new file mode "):
            status = "added"
        elif line.startswith("deleted file mode "):
            status = "deleted"
        elif line.startswith("rename from "):
            rename_from = line[len("rename from ") :]
        elif line.startswith("rename to "):
            rename_to = line[len("rename to ") :]

    if rename_from is not None and rename_to is not None:
        status = "renamed"
        old_path = rename_from
        path = rename_to

    binary = is_binary_diff(section)
    if binary:
        return FileDiff(
            path=path,
            old_path=old_path,
            status=status,
            binary=True,
            hunks=(),
            additions=0,
            deletions=0,
        )

    hunks: list[Hunk] = []
    additions = 0
    deletions = 0
    idx = 1
    while idx < len(lines):
        line = lines[idx]
        if not line.startswith("@@"):
            idx += 1
            continue

        hunk_match = _HUNK_HEADER_RE.match(line)
        if not hunk_match:
            raise ValueError(f"Unparseable hunk header: {line!r}")

        old_start = int(hunk_match.group(1))
        old_count = int(hunk_match.group(2)) if hunk_match.group(2) is not None else 1
        new_start = int(hunk_match.group(3))
        new_count = int(hunk_match.group(4)) if hunk_match.group(4) is not None else 1

        old_line = old_start
        new_line = new_start
        hunk_lines: list[Line] = []
        idx += 1

        while idx < len(lines) and not lines[idx].startswith("@@"):
            body_line = lines[idx]
            idx += 1
            if body_line.startswith("\\"):
                # Git emits "\ No newline at end of file" metadata; it is not a file line.
                continue
            if body_line.startswith(" "):
                hunk_lines.append(
                    Line(type="context", old_line=old_line, new_line=new_line, text=body_line[1:])
                )
                old_line += 1
                new_line += 1
            elif body_line.startswith("+"):
                hunk_lines.append(
                    Line(type="add", old_line=None, new_line=new_line, text=body_line[1:])
                )
                new_line += 1
                additions += 1
            elif body_line.startswith("-"):
                hunk_lines.append(
                    Line(type="delete", old_line=old_line, new_line=None, text=body_line[1:])
                )
                old_line += 1
                deletions += 1

        hunks.append(
            Hunk(
                old_start=old_start,
                old_count=old_count,
                new_start=new_start,
                new_count=new_count,
                lines=tuple(hunk_lines),
            )
        )

    return FileDiff(
        path=path,
        old_path=old_path,
        status=status,
        binary=False,
        hunks=tuple(hunks),
        additions=additions,
        deletions=deletions,
    )


def parse_unified_diff(text: str) -> list[FileDiff]:
    """Parse unified diff text into an ordered list of FileDiff objects.

    Preserves the exact file and hunk order from the input so downstream
    changeset serialization is deterministic.
    """
    return [_parse_section(section) for section in _split_sections(text)]


def _header_for_exclusion(file_diff: FileDiff) -> str:
    """Extract up to 5 context/add lines from the first hunk for marker checks."""
    if not file_diff.hunks:
        return ""
    header_lines: list[str] = []
    for line in file_diff.hunks[0].lines:
        if line.type in ("context", "add"):
            header_lines.append(line.text)
            if len(header_lines) == 5:
                break
    return "\n".join(header_lines)


def build_changeset(
    text: str,
    *,
    repo: str | None,
    pr: int | None,
    config: ExclusionConfig | None = None,
) -> dict[str, object]:
    """Build a schema-v1 changeset dictionary from unified diff text.

    Applies deterministic exclusion rules and preserves all hunks and lines
    for included files without summarization.
    """
    effective_config = default_config() if config is None else config
    parsed_files = parse_unified_diff(text)

    included_files: list[dict[str, object]] = []
    excluded_files: list[dict[str, str]] = []
    total_additions = 0
    total_deletions = 0

    for file_diff in parsed_files:
        header = _header_for_exclusion(file_diff)
        reason = exclusion_reason(
            file_diff.path,
            binary=file_diff.binary,
            linguist_generated=False,
            header=header,
            config=effective_config,
        )
        if reason is not None:
            excluded_files.append({"path": file_diff.path, "reason": reason})
            continue

        total_additions += file_diff.additions
        total_deletions += file_diff.deletions
        included_files.append(
            {
                "path": file_diff.path,
                "old_path": file_diff.old_path,
                "status": file_diff.status,
                "hunks": [
                    {
                        "old_start": hunk.old_start,
                        "old_count": hunk.old_count,
                        "new_start": hunk.new_start,
                        "new_count": hunk.new_count,
                        "lines": [
                            {
                                "type": line.type,
                                "old_line": line.old_line,
                                "new_line": line.new_line,
                                "text": line.text,
                            }
                            for line in hunk.lines
                        ],
                    }
                    for hunk in file_diff.hunks
                ],
            }
        )

    return {
        "schema_version": "1",
        "target": {
            "repo": repo,
            "pr": pr,
            "base": None,
            "head": None,
        },
        "summary": {
            "files": len(included_files),
            "additions": total_additions,
            "deletions": total_deletions,
            "excluded_files": len(excluded_files),
        },
        "files": included_files,
        "excluded": excluded_files,
    }

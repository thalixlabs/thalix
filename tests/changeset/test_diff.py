"""Tests for unified diff parsing and changeset building."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from thalix.changeset.diff import Line, build_changeset, parse_unified_diff

FIXTURES_DIR = Path(__file__).resolve().parent.parent / "fixtures" / "changeset"


def test_parse_added_modified_deleted_renamed_binary() -> None:
    diff_text = "\n".join(
        [
            "diff --git a/added.py b/added.py",
            "new file mode 100644",
            "--- /dev/null",
            "+++ b/added.py",
            "@@ -0,0 +1 @@",
            "+x = 1",
            "diff --git a/mod.py b/mod.py",
            "--- a/mod.py",
            "+++ b/mod.py",
            "@@ -1 +1 @@",
            "-a = 1",
            "+a = 2",
            "diff --git a/gone.py b/gone.py",
            "deleted file mode 100644",
            "--- a/gone.py",
            "+++ /dev/null",
            "@@ -1 +0,0 @@",
            "-old = 1",
            "diff --git a/old.py b/new.py",
            "rename from old.py",
            "rename to new.py",
            "--- a/old.py",
            "+++ b/new.py",
            "@@ -1 +1 @@",
            "-v = 1",
            "+v = 2",
            "diff --git a/img.png b/img.png",
            "Binary files a/img.png and b/img.png differ",
        ]
    )

    files = parse_unified_diff(diff_text)
    assert len(files) == 5

    added, modified, deleted, renamed, binary = files
    assert (
        added.path,
        added.old_path,
        added.status,
        added.binary,
        added.additions,
        added.deletions,
    ) == (
        "added.py",
        None,
        "added",
        False,
        1,
        0,
    )
    assert (
        modified.path,
        modified.old_path,
        modified.status,
        modified.binary,
        modified.additions,
        modified.deletions,
    ) == (
        "mod.py",
        None,
        "modified",
        False,
        1,
        1,
    )
    assert (
        deleted.path,
        deleted.old_path,
        deleted.status,
        deleted.binary,
        deleted.additions,
        deleted.deletions,
    ) == (
        "gone.py",
        None,
        "deleted",
        False,
        0,
        1,
    )
    assert (
        renamed.path,
        renamed.old_path,
        renamed.status,
        renamed.binary,
        renamed.additions,
        renamed.deletions,
    ) == (
        "new.py",
        "old.py",
        "renamed",
        False,
        1,
        1,
    )
    assert (
        binary.path,
        binary.old_path,
        binary.status,
        binary.binary,
        binary.hunks,
        binary.additions,
        binary.deletions,
    ) == (
        "img.png",
        None,
        "modified",
        True,
        (),
        0,
        0,
    )


def test_parse_omitted_counts_and_line_numbers() -> None:
    diff_text = "\n".join(
        [
            "diff --git a/f.py b/f.py",
            "--- a/f.py",
            "+++ b/f.py",
            "@@ -3 +3 @@",
            " keep",
            "-old",
            "+new",
        ]
    )

    files = parse_unified_diff(diff_text)
    hunk = files[0].hunks[0]
    assert (hunk.old_start, hunk.old_count, hunk.new_start, hunk.new_count) == (3, 1, 3, 1)
    assert hunk.lines == (
        Line(type="context", old_line=3, new_line=3, text="keep"),
        Line(type="delete", old_line=4, new_line=None, text="old"),
        Line(type="add", old_line=None, new_line=4, text="new"),
    )


def test_parse_skips_no_newline_marker() -> None:
    diff_text = "\n".join(
        [
            "diff --git a/f.py b/f.py",
            "--- a/f.py",
            "+++ b/f.py",
            "@@ -1 +1 @@",
            "-old",
            "\\ No newline at end of file",
            "+new",
            "\\ No newline at end of file",
        ]
    )

    files = parse_unified_diff(diff_text)
    assert files[0].additions == 1
    assert files[0].deletions == 1
    assert len(files[0].hunks[0].lines) == 2


def test_parse_invalid_hunk_header_raises() -> None:
    diff_text = "\n".join(
        [
            "diff --git a/f.py b/f.py",
            "--- a/f.py",
            "+++ b/f.py",
            "@@ invalid @@",
        ]
    )

    with pytest.raises(ValueError, match="hunk header"):
        parse_unified_diff(diff_text)


def test_build_changeset_excludes_lockfile_and_counts_only_included() -> None:
    diff_text = "\n".join(
        [
            "diff --git a/src/a.py b/src/a.py",
            "--- a/src/a.py",
            "+++ b/src/a.py",
            "@@ -1 +1 @@",
            "-a = 1",
            "+a = 2",
            "diff --git a/uv.lock b/uv.lock",
            "--- a/uv.lock",
            "+++ b/uv.lock",
            "@@ -1 +1 @@",
            "-rev = 1",
            "+rev = 2",
            "+extra = 3",
        ]
    )

    result = build_changeset(diff_text, repo="owner/repo", pr=1)
    assert result["excluded"] == [{"path": "uv.lock", "reason": "lockfile"}]
    assert len(result["files"]) == 1  # type: ignore[arg-type]
    assert result["summary"] == {
        "files": 1,
        "additions": 1,
        "deletions": 1,
        "excluded_files": 1,
    }


def test_build_changeset_deterministic_and_key_order() -> None:
    diff_text = (FIXTURES_DIR / "sample_pr.diff").read_text(encoding="utf-8")
    first = build_changeset(diff_text, repo="owner/name", pr=7)
    second = build_changeset(diff_text, repo="owner/name", pr=7)
    assert first == second
    assert list(first.keys()) == ["schema_version", "target", "summary", "files", "excluded"]


def test_build_changeset_matches_golden_file() -> None:
    diff_text = (FIXTURES_DIR / "sample_pr.diff").read_text(encoding="utf-8")
    expected = json.loads((FIXTURES_DIR / "sample_pr.expected.json").read_text(encoding="utf-8"))
    actual = json.loads(
        json.dumps(
            build_changeset(diff_text, repo="owner/name", pr=7), indent=2, ensure_ascii=False
        )
    )
    assert actual == expected

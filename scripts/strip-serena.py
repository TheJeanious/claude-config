#!/usr/bin/env python3
"""Strip Serena MCP references from synced agent/skill/rule files.

This repo (~/.claude) does not have the Serena MCP server installed. The
upstream repo it syncs from does, so every synced file must have Serena
references removed before it lands here. This script replaces the ad hoc
regex that used to live in skills/sync-claude/SKILL.md Phase 4.

Usage:
    strip-serena.py FILE...            # edit files in place, exit 0
    strip-serena.py --check FILE...    # report residue, no edits

    * In-place mode prints ``stripped: <path> (<n> changes)`` for every
      file that was modified, then exits 0.
    * --check mode makes no edits. It exits 0 if no file contains
      "serena" (case-insensitive) outside the allowed contexts, or exits
      1 and prints ``residue: <path>:<line>`` for every offending line.

Allowed contexts (ignored by --check, and never rewritten by strip mode):
    * text inside HTML comments (``<!-- ... -->``)
    * files under docs/fleet/, docs/nist-ai-rmf/, skills/sync-claude/,
      and scripts/ -- these describe the stripping process itself or are
      historical records, not files that need stripping.

Stdlib only. Python 3.11+.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

# ---------------------------------------------------------------------------
# Frontmatter tools:/disallowedTools:/allowed-tools: line stripping
# ---------------------------------------------------------------------------

_TOOLS_KEY_RE = re.compile(r"^(tools|disallowedTools|allowed-tools):\s*(.*)$")
_YAML_KEY_RE = re.compile(r"^[\w-]+:\s")
_SERENA_ENTRY_RE = re.compile(r"mcp__serena__\w+")


def _collect_continuation(lines: list[str], start: int) -> tuple[list[str], int]:
    """Collect indented YAML continuation lines following a tools: key."""
    parts: list[str] = []
    i = start
    while (
        i < len(lines)
        and lines[i][:1] in (" ", "\t")
        and not _YAML_KEY_RE.match(lines[i].strip())
    ):
        parts.append(lines[i].strip())
        i += 1
    return parts, i


def _strip_tools_value(value: str) -> tuple[str, int]:
    """Remove mcp__serena__* entries from a comma-separated tools value."""
    entries = [e.strip() for e in value.split(",") if e.strip()]
    kept = [e for e in entries if not _SERENA_ENTRY_RE.fullmatch(e)]
    return ", ".join(kept), len(entries) - len(kept)


def _strip_frontmatter_tools(frontmatter: str) -> tuple[str, int]:
    """Strip Serena entries from tools-like keys in a frontmatter block."""
    lines = frontmatter.split("\n")
    out: list[str] = []
    changes = 0
    i = 0
    while i < len(lines):
        match = _TOOLS_KEY_RE.match(lines[i])
        if not match:
            out.append(lines[i])
            i += 1
            continue
        key, first_value = match.group(1), match.group(2)
        continuation, next_i = _collect_continuation(lines, i + 1)
        value = " ".join([first_value, *continuation]).strip()
        new_value, n = _strip_tools_value(value)
        changes += n
        out.append(f"{key}: {new_value}")
        i = next_i
    return "\n".join(out), changes


# ---------------------------------------------------------------------------
# Fixed phrase rewrites
# ---------------------------------------------------------------------------

_FIXED_PHRASES: tuple[tuple[re.Pattern[str], str], ...] = (
    (
        re.compile(
            r"Serena MCP navigation for subagents"
            r"(?:; ast-grep for structural searches)?"
        ),
        "code navigation for subagents; ast-grep for structural searches",
    ),
    (
        re.compile(re.escape("Serena's find_symbol / find_referencing_symbols")),
        "ast-grep",
    ),
    (re.compile(re.escape("Serena MCP tools")), "Grep/Glob and ast-grep"),
    (re.compile(re.escape("Serena or ast-grep")), "ast-grep"),
)


def _apply_fixed_phrases(text: str) -> tuple[str, int]:
    total = 0
    for pattern, replacement in _FIXED_PHRASES:
        text, n = pattern.subn(replacement, text)
        total += n
    return text, total


# ---------------------------------------------------------------------------
# Serena-exclusive paragraph / bullet removal
# ---------------------------------------------------------------------------

_BULLET_START_RE = re.compile(r"^[-*]\s")
_CODE_SPAN_RE = re.compile(r"`([A-Za-z][\w./-]*)`")
_PARAGRAPH_START_RE = re.compile(
    r"(?i)^when the serena mcp server is connected\b"
)
_LEADING_MARKER_RE = re.compile(r"^[-*\d.\s]+")


def _is_serena_bullet(line: str) -> bool:
    """True if a bullet's only recommended tool(s) are mcp__serena__*."""
    stripped = line.strip()
    if not _BULLET_START_RE.match(stripped):
        return False
    if "mcp__serena__" not in stripped:
        return False
    code_spans = _CODE_SPAN_RE.findall(stripped)
    if not code_spans:
        return True
    return all(span.startswith("mcp__serena__") for span in code_spans)


def _is_serena_paragraph_start(line: str) -> bool:
    stripped = _LEADING_MARKER_RE.sub("", line.strip())
    return bool(_PARAGRAPH_START_RE.match(stripped))


def _remove_serena_blocks(text: str) -> tuple[str, int]:
    """Remove Serena-exclusive bullets and paragraphs from body text."""
    lines = text.split("\n")
    out: list[str] = []
    removed = 0
    i, n = 0, len(lines)
    while i < n:
        line = lines[i]
        if _is_serena_bullet(line):
            removed += 1
            i += 1
            continue
        if _is_serena_paragraph_start(line):
            removed += 1
            i += 1
            while i < n and lines[i].strip() != "":
                i += 1
            if i < n and lines[i].strip() == "" and out and out[-1].strip() == "":
                i += 1
            continue
        out.append(line)
        i += 1
    return "\n".join(out), removed


# ---------------------------------------------------------------------------
# Top-level text (markdown/other) transform
# ---------------------------------------------------------------------------

_FRONTMATTER_RE = re.compile(r"^(---\n.*?\n---\n)", re.DOTALL)
_HTML_COMMENT_RE = re.compile(r"<!--.*?-->", re.DOTALL)


def strip_text(content: str) -> tuple[str, int]:
    """Strip Serena references from a markdown/text file's content."""
    fm_match = _FRONTMATTER_RE.match(content)
    if fm_match:
        frontmatter, changes = _strip_frontmatter_tools(fm_match.group(1))
        body = content[fm_match.end():]
    else:
        frontmatter, body, changes = "", content, 0

    segments = _HTML_COMMENT_RE.split(body)
    comments = _HTML_COMMENT_RE.findall(body)
    new_segments: list[str] = []
    for idx, segment in enumerate(segments):
        segment, n1 = _apply_fixed_phrases(segment)
        segment, n2 = _remove_serena_blocks(segment)
        changes += n1 + n2
        new_segments.append(segment)
        if idx < len(comments):
            new_segments.append(comments[idx])
    return frontmatter + "".join(new_segments), changes


# ---------------------------------------------------------------------------
# JSON permission array stripping
# ---------------------------------------------------------------------------

_JSON_SERENA_LINE_RE = re.compile(r'^(?P<indent>\s*)"mcp__serena__[\w*]+"(?:,)?\s*$')


def _fix_trailing_commas(lines: list[str]) -> list[str]:
    for i in range(len(lines) - 1):
        current = lines[i].rstrip()
        following = lines[i + 1].lstrip()
        if current.endswith(",") and following[:1] in ("]", "}"):
            lines[i] = current[:-1]
    return lines


def strip_json(content: str) -> tuple[str, int]:
    """Remove mcp__serena__* elements from JSON permission arrays."""
    lines = content.split("\n")
    kept = [line for line in lines if not _JSON_SERENA_LINE_RE.match(line)]
    changes = len(lines) - len(kept)
    if changes == 0:
        return content, 0
    return "\n".join(_fix_trailing_commas(kept)), changes


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

_ALLOWED_DIR_MARKERS = (
    "docs/fleet/",
    "docs/nist-ai-rmf/",
    "skills/sync-claude/",
    "scripts/",
)


def _is_allowed_context_file(path: Path) -> bool:
    posix = path.as_posix()
    return any(marker in posix for marker in _ALLOWED_DIR_MARKERS)


def _html_comment_line_numbers(content: str) -> set[int]:
    lines: set[int] = set()
    for match in _HTML_COMMENT_RE.finditer(content):
        start = content.count("\n", 0, match.start()) + 1
        end = content.count("\n", 0, match.end()) + 1
        lines.update(range(start, end + 1))
    return lines


def strip_file(path: Path) -> int:
    """Strip Serena references from a file in place. Returns change count."""
    original = path.read_text(encoding="utf-8")
    if path.suffix == ".json":
        new_content, changes = strip_json(original)
    else:
        new_content, changes = strip_text(original)
    if changes > 0 and new_content != original:
        path.write_text(new_content, encoding="utf-8")
        print(f"stripped: {path} ({changes} changes)")
    return changes


def check_file(path: Path) -> list[str]:
    """Return residue: lines for any disallowed Serena mention in path."""
    if _is_allowed_context_file(path):
        return []
    content = path.read_text(encoding="utf-8")
    comment_lines = _html_comment_line_numbers(content)
    residues: list[str] = []
    for lineno, line in enumerate(content.split("\n"), start=1):
        if lineno in comment_lines:
            continue
        if "serena" in line.lower():
            residues.append(f"residue: {path}:{lineno}")
    return residues


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    check_mode = "--check" in args
    files = [Path(a) for a in args if a != "--check"]
    if not files:
        print("usage: strip-serena.py [--check] FILE...", file=sys.stderr)
        return 2
    if check_mode:
        residues: list[str] = []
        for file_path in files:
            residues.extend(check_file(file_path))
        for residue in residues:
            print(residue)
        return 1 if residues else 0
    for file_path in files:
        strip_file(file_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

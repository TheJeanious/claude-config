"""Tests for scripts/strip-serena.py.

Runs under pytest (``python3 -m pytest -q scripts/test_strip_serena.py``)
or standalone (``python3 scripts/test_strip_serena.py``) since the target
module's filename contains a hyphen and can't be imported directly; tests
drive it as a subprocess, exactly as later sync tooling will.
"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent / "strip-serena.py"


def _run(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        capture_output=True,
        text=True,
        check=False,
    )


def _write(directory: Path, name: str, content: str) -> Path:
    path = directory / name
    path.write_text(content, encoding="utf-8")
    return path


def test_tools_line_serena_start_middle_end() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        content = (
            "---\n"
            "name: sample\n"
            "tools: mcp__serena__find_symbol, Read, mcp__serena__list_dir, "
            "Write, mcp__serena__rename_symbol\n"
            "---\n"
            "Body text.\n"
        )
        path = _write(Path(tmp), "agent.md", content)
        result = _run(str(path))
        assert result.returncode == 0
        assert "stripped:" in result.stdout
        assert "(3 changes)" in result.stdout
        new_content = path.read_text(encoding="utf-8")
        assert "tools: Read, Write\n" in new_content
        assert "mcp__serena__" not in new_content


def test_disallowed_tools_and_allowed_tools_keys() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        content = (
            "---\n"
            "name: sample\n"
            "disallowedTools: Write, mcp__serena__rename_symbol, Edit\n"
            "allowed-tools: Read, mcp__serena__find_symbol\n"
            "---\n"
            "Body.\n"
        )
        path = _write(Path(tmp), "skill.md", content)
        _run(str(path))
        new_content = path.read_text(encoding="utf-8")
        assert "disallowedTools: Write, Edit\n" in new_content
        assert "allowed-tools: Read\n" in new_content


def test_frontmatter_multiline_continuation_collapsed() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        content = (
            "---\n"
            "name: sample\n"
            "tools: Read, Grep, Glob, mcp__serena__find_symbol,\n"
            "  mcp__serena__get_symbols_overview,\n"
            "  mcp__serena__list_dir\n"
            "disallowedTools: Write, Edit, Bash\n"
            "---\n"
            "Body.\n"
        )
        path = _write(Path(tmp), "agent.md", content)
        _run(str(path))
        new_content = path.read_text(encoding="utf-8")
        assert "tools: Read, Grep, Glob\n" in new_content
        assert "mcp__serena__" not in new_content


def test_required_rules_lsp_line_rewrite() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        content = (
            "## Required Rules\n\n"
            "- `lsp.md` — Serena MCP navigation for subagents\n"
            "- `lsp.md` — Serena MCP navigation for subagents; "
            "ast-grep for structural searches\n"
        )
        path = _write(Path(tmp), "rules.md", content)
        _run(str(path))
        new_content = path.read_text(encoding="utf-8")
        expected_line = (
            "`lsp.md` — code navigation for subagents; "
            "ast-grep for structural searches"
        )
        assert new_content.count(expected_line) == 2
        assert "serena" not in new_content.lower()


def test_serena_only_paragraph_removed_neighbors_kept() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        content = (
            "First paragraph stays as-is.\n\n"
            "When the serena MCP server is connected, always prefer its\n"
            "symbol tools before falling back to grep.\n\n"
            "Third paragraph also stays as-is.\n"
        )
        path = _write(Path(tmp), "body.md", content)
        _run(str(path))
        new_content = path.read_text(encoding="utf-8")
        assert "First paragraph stays as-is." in new_content
        assert "Third paragraph also stays as-is." in new_content
        assert "serena" not in new_content.lower()


def test_serena_only_bullet_removed() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        content = (
            "Recommended tools:\n"
            "- Use `Read` for file contents.\n"
            "- Use `mcp__serena__find_symbol` for symbol lookup.\n"
            "- Use `Write` for edits.\n"
        )
        path = _write(Path(tmp), "body.md", content)
        _run(str(path))
        new_content = path.read_text(encoding="utf-8")
        assert "Use `Read`" in new_content
        assert "Use `Write`" in new_content
        assert "mcp__serena__" not in new_content


def test_mixed_paragraph_preserved() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        content = (
            "This project uses Serena and Grep together for navigation, "
            "picking whichever fits the task.\n"
        )
        path = _write(Path(tmp), "body.md", content)
        before = path.read_text(encoding="utf-8")
        result = _run(str(path))
        after = path.read_text(encoding="utf-8")
        assert before == after
        assert "changes" not in result.stdout


def test_json_array_element_removal_valid_json() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        payload = {
            "permissions": {
                "allow": [
                    "mcp__serena__list_dir",
                    "Read(**)",
                    "mcp__serena__find_symbol",
                    "Write(**)",
                    "mcp__serena__rename_symbol",
                ]
            }
        }
        text = json.dumps(payload, indent=2) + "\n"
        path = _write(Path(tmp), "settings.json", text)
        result = _run(str(path))
        assert result.returncode == 0
        new_content = path.read_text(encoding="utf-8")
        parsed = json.loads(new_content)
        assert parsed["permissions"]["allow"] == ["Read(**)", "Write(**)"]


def test_idempotent_second_run_no_changes() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        content = (
            "---\n"
            "tools: Read, mcp__serena__find_symbol, Write\n"
            "---\n"
            "- `lsp.md` — Serena MCP navigation for subagents\n"
        )
        path = _write(Path(tmp), "agent.md", content)
        _run(str(path))
        once = path.read_text(encoding="utf-8")
        second = _run(str(path))
        twice = path.read_text(encoding="utf-8")
        assert once == twice
        assert "stripped:" not in second.stdout


def test_check_exit_codes_and_residue_line() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        clean = _write(Path(tmp), "clean.md", "No mentions here.\n")
        dirty = _write(
            Path(tmp), "dirty.md", "Line one.\nUses serena for lookups.\n"
        )
        clean_result = _run("--check", str(clean))
        assert clean_result.returncode == 0
        dirty_result = _run("--check", str(dirty))
        assert dirty_result.returncode == 1
        assert f"residue: {dirty}:2" in dirty_result.stdout


def test_check_ignores_allowed_dirs_and_html_comments() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        scripts_dir = Path(tmp) / "scripts"
        scripts_dir.mkdir()
        allowed = _write(
            scripts_dir, "notes.md", "This script strips serena mentions.\n"
        )
        commented = _write(
            Path(tmp),
            "commented.md",
            "Visible text.\n<!-- historical: used serena here -->\nMore.\n",
        )
        allowed_result = _run("--check", str(allowed))
        assert allowed_result.returncode == 0
        commented_result = _run("--check", str(commented))
        assert commented_result.returncode == 0


def test_no_serena_file_byte_identical() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        content = "---\nname: sample\ntools: Read, Write\n---\nJust prose.\n"
        path = _write(Path(tmp), "agent.md", content)
        before = path.read_bytes()
        result = _run(str(path))
        after = path.read_bytes()
        assert before == after
        assert "stripped:" not in result.stdout


_TEST_FUNCTIONS = [
    obj
    for name, obj in list(globals().items())
    if name.startswith("test_") and callable(obj)
]


def _run_all() -> int:
    failures: list[str] = []
    for test_func in _TEST_FUNCTIONS:
        try:
            test_func()
        except AssertionError as exc:
            failures.append(f"FAIL: {test_func.__name__}: {exc}")
        else:
            print(f"PASS: {test_func.__name__}")
    for failure in failures:
        print(failure)
    print(f"\n{len(_TEST_FUNCTIONS) - len(failures)}/{len(_TEST_FUNCTIONS)} passed")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(_run_all())

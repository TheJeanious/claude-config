#!/usr/bin/env bash
# project-init.sh — Initialize memory for the current project.
# Runs as an async UserPromptSubmit hook; all operations are idempotent.
#
# D1 (locked): this environment has no code-navigation MCP server
# installed, so the MCP-server registration and project-config steps that
# upstream's version of this hook performs are intentionally omitted here.
# Only the .agent-notes/ initialization applies.

set -euo pipefail
# Code review (2026-09-02): CLAUDE_CODE_NEW_INIT=1 (interactive multi-phase /init) is unused. Revisit the next time a project is bootstrapped from scratch.
mkdir -p ~/.claude/logs
# Fail-safe: setup errors must never block the user's prompt.
trap 'echo "[project-init] error at line $LINENO — see ~/.claude/logs/project-init.err" >> ~/.claude/logs/project-init.err 2>/dev/null; exit 0' ERR

PROJECT_DIR="$(pwd)"

# Only act inside git repos
if ! git -C "$PROJECT_DIR" rev-parse --git-dir > /dev/null 2>&1; then
  exit 0
fi

# ── 1. .agent-notes/ ──────────────────────────────────────────────────────────
if [ ! -d "$PROJECT_DIR/.agent-notes" ]; then
  mkdir -p "$PROJECT_DIR/.agent-notes"
  touch "$PROJECT_DIR/.agent-notes/.gitkeep"
fi

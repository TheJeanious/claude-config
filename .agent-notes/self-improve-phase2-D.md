# Self-Improve Phase 2 — Agent D: Settings, Permissions, Hooks, MCP

Audit date: 2026-07-23. Scope: settings files, hook registration and quality,
permission hygiene, MCP configuration, autonomous template completeness.

Files examined:
- `/Users/jeanseely/.claude/settings.json` (global)
- `/Users/jeanseely/.claude/.claude/settings.json` (repo-local project settings)
- `/Users/jeanseely/.claude/.claude/settings.local.json`
- `/Users/jeanseely/.claude/.claude/settings.autonomous.json` and `settings.pre-autonomous.json` (extras found)
- `/Users/jeanseely/.claude/.mcp.json` — **does not exist** (noted below)
- `/Users/jeanseely/.claude/templates/autonomous-settings.json`
- All 9 files in `/Users/jeanseely/.claude/hooks/` (incl. unlisted extras:
  `session-start.sh`, `check-complexity.py`, `setup-complexity.sh`, `requirements.txt`)
- `/Users/jeanseely/.claude/post-compact-context.md`

---

## 1. Hook events — coverage analysis

Registered in `settings.json:162-200`: `UserPromptSubmit` (record-turn-start.sh,
project-init.sh), `PostCompact` (cat post-compact-context.md), `Stop`
(notify-on-stop.sh). Everything else is unregistered.

### Critical — Two hooks exist on disk but are never registered

- **`hooks/check-complexity.py`** is written as a PostToolUse hook (its own
  docstring, line 3: "PostToolUse hook: check code complexity after
  Write/Edit/MultiEdit") and reads `tool_input.file_path` from stdin — but
  `settings.json` has **no `PostToolUse` block**. The entire complexity-gate
  system (plus `setup-complexity.sh`, the `.venv`, `requirements.txt`, and the
  lizard references in `session-start.sh:8,18-21,44-48`) is dead code today.
  **Fix:** add to `settings.json` hooks:
  ```json
  "PostToolUse": [{ "matcher": "Write|Edit|MultiEdit",
    "hooks": [{ "type": "command",
      "command": "python3 ~/.claude/hooks/check-complexity.py" }] }]
  ```
- **`hooks/session-start.sh`** (tool-availability report + lizard/ast-grep
  bootstrap) is never registered. It is clearly meant for the `SessionStart`
  event. **Fix:** add a `SessionStart` block invoking it. This also fixes a
  design flaw in `project-init.sh` (see §6): per-project init belongs in
  SessionStart, not on every prompt.

### Missing events and what each would enable

| Event | Status | Value for this user |
|---|---|---|
| `PreToolUse` | Missing | Guardrails: block `rm -rf`, `git push --force` to main, edits to `.env`/secrets; could also enforce the write-set discipline that `autonomous-execution.md` currently asks the model to self-police. |
| `PostToolUse` | Missing | Wire `check-complexity.py` (above); optionally auto-format (`prettier`/`ruff format`) after edits. |
| `Notification` | Missing | **High value** — user already invests in turn-completion chimes (notify-on-stop.sh) but gets no alert when Claude is *waiting on a permission prompt*, which is the more common idle state in long sessions. A darwin `osascript` notification here completes the attention system. |
| `SubagentStop` | Missing | The config leans heavily on multi-agent workflows (parallelism.md, 100+ agents). A SubagentStop hook could log agent completions to `.agent-notes/` or chime on long-running subagents. |
| `PreCompact` | Missing | Complement to the existing PostCompact hook: snapshot the decision journal / todo state to disk *before* compaction so the PostCompact recovery sequence has fresh material. Currently recovery relies on the model having written files before compaction happened to occur. |
| `PostCompact` | **Present** (settings.json:179-188) | Good pattern. |
| `Elicitation` | Missing | Newer event; could auto-answer or notify on MCP elicitation requests. Low priority — no MCP servers currently configured (see §5). |
| `CwdChanged` | Missing | Could re-run project detection when cwd changes mid-session — would matter because project-init.sh runs `pwd`-relative. Low priority. |
| `InstructionsLoaded` | Missing | Could verify rules-file integrity / log which CLAUDE.md got loaded. Low priority / diagnostic only. |

**Priority order:** Notification > PostToolUse (wire existing hook) >
SessionStart (wire existing hook) > PreCompact > PreToolUse > SubagentStop >
rest.

---

## 2. Permission noise in global settings.json

The allow list has ~150 entries; roughly a third are stale one-offs from past
sessions. Most damning: **14 entries reference `/Users/scottseely/...` — a
different user's home directory that does not exist on this machine.** They can
never match and are pure noise.

### Warning — dead entries referencing /Users/scottseely (delete all)

- Line 80: `Bash(mkdir -p /Users/scottseely/git/phil-elevator/public/guides)`
- Line 82: `Bash(pdftotext -layout /Users/scottseely/git/phil-elevator/materials/640.pdf /tmp/640.txt)`
- Line 83: `Bash(pdftotext /Users/scottseely/git/phil-elevator/materials/640.pdf -)`
- Line 84: `Bash(pdfinfo /Users/scottseely/git/phil-elevator/materials/640.pdf)`
- Line 85: `Bash(perl -i -pe 's/...' .../635.md)` (phil-elevator path)
- Lines 100-101: two `Bash(sed -n '...' /Users/scottseely/git/plantuml/...)` literals
- Lines 104-105: two `Bash(sed -i '' 's/...' /Users/scottseely/git/plantuml-js/...)` literals
- Lines 133-135: three `Bash(cp|mv ... /Users/scottseely/git/plantuml-js/...)` literals

### Warning — literal echo/exit-code one-offs (delete; replace with one rule if desired)

- Line 81: `Bash(echo "exit: $?")`
- Line 98: `Bash(echo "EXIT: $?")`
- Line 103: `Bash(echo "DONE exit=$?")`
- Line 119: `Bash(echo "Dev server PID: $!")`
- Line 129: `Bash(echo "server PID: $!")`
- Line 143: `Bash(echo "EXIT:$?")`

Five near-identical echo variants accumulated because there is no general
`Bash(echo:*)` rule. **Fix:** delete all six, add `Bash(echo:*)` (echo is
harmless; redirection is a separate parse).

### Warning — broken/unmatchable entry

- Line 78: the mem0 curl entry contains quadruple-escaped quotes
  (`\"\"\"\"text\"\"\"\"`) — a JSON-escaping artifact that can never match a
  real command. Dead entry; delete.

### Suggestion — other stale one-offs (delete or generalize)

- Line 97: `Bash(node --input-type=module)` — subsumed by nothing; harmless but
  stale (exact-string, no wildcard, matches only that literal).
- Lines 110-112: three `node_modules/.bin/jiti ...` literals — superseded by
  line 140 `Bash(npx jiti *)`.
- Lines 113-114, 118: `pnpm visual:capture` / `visual:compare` / `open
  test-results/visual-qa/index.html` — project-specific; belong in that
  project's `.claude/settings.json`, not global.
- Lines 120-121, 130-131: four localhost-curl literals — generalize to
  `Bash(curl -s http://localhost:*)` or move to project settings.
- Line 122: `Bash(pkill -f "vite")` and line 128: `Bash(xargs kill *)` —
  process-killing rules should not sit permanently in the global allowlist;
  delete (line 128 especially: `xargs kill` with any args).
- Lines 136-139: `shuf -n 20`, awk literal, two `sed -i ... parser.ts`
  literals — session leftovers; delete.
- Line 132: `Bash(node inspect-class.mjs)` — stale.
- Line 142: `Bash(gh pr create --title 'feat\(preprocessor\)...')` — a
  one-off PR-creation literal; delete (line 108-109 `gh auth/run` +
  a general `Bash(gh pr:*)` would serve better).
- Line 79: `Edit(~/.claude/skills/code-review/**)` — subsumed by line 63
  `Edit(~/.claude/**)`; delete.

### Warning — additionalDirectories redundancy and over-breadth (settings.json:152-159)

`/Users/jeanseely` (line 157) subsumes `/Users/jeanseely/.claude` (155), its
`skills` (156) and `rules` (158) subdirs. `/private/tmp` and `/tmp` are the
same directory on macOS (symlink). Effect: the entire home directory is a
permitted working area — which defeats much of the point of per-directory
permission prompts. **Fix:** keep `/tmp`, `/private/tmp`, and
`/Users/jeanseely/.claude`; drop the rest, or consciously accept home-wide
access and delete the redundant subpaths.

### Note — comment-string permissions in repo-local settings

`.claude/settings.json:19,22-24` and `.claude/settings.local.json:4-7,13`
contain entries like `Bash(# Task 3: Copy new hook ... *)` — artifacts of
approving compound commands whose first line was a shell comment. They are
noise and (mildly) risky: each one allowlists *any* future command beginning
with that comment prefix. Delete all 9. Same files: the ~10 literal
`Bash(cp ~/git/claude-config/... )` sync one-offs (settings.json:15-21,
settings.local.json:8-12) should be replaced by a single
`Bash(cp ~/git/claude-config/*)` rule or removed (sync-claude runs
interactively anyway).

### Note — leftover toggle artifacts in the repo

`.claude/settings.autonomous.json` and `.claude/settings.pre-autonomous.json`
(dated May 3) are byte-identical to each other and to neither current settings
file — leftovers from an autonomous-toggle.sh run against the ~/.claude repo
itself. Delete both.

---

## 3. Permission gaps (present in local/template, absent from global)

Commands the user demonstrably relies on elsewhere but which still prompt in
normal global sessions:

| Rule | Where it exists | Global? |
|---|---|---|
| `Bash(cat:*)` | template:23 | Missing |
| `Bash(cp *:*)` / `Bash(mv *:*)` | template:25-26 | Missing (only literal cp/mv one-offs, lines 133-135) |
| `Bash(head *:*)` / `Bash(tail *:*)` / `Bash(wc *:*)` / `Bash(sort *:*)` | template:30-33 | Missing |
| `Bash(diff *:*)` | template:34, .claude/settings.json:7 | Missing |
| `Bash(rg:*)` | template:21 | Missing (ripgrep is the workhorse search tool) |
| `Bash(bash -n *:*)` | .claude/settings.json:4 | Missing (shell syntax check — used by hook work) |
| `Bash(cargo *)` / `Bash(go *)` / `Bash(dotnet *)` / `Bash(psql *)` | template:11-14 | Missing — yet quality-gate.sh auto-runs `cargo check`, `go vet`, `dotnet build` (quality-gate.sh:100-116), so interactive gate runs will prompt |
| `Bash(uv pip install:*)` | template:17 | Missing (global has only `uv run`) |
| `mcp__mem0__add_memories` | template:44 | Missing — global has only `search_memory` (line 107). CLAUDE.md's memory-curator flow *writes* memories; the write tool would prompt every time. |
| `mcp__serena__*` (9 tools) | template:45-54 | Missing — rules/lsp.md mandates Serena for all subagents; every Serena call in a normal session prompts. |

**Fix:** promote the read-only batch (`cat`, `head`, `tail`, `wc`, `sort`,
`diff`, `rg`, `bash -n`) plus `mcp__mem0__add_memories` and the Serena
read-only tools (`list_dir`, `find_file`, `find_symbol`,
`search_for_pattern`, `get_symbols_overview`) into global settings.

---

## 4. WebSearch syntax

- Global `settings.json:74` — `"WebSearch"` (bare)
- Template `autonomous-settings.json:42` — `"WebSearch"` (bare)

**Consistent, and the bare form is the correct one.** Claude Code permission
rules are `Tool` or `Tool(specifier)`; WebSearch defines no specifier syntax,
so bare `WebSearch` allows all searches and `WebSearch(*)` is not a documented
form. No change needed.

Related (Suggestion): `WebFetch(*)` at settings.json:73 and template:41 — the
documented specifier for WebFetch is `domain:` (e.g.
`WebFetch(domain:github.com)`); the documented allow-everything form is bare
`WebFetch`. `WebFetch(*)` is undocumented; if it works it works only by
accident of wildcard matching. Change both to bare `WebFetch` (or scope by
domain in the autonomous template).

---

## 5. MCP configuration gaps

**Critical inconsistency:** no MCP servers are configured at user scope —
`~/.claude/.mcp.json` does not exist and `~/.claude.json` has an empty
`mcpServers` — yet:

- Global settings allowlist `mcp__mem0__search_memory` (settings.json:107) and
  five `mcp__playwright__browser_*` tools (settings.json:123-127).
- CLAUDE.md and rules/memory.md describe "long-term Mem0 via MCP" as a live
  system, and the mem0 curl one-off (settings.json:78) targets
  `localhost:8765`.
- Serena is injected per-project by `project-init.sh:23-41`, so it works, but
  only in git repos the hook has touched, and only if `~/git/serena` exists
  (see §6).

So mem0 and playwright MCC permissions are for servers that resolve nowhere
in any file audited. Either the servers are configured in individual project
`.mcp.json` files (fragile), or the Mem0 memory system described throughout
the rules is currently non-functional.

**Recommended structured replacements for current shell usage:**

| Current shell pattern | MCP replacement |
|---|---|
| `gh api`, `gh repo`, `gh run`, `gh pr` (settings.json:28-30,108-109,142) | **GitHub MCP server** (`github-mcp-server`) — typed issues/PRs/actions tools; removes 6 gh permission rules and the pr-create literal |
| `curl -s https://raw.githubusercontent.com/...` (settings.json:54-57) | Already covered by `WebFetch(*)` — the 4 curl rules are redundant with line 73 and can simply be deleted |
| mem0 curl to `localhost:8765` (settings.json:78) | Configure the **mem0 MCP server** at user scope in `~/.claude.json` so `mcp__mem0__*` permissions actually bind |
| Playwright via npx (webapp-testing) | Configure **@playwright/mcp** at user scope so the five allowlisted `mcp__playwright__*` tools bind everywhere |

**Fix:** create user-scope entries (via `claude mcp add --scope user`) for
mem0 and playwright at minimum; consider the GitHub server. This is a
one-time action that makes ~12 existing permission lines functional.

---

## 6. Hook quality review

| Hook | `set -euo pipefail` | Platform guards | Idempotent | Error logging |
|---|---|---|---|---|
| autonomous-toggle.sh | Yes (:2) | n/a | Mostly (see bug) | echo only |
| notify-on-stop.sh | Yes (:2) | Yes — darwin + notify-send fallback (:25-29) | Yes | None (acceptable: async, cosmetic) |
| project-init.sh | Yes (:5) | n/a | Yes (existence guards throughout) | Yes — ERR trap to ~/.claude/logs (:8) |
| quality-gate.sh | Yes (:2) | Yes — per-ecosystem detection | Yes (read-only) | Fail-closed ERR trap (:18) — correct choice for a gate |
| record-turn-start.sh | Yes (:2) | n/a | Yes | n/a (trivial) |
| session-start.sh | Yes (:2) | Partial — brew/cargo fallback (:29-32) | Yes | echo only |
| check-complexity.py | n/a (fail-open try/except, :104-106) | n/a | Yes | Swallows all exceptions silently (:104-106) |

### Warning — autonomous-toggle.sh backup clobbering (autonomous-toggle.sh:51-53)

If `settings.pre-autonomous.json` already exists (e.g. "on" ran, user edited
settings, "on" runs again — settings no longer `cmp`-equal to source), the
existing backup is overwritten by the *current* (post-autonomous-ish) settings,
and the original pre-autonomous settings are lost forever; a later "off"
restores the wrong file. The stale `settings.autonomous.json` /
`settings.pre-autonomous.json` pair sitting in this very repo's `.claude/` is
live evidence of a confused toggle run. **Fix:**
```bash
if [[ -f "$SETTINGS_FILE" && ! -f "$BACKUP_FILE" ]]; then
    cp "$SETTINGS_FILE" "$BACKUP_FILE"
fi
```

### Warning — project-init.sh hardcodes a Serena path with no existence check (project-init.sh:24)

`SERENA_DIR="${SERENA_HOME:-$HOME/git/serena}"` is written into every new
repo's `.mcp.json` without verifying the directory exists. If Serena is not
checked out there, every new project gets a permanently failing MCP server
entry (and the file already exists, so the hook never repairs it). **Fix:**
`[ -d "$SERENA_DIR" ] || exit 0` before the `.mcp.json` block, and log a
one-line warning to the existing error log.

### Suggestion — project-init.sh runs on every prompt, not per session

It is registered under `UserPromptSubmit` (settings.json:172-175) but all its
work is session-scoped. Every prompt pays a `git rev-parse` + several `test`s
+ a `find -maxdepth 3` (project-init.sh:60 — can be slow in big monorepos).
**Fix:** move it to a `SessionStart` block (alongside wiring session-start.sh,
§1); keep only record-turn-start.sh on UserPromptSubmit.

### Suggestion — quality-gate.sh has no per-gate timeout (quality-gate.sh:31)

`bash -c "$cmd"` can hang indefinitely (a watch-mode test runner, a server
that never exits). In autonomous mode that stalls the whole mission. **Fix:**
wrap with a timeout, e.g. `timeout 600 bash -c "$cmd"` (with a
`command -v timeout` guard, or use `gtimeout` from coreutils on macOS —
note: macOS has no native `timeout`, so guard is required).

### Note — minor inconsistencies

- Shebang mix: `#!/bin/bash` everywhere except project-init.sh's
  `#!/usr/bin/env bash` (:1). Harmless; standardize on `env bash`.
- notify-on-stop.sh never clears the start file after chiming; a subsequent
  Stop without a new prompt reuses the old timestamp (inflated duration).
  Cosmetic.
- check-complexity.py silently swallows *all* exceptions (:104-106). Fail-open
  is right, but appending the traceback to `~/.claude/logs/` (like
  project-init.sh does) would make hook bugs discoverable.
- check-complexity.py uses the legacy `{"decision": "block"}` output schema
  (:33-34). Still supported; when wiring it up (§1), consider the current
  `hookSpecificOutput` form.

---

## 7. Autonomous template completeness (templates/autonomous-settings.json)

The template is broad on package managers and languages (npm/npx/node/git/
docker/python3/psql/cargo/go/dotnet/pnpm/uv/pip/gh — lines 4-19) but has
concrete gaps versus what the global settings grant and what autonomous
runs actually need:

### Critical — quality-gate.sh not permitted (template — missing)

`rules/autonomous-execution.md` **mandates** running quality gates between
every batch, and global settings.json:50 allowlists
`Bash(~/.claude/hooks/quality-gate.sh:*)` — but the template omits it. An
autonomous session hits a permission prompt at its first between-batch gate,
which defeats the entire point of autonomous mode (no human present to
approve). **Fix:** add `"Bash(~/.claude/hooks/quality-gate.sh:*)"`.

### Warning — missing vs global grants

| Global rule | In template? | Impact in autonomous runs |
|---|---|---|
| `Bash(command -v:*)` (:48) | No | tool-detection probes prompt |
| `Bash(claude mcp:*)` (:49) | No | MCP management prompts |
| `Bash(~/.claude/hooks/autonomous-toggle.sh off:*)` (:52) | No | the session cannot turn itself off at mission end |
| `Bash(curl ...)` any form (:54-57,120-121) | No curl at all | localhost smoke tests (`curl -s http://localhost:...`) prompt — these appear in the user's actual workflow (settings.json:120-121,130-131). Add `Bash(curl -s http://localhost:*)` at minimum |
| `Bash(npx tsx:*)` etc. | Covered by `npx *:*` | OK |
| `Bash(volta install *)` (:89), `Bash(mkdocs build *)` (:94) | No | niche; add if mission touches them |
| `Bash(ollama list/show)` (:46-47) | No | niche |
| `Skill(...)` rules (:75-76,95-96) | No Skill rules at all | if a mission invokes `/update-config`, `/fix`, etc., it prompts. Consider `"Skill(*)"` for autonomous mode |

### Warning — everyday utilities absent from template

`echo`, `sed`, `awk`, `touch`, `rm`, `xargs`, `tar`, `jq` are all missing.
Autonomous refactoring/build work uses these constantly (the global settings'
accumulated sed/awk one-offs, lines 100-105/137-139, prove it). A sandboxed
autonomous container can safely carry `Bash(sed *:*)`, `Bash(awk *:*)`,
`Bash(echo:*)`, `Bash(touch *:*)`, `Bash(jq *:*)`; `rm` is a judgment call —
scoped `Bash(rm -rf node_modules)` + `Bash(rm *.tmp)` style rules are safer.

### Note — template/serena/mem0 dependency

Template lines 43-59 allowlist mem0 + serena + playwright MCP tools; per §5
none of these servers is configured at user scope, and `/sync-claude` claims
to strip Serena references upstream. Verify the sandbox image actually
provisions these servers, else the 17 MCP lines are inert.

### Note — no `deny` list and no hooks in the template

Autonomous mode is exactly where a `deny` list earns its keep
(`Bash(git push --force:*)`, `Bash(rm -rf /*)`, `Write(.env*)`) and where a
PreToolUse guard hook is most valuable. The template grants `Write(*)` +
`Edit(*)` + `git *` with no counterweight. Suggest adding a small `deny`
block.

---

## Positives

- **All shell hooks use `set -euo pipefail`** — uncommon discipline; and the
  two failure-mode choices are *correct per role*: project-init fails open
  (never block a prompt, :7-8) while quality-gate fails closed (script bug =
  gate failure, :17-18).
- **notify-on-stop.sh is genuinely cross-platform** (darwin osascript +
  Linux notify-send fallback) and threshold-gated to avoid chime fatigue,
  with corrupt-file handling (:9-16).
- **project-init.sh is properly idempotent** — every write is guarded by an
  existence check, and it scopes itself to git repos only.
- **The PostCompact hook + post-compact-context.md pattern** is a smart,
  minimal solution to instruction loss across compaction, and the file itself
  is tight and non-duplicative.
- **autonomous-toggle.sh's project-specific-settings-first fallback** (:29-40)
  and its already-on short-circuit (:43-46) show careful design.
- **quality-gate.sh's package-manager detection** (pnpm/yarn/npm, :63-70) and
  script-existence grep before running gates avoid false failures.
- WebSearch permission syntax is consistent and correct across both files.

## Top 5 actions (ordered)

1. Wire `check-complexity.py` (PostToolUse) and `session-start.sh`
   (SessionStart) into settings.json — both are finished, tested-looking code
   currently doing nothing.
2. Add `Bash(~/.claude/hooks/quality-gate.sh:*)` (+ curl-localhost, Skill
   rules, autonomous-toggle off) to the autonomous template.
3. Purge the ~35 stale one-off permissions from global settings.json
   (all `/Users/scottseely/*` lines, echo/sed/awk/curl literals, line 78's
   broken entry) and add the small generic set from §3.
4. Configure mem0 and playwright MCP servers at user scope so the existing
   `mcp__*` permissions (and the rules' whole memory system) actually bind.
5. Fix autonomous-toggle.sh backup clobbering and project-init.sh's
   unchecked Serena path; add a Notification hook for permission-prompt
   alerts.

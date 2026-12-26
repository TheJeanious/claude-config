---
name: sync-claude
description: >
  Sync ~/.claude with the upstream config repo at ~/git/claude-config.
  Adds new skills (whole directory trees, including references/ and
  evals/ subdirs), agents, rules, hooks, templates, docs, scripts, and
  eval cases. Merges CLAUDE.md intelligently. Strips all Serena MCP
  references via scripts/strip-serena.py. Proposes settings.json
  changes for human review (never edits settings files directly).
  Preserves local-unique content. Maintains a JSON ignore list with
  permanent standing-adaptation entries. Commits all changes.
allowed-tools: Bash, Read, Write, Edit, Glob, Grep
---

# Sync Claude Config

Sync `~/.claude` with the upstream spec at `~/git/claude-config`.

**Never touch:** `~/.claude/settings.json`, `~/.claude/settings.local.json`,
`~/.claude/templates/autonomous-settings.json`, or any `.claude/settings*.json`
— these are human-applied. See Phase 6b for the proposal workflow.

---

## Phase 1 — Setup

1. Pull latest upstream:
   ```bash
   git -C ~/git/claude-config pull
   ```
   If pull fails, stop and report the error.

2. Read `~/.claude/sync-ignore.json`. Parse the JSON array.
   Build an in-memory ignore set: a list of `path` values from all entries.
   Entries with `"permanent": true` are standing adaptations — always skip
   them, do not re-litigate with Judgment Rules. If the file is missing or
   empty array, the ignore set is empty.

---

## Phase 2 — Identify local-unique content

For each directory below, list what exists locally but NOT upstream.
These are **local-unique** — never remove, overwrite, or touch them.

```bash
U=~/git/claude-config; L=~/.claude
# Skills (directories); Rules / Hooks / Templates
diff <(ls $U/skills/ | sort) <(ls $L/skills/ | sort)
diff <(ls $U/rules/ | sort) <(ls $L/rules/ | sort)
diff <(ls $U/hooks/ | sort) <(ls $L/hooks/ | sort)
diff <(ls $U/templates/ | sort) <(ls $L/templates/ | sort)

# Agents — recursive, plus top-level-only (e.g. agents/plantuml-visual-qa.md)
diff <(find $U/agents -name "*.md" | sed "s|$U/agents/||" | sort) \
     <(find $L/agents -name "*.md" | sed "s|$L/agents/||" | sort)
diff <(find $U/agents -maxdepth 1 -name "*.md" -exec basename {} \; | sort) \
     <(find $L/agents -maxdepth 1 -name "*.md" -exec basename {} \; | sort)

# Hooks unit tests; docs/, scripts/, evals/ (recursive, relative paths)
diff <(find $U/hooks -name "test_*.py" | sed "s|$U/hooks/||" | sort) \
     <(find $L/hooks -name "test_*.py" | sed "s|$L/hooks/||" | sort)
for d in docs scripts evals; do
  diff <(find $U/$d -type f | sed "s|$U/$d/||" | sort) \
       <(find $L/$d -type f | sed "s|$L/$d/||" | sort)
done

# Skill references/ and evals/ subdirs — usually covered by the Phase 3
# whole-tree copy; list separately so a partial update can't hide one
for d in $L/skills/*/references $L/skills/*/evals; do
  [ -d "$d" ] || continue
  name=$(basename "$(dirname "$d")")/$(basename "$d")
  diff <(ls "$U/skills/$name" 2>/dev/null | sort) <(ls "$d" | sort)
done
```

Note each local-unique item. You will protect them throughout all phases.

---

## Phase 3 — Sync skills

Skills are directories containing a `SKILL.md` file plus, optionally,
`references/`, `evals/`, and other subdirectories — sync the **whole
directory tree**, not just `SKILL.md`. Upstream: `~/git/claude-config/skills/`.
Local: `~/.claude/skills/`.

For each skill directory in upstream:

1. **Check ignore list** — if the skill name (or a `skills/<name>/**` glob
   entry) matches the ignore set, log `SKIP (ignored): skills/<name>` and
   continue to next.

2. **New skill** (not in local): copy the entire directory tree recursively
   to `~/.claude/skills/<name>/`. Log `ADD: skills/<name>`.

3. **Existing skill**: walk every file in the upstream tree (`SKILL.md`,
   `references/*`, `evals/*`, any other file).
   - Per-file: identical → skip; new file not in local → add it; differs →
     apply **Judgment Rules**.
   - A file present locally but not upstream is local-unique — never
     remove it.
   - Log outcome per file: `ADD`, `UPDATE`, or `SKIP (judgment)`.

Never remove or modify skills, or skill subdirectory files, that are
local-unique.

---

## Phase 4 — Sync agents

Agents are `.md` files under `~/git/claude-config/agents/`, both in numbered
subdirectories (e.g. `01-core-development/`) and at the top level (e.g.
`agents/plantuml-visual-qa.md`).

For each `.md` file found recursively in `~/git/claude-config/agents/`:

1. **Strip Serena references** — run
   `python3 scripts/strip-serena.py <upstream-file-copy>` before any
   comparison or write. The script handles the `tools:` frontmatter line
   and Serena-only body paragraphs; do not hand-roll regex for this.
2. **Check ignore list** — if the relative agent path matches an ignore
   entry, log `SKIP (ignored): agents/<path>` and continue.
3. **New agent**: create parent directory if needed, write the stripped
   content, log `ADD: agents/<path>`.
4. **Existing agent**: compare stripped upstream to local. Identical →
   skip. Different → apply **Judgment Rules**. Log outcome.

`agents/plantuml-visual-qa.md` is exempt from the Mermaid adaptation (it is
about PlantUML itself) — take its content as-is, after Serena stripping.

Never remove or modify agents that are local-unique.

---

## Phase 5 — Sync rules, hooks, templates, docs, scripts, evals

Apply the same add/update/skip logic as Phase 3 to each directory below.
Run every copied `.md`, `.py`, `.sh`, and `.json` file through
`python3 scripts/strip-serena.py` before writing, then run
`python3 scripts/strip-serena.py --check` over the full synced set at the
end of the phase — it must exit 0.

| Directory | Upstream → Local |
|---|---|
| Rules | `~/git/claude-config/rules/` → `~/.claude/rules/` |
| Hooks (incl. `test_*.py`) | `~/git/claude-config/hooks/` → `~/.claude/hooks/` |
| Templates | `~/git/claude-config/templates/` → `~/.claude/templates/` |
| Docs | `~/git/claude-config/docs/` → `~/.claude/docs/` |
| Scripts | `~/git/claude-config/scripts/` → `~/.claude/scripts/` |
| Evals | `~/git/claude-config/evals/` → `~/.claude/evals/` |

**Permanent exclusions (never copy, regardless of upstream content):**
- `docs/fleet/inventory.md` — regenerate locally instead:
  `python3 scripts/gen-fleet-inventory.py`
- `evals/results.jsonl` — local eval run history, not a synced artifact
- `.serena/` — Serena workspace directory; not applicable locally (D1)

For each other file in upstream:
1. Check ignore list → if matched (including `permanent` entries), skip.
2. Not in local → add it (log `ADD`).
3. In local and differs → apply Judgment Rules (log `UPDATE` or `SKIP`).

Never remove or modify files that are local-unique.

---

## Phase 6 — Merge CLAUDE.md

1. Read upstream and local `CLAUDE.md`. If identical, log
   `CLAUDE.md: no changes` and stop this phase.
2. Identify added / modified / removed sections (by H2/H3 heading) between
   the two. For each change, check the ignore list and apply Judgment Rules.
3. Write the merged result:
   - Adopt upstream additions and improvements.
   - Preserve all local-only sections verbatim, in particular the **Skills**
     trigger table and the **Interaction Style** section.
   - Never re-add Mem0 (agent, permission, or "Agent Memory" section) — D7
     removed it permanently; treat any upstream Mem0 content as a skip.
   - Keep the pointer to `docs/skills-guide.md` (not `rules/skills-guide.md`
     — it moved there per D9); do not let an upstream diff revert this path.
   - Never remove a local section unless upstream explicitly removes it AND
     the removal makes sense for local context.
4. Log `UPDATE: CLAUDE.md` with a brief summary of what changed.

---

## Phase 6b — Settings (human-applied)

Never edit `settings.json`, `templates/autonomous-settings.json`, or any
`.claude/settings*.json` file directly — these require a human to apply them.

1. Diff local vs. upstream `settings.json` on `permissions.allow`, `hooks`,
   and other top-level keys; do the same for `templates/autonomous-settings.json`.
2. From the proposed content, drop `mcp__serena__*` permission entries and
   any `/Users/scottseely` (or other co-worker-specific) path entries.
3. Write the merged proposal — never the live file — to
   `~/.claude/backups/settings.proposed.<YYYY-MM-DD>.json`, and print a
   summary (keys added/changed/dropped, backup path) for the human to
   review and apply manually.

---

## Phase 7 — Update ignore list

For each item skipped by judgment (not already in the ignore list), append
an entry to `~/.claude/sync-ignore.json`:

```json
{
  "path": "<relative path from claude-config root>",
  "reason": "<one sentence: why this was skipped>",
  "date": "<today's date YYYY-MM-DD>",
  "permanent": false
}
```

`sync-ignore.json` also carries **permanent** entries (`"permanent": true`)
for standing adaptations that should never be re-litigated on future syncs —
e.g. `rules/lsp.md`'s subagent section, `hooks/nudge-search-tool.py`'s
routing advice, the Mermaid-vs-PlantUML files under D2, and
`docs/fleet/schema/skill.frontmatter.schema.json`'s local `agent` property.
Read the file first; never duplicate or remove an existing permanent entry.
If no new items were skipped by judgment, leave the file unchanged.

---

## Phase 8 — Commit

Before committing, run and require both to pass:
```bash
python3 scripts/check-references.py   # report-only; agent-team, fork = known false positives
bash hooks/quality-gate.sh ~/.claude   # rules line cap, frontmatter, hook tests
```

Only proceed if there are actual changes (check `git -C ~/.claude status`).
Stage only the files you added or modified — do not use `git add -A`:
```bash
git -C ~/.claude add <file1> <file2> ...
```

Commit with a conventional commit message; attribution per `rules/commits.md`:
```
chore(sync): sync with claude-config upstream

Added: <comma-separated list, or "none">
Updated: <comma-separated list, or "none">
Skipped: <item (reason), or "none">
Serena refs stripped: <count> files (scripts/strip-serena.py)
```

All lines ≤80 chars.

---

## Phase 9 — Report

Print a human-readable summary:

```
Sync complete.

Added:    <count> items — <list>
Updated:  <count> items — <list>
Skipped:  <count> items — <list with reasons>
Stripped: <count> files had Serena references removed
Settings: <proposal file path, or "no settings changes proposed">
Gates:    check-references.py <clean|N dangling>, quality-gate.sh <pass|fail>
Commit:   <SHA> (or "no changes, nothing committed")
```

---

## Judgment Rules

When deciding whether to adopt an upstream change to an existing file:

**Auto-adopt when:**
- Upstream is a strict superset of local (has everything local has, plus more)
- The change is clearly additive and doesn't conflict with any local content
- The change fixes a clear error (typo, broken formatting, outdated instruction)
- New upstream content covers a gap that local doesn't address

**Skip (add to ignore list) when:**
- The change references tools or infrastructure not available locally
  (e.g., Serena MCP, internal services) — see the permanent entries first
- The change would remove or overwrite something intentionally customized
  locally, or a section still useful locally that upstream removed
- The change switches a Mermaid diagram to PlantUML (skip per D2, except
  `agents/plantuml-visual-qa.md`)
- The change appears project-specific to the upstream repo's context

**Ask the user when:**
- Both versions have substantively different content in the same section
  and you cannot determine with confidence which is better
- The change touches something that seems sensitive or load-bearing

**Default:** When uncertain, preserve local content and add to ignore list
with `reason: "Uncertain — review manually"`.

# Self-Improve Phase 1 — Agent A: Claude Code Ecosystem Research
Date: 2026-07-23. Window audited: changelog v2.1.183 (Jun 19) → v2.1.218 (Jul 22) fully; partial back to v2.1.172 (Jun 11). Config audited: ~/.claude/settings.json, hooks/, rules/, agents/, skills/, CLAUDE.md, ~/.claude.json.

---

## New Features Unused

1. **Claude Sonnet 5 (v2.1.197, Jun 30)** — new default model, `claude-sonnet-5`, native 1M context, intro pricing $2/$10 per MTok through Aug 31 (then $3/$15), tokenizer expands token counts ~1.0–1.35x vs prior models. Config evidence: `rules/parallelism.md:84` still maps `sonnet` → `claude-sonnet-4-6`; `rules/extended-thinking.md:33,37` reference Sonnet 4.6 behavior. **Recommendation:** update the model table in `parallelism.md` (sonnet alias now resolves to Sonnet 5; note tokenizer cost expansion) and re-verify the thinking-deprecation claims against Sonnet 5 (changelog v2.1.201: Sonnet 5 no longer uses mid-conversation system role for harness reminders).

2. **Subagents run in background by default (v2.1.198)** and background subagents get a *restricted built-in toolset* (only Read, Grep, Glob, Bash, PowerShell, Edit, Write, NotebookEdit, WebFetch, WebSearch, TodoWrite, Skill, ToolSearch, EnterWorktree, ExitWorktree, Monitor, TaskStop, SendMessage, Artifact — everything else, including LSP tools, is stripped). Also: subagents no longer spawn nested subagents by default (v2.1.217); Task tool `mode` parameter deprecated (v2.1.212). Config evidence: `rules/parallelism.md` and `rules/autonomous-execution.md` assume foreground parallel batches and say nothing about background default, tool stripping, or the nested-subagent restriction. **Recommendation:** add a short "background subagent semantics" note to `parallelism.md` (agent prompts must not assume LSP or niche tools exist in background; `background: true`/foreground choice is now Claude's unless pinned in frontmatter).

3. **Dynamic workflows** (`~/.claude/workflows/`, JS harnesses that spawn/coordinate subagents; save with "s"; shareable via skills). Not referenced anywhere in the config (`grep -r workflow rules/ skills/` shows only unrelated hits). **Recommendation:** the `/plan-mission` + `autonomous-execution.md` batch-execution machinery overlaps with workflows' fan-out/synthesize and adversarial-verification patterns; evaluate expressing mission-brief batch execution as a saved workflow instead of prose protocol. `disableWorkflows` setting exists if the opposite is wanted.

4. **`Tool(param:value)` permission rules (v2.1.178)** — e.g. `Agent(model:opus)` can block accidental Opus subagent spawns. Unused in `settings.json` permissions. **Recommendation:** consider `Agent(model:opus)` deny/ask rule to enforce the parallelism.md "Opus only for planning" policy mechanically.

5. **`/config key=value` shorthand (v2.1.181)** and org/user `availableModels` / `fallbackModel` chains — none set in settings.json. Low priority but `fallbackModel: ["claude-sonnet-5", "claude-haiku-4-5"]` would harden autonomous runs against model-unavailable stalls.

6. **Session guardrail env vars (new, v2.1.212/2.1.217):** `CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS` (default 20), `CLAUDE_CODE_MAX_SUBAGENTS_PER_SESSION` (default 200), `CLAUDE_CODE_MAX_WEB_SEARCHES_PER_SESSION` (default 200), `--max-budget-usd` now also stops background subagents. Unused. **Recommendation:** mention in `autonomous-execution.md`/`sandbox` skill as cost guardrails for mission runs.

7. **Stacked slash-skill invocations (v2.1.199)** — up to 5 skills load per message. `/verify` and `/code-review` bundled skills no longer auto-run (v2.1.215) and cannot be preloaded into subagents. No config impact found, but `skills-guide.md` could note stacking.

8. **`EndConversation` tool, emoji autocomplete, screen-reader mode, `/fork`, `/subtask`, `/btw`, `claude --teleport`, Channels, Claude in Chrome GA (v2.1.198)** — awareness items; no config change required.

## Hook Opportunities

1. **Orphaned hook scripts — highest-signal local finding.** `~/.claude/hooks/session-start.sh` (tool-availability report) and `~/.claude/hooks/check-complexity.py` (self-described "PostToolUse hook: check code complexity after Write/Edit/MultiEdit") exist but are NOT registered in `settings.json:162-200` (only UserPromptSubmit×2, PostCompact, Stop are wired). Either register them (`SessionStart` matcher `startup`; `PostToolUse` matcher `Edit|Write`) or delete them. Note: `MultiEdit` no longer exists as a tool — the matcher in the script's docstring is stale.

2. **28 hook events now exist** (hooks doc, ~55KB, fully read). Unused events directly relevant to this config:
   - `PreCompact` — could snapshot decision-journal state before compaction (complements the existing PostCompact cat).
   - `SubagentStop` / `TaskCompleted` — could enforce the `rules/memory.md` "review notes after task" step mechanically.
   - `SessionStart` matcher `"fork"` (v2.1.214 reports source correctly) and `sessionTitle`/`initialUserMessage` outputs.
   - `InstructionsLoaded` — docs explicitly recommend it for debugging which rules/CLAUDE.md loaded; useful given the 22-file rules directory.
   - `ConfigChange`, `FileChanged`, `WorktreeCreate/Remove`, `TeammateIdle`.
3. **New hook handler types:** `prompt` and `agent` hooks (LLM-evaluated), `mcp_tool` hooks, `http` hooks. The quality-gate.sh script could be complemented by an `agent`-type Stop hook that verifies gates ran. Also `updatedInput`/`updatedToolOutput` rewriting, `terminalSequence` (v2.1.141+) — notify-on-stop.sh could emit an OSC notification via JSON output instead of shelling out.
4. **`async: true` + `asyncRewake` (v2.1.197)** — background hook whose exit-2 wakes Claude. Current hooks already use `async` correctly.
5. **Behavior changes to verify:** hook matchers are now exact-match, not substring (v2.1.195) — current hooks use no matchers, so safe. Exit-code-2 stderr hiding fixed (v2.1.214). `continue:false` halt drop fixed (v2.1.212). Single-segment `dir/**` in hook `if:` conditions changed (v2.1.214).

## Model Routing Improvements

1. **`rules/parallelism.md:78-90` model table is stale.** `sonnet` alias → Sonnet 5 since v2.1.197 (Bedrock/Vertex/AWS default changed to Opus 4.8 in v2.1.207; auto-mode classifier defaults to Sonnet 5 since v2.1.210). Haiku row (`claude-haiku-4-5-20251001`, 200k context) should be re-verified by Agent B. The table also omits `fable` — a valid model alias per the sub-agents doc — while `settings.json:161` sets main model `claude-fable-5[1m]`. The table's guidance ("Implementation: sonnet claude-sonnet-4-6") will actively misroute if followed literally with full model IDs.
2. **Built-in Explore agent no longer runs on Haiku** — since v2.1.198 it inherits the main conversation's model (capped at Opus). `rules/skills-guide.md` ("Broad codebase exploration (3+ queries) → Explore (built-in)") implicitly assumes cheap exploration. **Recommendation:** define a user-level `~/.claude/agents/Explore.md` override with `model: haiku` (docs explicitly endorse this) to restore the low-cost exploration assumption, or update the guidance.
3. **Subagent model resolution order** is now: `CLAUDE_CODE_SUBAGENT_MODEL` env → per-invocation param → frontmatter → inherit (v2.1.196 fixed `inherit` semantics). Per-invocation model now survives resume (v2.1.211). Worth a one-line note in `parallelism.md`.
4. **Effort levels:** subagent frontmatter supports `effort: low|medium|high|xhigh|max`; `reasoningEffort` now surfaces in `subagentStatusLine` payload (v2.1.214); transcripts record effort level (v2.1.212). The agents in `~/.claude/agents/` (e.g., `04-quality-security/code-reviewer.md`) set `model:` but not `effort:` — matches parallelism.md defaults, fine; but effort is available if desired for Haiku-tier scoring agents (note: effort availability depends on model).

## MCP Opportunities

1. **Mem0 referenced but not configured.** `~/.claude.json` `mcpServers` is empty (global and all project entries); no `.mcp.json` in ~/.claude. Yet `CLAUDE.md` ("long-term Mem0 via MCP"), `rules/memory.md`, and `settings.json:107` (`mcp__mem0__search_memory` permission) all assume a Mem0 MCP server. Same for `settings.json:123-127` `mcp__playwright__*` permissions with no playwright server configured (may be project-local elsewhere, but nothing found). **Recommendation:** either configure the servers (user scope: `claude mcp add --scope user`) or remove the dead references — the memory-curator/Mem0 pipeline is currently non-functional from a fresh session.
2. **`rules/lsp.md:8` tells subagents to use Serena MCP tools** (`mcp__serena__find_symbol` etc.), but no Serena server is configured anywhere, and the `sync-claude` skill *strips* Serena references by design. Contradiction: subagents are told to use tools that don't exist. Combined with the background-subagent tool stripping (LSP tools unavailable to background subagents), the practical guidance should be: subagents use Grep/Glob + typecheck commands. **Recommendation:** rewrite the lsp.md scope note.
3. **New MCP capabilities worth adopting:** MCP tool calls >2 min auto-background (`CLAUDE_CODE_MCP_AUTO_BACKGROUND_MS`, v2.1.212); `claude mcp login/logout <name>` (v2.1.186); per-server `request_timeout_ms` honored (v2.1.206); `MAX_MCP_OUTPUT_TOKENS` (default cap 25k, warn at 10k); MCP servers as **channels** pushing external events into sessions; working directories now sent via `roots/list` (v2.1.203).
4. **Security note:** `claude mcp list`/`get` no longer spawn servers self-approved (v2.1.196) — good hygiene, no action.

## Memory System Insights

(Memory doc fully read, ~30KB.)

1. **Rules directory IS resident context — `rules/prompting-quality.md` claim is wrong.** All 22 files in `~/.claude/rules/` (112KB on disk) load at session start as user-scope instructions (confirmed: full text of every rule file appears in session context). `prompting-quality.md` asserts "Rules are referenced by pointer from CLAUDE.md, not @-imported, so they are not all resident — keep it that way." That's false under current loading behavior. **Recommendation (high value):** add `paths:` YAML frontmatter to file-type-scoped rules so they load only when matching files are touched — candidates: `api-design.md`, `logging.md`, `observability.md`, `error-handling.md`, `naming-conventions.md`, `testability.md`, `testing.md`, `environment.md`, `retry-idempotency.md` (e.g. `paths: ["**/*.{ts,tsx,js,py,rs}"]` or narrower). This is the single largest context/cost lever found: potentially ~60-80KB per session. Zero user-level rules currently use `paths:` (verified).
2. **Auto memory is on by default and active** — `~/.claude/projects/<project>/memory/MEMORY.md` dirs exist for 8+ projects; first 200 lines / 25KB of MEMORY.md load per session; over-limit writes now error (v2.1.210); `modified` frontmatter timestamps (v2.1.214). The custom `.agent-notes/` + Mem0 system in `rules/memory.md` now overlaps a native, better-integrated mechanism (and Mem0 isn't configured — see MCP #1). **Recommendation:** reconcile `rules/memory.md` with native auto memory: keep `.agent-notes/` for orchestrator→subagent injection if desired, but drop or fix the Mem0 promotion path, and document that native auto memory covers per-repo learnings.
3. **Subagent persistent memory** (`memory: user|project|local` frontmatter) is already used by `code-reviewer` and `debugger` agents (`~/.claude/agents/04-quality-security/`), and `~/.claude/agent-memory/code-reviewer/` exists — working as designed. Note: it silently disables if `autoMemoryEnabled` is turned off. Candidate extension: `refactoring-specialist`, `architect-reviewer`, language specialists used often.
4. **CLAUDE.md mechanics learned:** HTML comments are stripped before injection (free maintainer notes); `/doctor` proposes CLAUDE.md trims (v2.1.206); `/init` has a new interactive flow behind `CLAUDE_CODE_NEW_INIT=1`; `CLAUDE_CODE_ADDITIONAL_DIRECTORIES_CLAUDE_MD=1` loads memory files from `--add-dir` dirs; docs target <200 lines per CLAUDE.md (user CLAUDE.md is within budget). Compaction: project-root CLAUDE.md is re-read from disk post-compact — consistent with the "On Compaction" section of CLAUDE.md; nested CLAUDE.md files are NOT auto-re-injected (worth a line in `autonomous-execution.md`'s post-compaction sequence).

## Agent Design Patterns

1. **Full frontmatter surface now:** `name, description, tools, disallowedTools, model, permissionMode, maxTurns, skills, mcpServers, hooks, memory, background, effort, isolation, color, initialPrompt`. Config's agents use only a subset. Notable unused:
   - `isolation: worktree` — subagent gets an isolated git worktree branched from the default branch; Bash runs inside it (v2.1.203+ hardened). Directly relevant to `parallelism.md` file-ownership rules: parallel writers could be worktree-isolated instead of collapsed. Also note worktrees branch from the *default branch*, not parent HEAD — matters for mission-brief branches.
   - `skills:` preload — inject full skill content into a subagent at startup; cleaner than pasting rule text into agent prompts per `parallelism.md` §"Agent prompt structure" item 0/5.
   - `maxTurns` — hard cap for runaway agents; useful for the `/fix` loop and autonomous batches.
   - Frontmatter `hooks:` (Stop auto-converts to SubagentStop). Note: changelog v2.1.218 fixed agent frontmatter hooks running from untrusted folders; agent names may not contain `:`.
2. **Agent teams simplified (v2.1.178):** `TeamCreate`/`TeamDelete` removed; every session has one implicit team; teammates spawned via Agent tool `name` param; subagent definitions reusable as teammates. `CLAUDE_CODE_AGENT_TEAMS_ENABLED` (v2.1.174). `parallelism.md` doesn't mention teams at all — candidate doc URL already filed (agent-teams).
3. **`--agent <name>` runs the whole session as an agent** (system prompt replacement), persists across resume. Could serve the `/sandbox` skill's mission-runner container.
4. **Anti-injection hardening:** Agent tool hardened against prompt injection (v2.1.210); subagents treat launcher messages as normal (v2.1.198); `--forward-subagent-text` flag (v2.1.211) streams subagent text to parent — useful for the orchestrator visibility problem in autonomous runs.
5. **Dynamic workflow failure-mode framing** (from the harness blog post, fully read): workflows exist to counter agentic laziness, self-preferential bias, and goal drift — the same failure modes `autonomous-execution.md`'s consecutive-fix stop rule addresses; the adversarial-verification pattern (generator ≠ verifier agent) could strengthen the quality-gate step.

## Cost Optimization

1. **Path-scope the rules directory** (see Memory #1) — largest lever, est. 60-80KB context per session across every project.
2. **Sonnet 5 intro pricing through Aug 31** ($2/$10) — cheaper than Sonnet 4.6 was; but tokenizer expansion of 1.0–1.35x partially offsets; docs call intro pricing "roughly cost-neutral." Update any cost math in `parallelism.md` (the "~15× tokens" multi-agent heuristic still stands).
3. **Explore agent cost regression:** now inherits main model (could be Opus/Fable) instead of Haiku — pin a user-level Explore override to `model: haiku` (see Model Routing #2).
4. **`/code-review` improvements:** token usage −25% (v2.1.196), runs as background subagent (v2.1.218) — the custom `skills/code-review` parallel-agent skill should be benchmarked against the bundled one before maintaining more custom orchestration.
5. **Inter-agent messaging token use reduced (v2.1.212); transcript size up to 79× smaller in edit-heavy sessions (v2.1.208); rendering CPU −37%** — free wins, no action.
6. **`cleanupPeriodDays`** (default 30) unset — `~/.claude/projects/` and `file-history/` grow unbounded on heavy use; fine to leave, note only.

## Warnings

- **Research source truncated: https://code.claude.com/docs/en/changelog** — page served ~850KB but content cut off mid-entry at v2.1.178 (Jun 15); April → mid-June 2026 entries (the first ~55 days of the 90-day window) could NOT be retrieved from this URL even on a second targeted fetch. Gap partially mitigated: the previous self-improve run verified sources on 2026-06-20, so the truly unaudited gap is ~Apr 24–Jun 10. **Replacement recommendation:** add https://github.com/anthropics/claude-code/blob/main/CHANGELOG.md (raw) as a supplementary Agent A source (added to Candidate URLs).
- **Research source thin: https://www.anthropic.com/blog** — ~8.5KB newsroom listing; passes the 1000-char bar but is headlines-only, as its entry in research-urls.md already notes.
- **Research source unreachable: https://www.anthropic.com/news/the-making-of-claude-code — returned HTTP 404, 0 chars.** The "Making of Claude Code" post (Jul 6) is listed on the blog index but not at the guessed URL; actual URL not discovered. Only 2 of the 3 most-relevant blog posts were read fully (Sonnet 5 announcement; dynamic-workflows post on claude.com/blog).

## Coverage

| URL | Status | Thin-content bar (≥1000 chars, no stub) |
|---|---|---|
| code.claude.com/docs/en/changelog | Fully read Jun 15–Jul 22; TRUNCATED before Jun 15 | PASS (but flag truncation) |
| anthropic.com/blog | Fully read (it is only an index) | PASS (~8.5KB) |
| anthropic.com/news/claude-sonnet-5 | Fully read (~47KB) | PASS |
| claude.com/blog/a-harness-for-every-task-dynamic-workflows-in-claude-code | Fully read (~45KB) | PASS |
| anthropic.com/news/the-making-of-claude-code | UNREACHABLE (404) | FAIL |
| code.claude.com/docs/en/hooks | Fully read (~55KB) | PASS |
| code.claude.com/docs/en/settings | Fully read (~100KB) | PASS |
| code.claude.com/docs/en/overview | Fully read | PASS |
| code.claude.com/docs/en/memory | Fully read (~30KB) | PASS |
| code.claude.com/docs/en/mcp | Read via saved output + targeted grep (72KB) — skimmed sections: resources, prompts | PASS |
| code.claude.com/docs/en/sub-agents | Read via saved output + targeted grep (89KB) — skimmed sections: examples gallery | PASS |
| code.claude.com/docs/en/tutorials | Fully read (redirects content-wise to "Common workflows"; substantial) | PASS |

research-urls.md updated: 12 rows appended to Candidate URLs (llms.txt index, best-practices, context-window, workflows, features-overview, hooks-guide, permission-modes, channels, large-codebases, GitHub CHANGELOG.md, dynamic-workflows blog post). Active-section `last-verified` fields not touched (orchestrator's job).

## Priority shortlist (for the orchestrator)

1. Path-scope `~/.claude/rules/` with `paths:` frontmatter — biggest context/cost win; also fix the false "not resident" claim in prompting-quality.md.
2. Fix stale model table in parallelism.md (Sonnet 5, fable alias, Explore inheritance) + add user-level Explore override with `model: haiku`.
3. Register or delete orphaned hooks (session-start.sh, check-complexity.py).
4. Resolve the Mem0/Serena ghost references (rules/memory.md, rules/lsp.md, settings.json permissions) — neither MCP server is configured.
5. Document background-subagent semantics (default background, tool stripping, no nested subagents, concurrency caps) in parallelism.md/autonomous-execution.md.

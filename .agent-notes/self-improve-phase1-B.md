# Self-Improve Phase 1 — Agent B: Model Version & API Surface Audit

Date: 2026-07-23. Sources: code.claude.com model-config, platform.claude.com models
overview (both fetched fresh), Anthropic advanced-tool-use engineering post, two
WebSearch passes with top-result reads. All claims below verified against the live
docs, not memory.

## Headline doc deltas (vs pre-seeded knowledge)

1. **`fable` IS a documented Claude Code alias** — "Uses Claude Fable 5 for your
   hardest and longest-running tasks." Also: `best` now resolves to Fable 5 where
   the org has access, otherwise latest Opus. New env var
   `ANTHROPIC_DEFAULT_FABLE_MODEL` exists. Fable 5 requires CC v2.1.170+.
2. **Claude Sonnet 5 exists and is current** (`claude-sonnet-5`): 1M native
   context, 128k output, adaptive thinking, effort levels `low/medium/high/xhigh/max`,
   default effort `high`. Intro pricing $2/$10 per MTok through 2026-08-31 (then
   $3/$15). `sonnet` alias resolves to Sonnet 5 on the Anthropic API (CC v2.1.197+).
   **Sonnet 4.6 is now a legacy model.** `sonnet[1m]` has no effect when sonnet
   resolves to Sonnet 5 (native 1M).
3. **Effort table update**: Fable 5, Sonnet 5, Opus 4.8, Opus 4.7 all support
   `low/medium/high/xhigh/max`. Opus 4.6 and Sonnet 4.6 support `low/medium/high/max`
   (no xhigh — pre-seed said max was 4.8/4.7-only; docs say 4.6-gen has max too).
   Defaults: `high` everywhere except Opus 4.7 (`xhigh`). Unsupported levels
   silently clamp down (e.g. xhigh runs as high on Opus 4.6). Haiku: no effort
   support (unchanged).
4. **`ultracode` confirmed as a Claude Code setting, not an effort level** —
   sends `xhigh` + orchestrates dynamic workflows (docs/en/workflows). Session-only;
   not accepted in persisted `effortLevel` or `CLAUDE_CODE_EFFORT_LEVEL`.
   Also: **`ultrathink`** is a recognized in-prompt keyword that adds an in-context
   deeper-reasoning instruction without changing the session effort; "think hard"
   etc. are NOT recognized keywords.
5. **Fable 5 operational profile**: adaptive thinking always on (cannot be
   disabled — `MAX_THINKING_TOKENS=0` has no effect); safety classifiers
   (cyber/bio) trigger automatic fallback to provider default Opus (Opus 4.8 on
   API) with a transcript notice; docs recommend outcome-not-steps prompting,
   ambiguous problems, skipping verification reminders, and larger task sizing.
   Not the default model; select via `/model fable`. Not available under ZDR.
6. **Tokenizer change affecting compaction/context math**: Fable 5 uses the
   tokenizer introduced with Opus 4.7 — same text produces **~30% more tokens**
   than pre-4.7 models (1M window ≈ ~555k words vs ~750k words on Opus 4.6/Sonnet
   4.6). Relevant to compaction thresholds and file-count budgets in rules.
7. **Deprecations**: Opus 4.1 (`claude-opus-4-1-20250805`) deprecated, retires
   2026-08-05 (no references found in config — no action). Extended thinking
   (`thinking.type:"enabled"`): "Yes (deprecated)" on Opus 4.6/Sonnet 4.6, "No" on
   Fable 5/Opus 4.8/Sonnet 5/Opus 4.7, still "Yes" on Haiku 4.5. Consistent with
   current rules text.
8. **New API surface**: Batch API extended output beta — Opus 4.8/4.7/4.6,
   Sonnet 5/4.6 support up to **300k output tokens** via header
   `output-300k-2026-03-24`. Models API now returns `max_input_tokens`,
   `max_tokens`, and a `capabilities` object. Advanced tool use (beta
   `advanced-tool-use-2025-11-20`): tool search tool, programmatic tool calling,
   `input_examples`.
9. **Claude Code model management**: `fallbackModel` settings array /
   `--fallback-model` chains (max 3, availability-based, per-turn; compaction-aware
   — won't fall back to smaller-context model); `availableModels` +
   `enforceAvailableModels`; org-level effort caps; advisor model
   (`advisorModel` / `--advisor`); fast mode (`/fast`); goal setting
   (docs/en/goal) for Fable 5.

## Deprecated/stale patterns in current config (file:line + fix)

1. **`~/.claude/rules/parallelism.md:84`** — Implementation row says `sonnet`
   (`claude-sonnet-4-6`). Stale: `sonnet` now resolves to `claude-sonnet-5`
   (1M native, xhigh available, intro $2/$10 to Aug 31). Fix: update ID and note
   xhigh availability.
2. **`~/.claude/rules/parallelism.md:82-83`** — Planning and long-horizon rows
   both route to `opus` (`claude-opus-4-8`). Docs now position Fable 5
   (`fable` alias) as the model for "tasks larger than a single sitting" /
   long-running autonomous sessions. Fix: route long-horizon autonomous execution
   to `fable` (with note: $10/$50 = 2x Opus cost; safety-classifier fallback to
   Opus 4.8; thinking always on), keep Opus 4.8 as the cost-conscious alternative.
3. **`~/.claude/rules/parallelism.md:92-93`** — Extended-thinking note is correct
   but incomplete: should also state extended thinking is absent on Sonnet 5 and
   Fable 5 (adaptive only; Fable always-on).
4. **`~/.claude/rules/extended-thinking.md:33-36`** — "Default is `high` on Opus
   4.8 and Sonnet 4.6; `xhigh` on Opus 4.7. Opus 4.8 also supports `xhigh` and
   `max`". Stale/incomplete: default `high` also on Fable 5 and Sonnet 5; Sonnet 5
   supports xhigh/max; Sonnet 4.6/Opus 4.6 support max. Missing: `ultrathink`
   keyword (belongs in "How to request"), `/effort auto`, and the fact that
   unsupported levels clamp down silently.
5. **`~/.claude/rules/skills-guide.md:63`** — `/claude-api` trigger says "model
   migration (4.5→4.6→4.7)". Stale: current migrations are →Opus 4.8, Sonnet
   4.6→Sonnet 5, and Fable 5 adoption.
6. **`~/.claude/skills/plan-mission/SKILL.md:351,402`** — recommends
   `claude-opus-4-8` for autonomous brief execution. Fable 5 is now the
   doc-recommended long-horizon model; at minimum offer `fable` as primary with
   Opus 4.8 fallback (which is literally the built-in classifier-fallback target).
7. **`~/.claude/settings.json:161`** — `"model": "claude-fable-5[1m]"`. The
   `[1m]` suffix is documented only for the `sonnet[1m]`/`opus[1m]` aliases;
   `claude-fable-5[1m]` is an undocumented form and Fable 5's window is natively
   1M. Fix: use `"fable"` or `"claude-fable-5"`. (Works today, but relies on
   undocumented parsing; the docs' recognized-string list covers aliases and
   `claude-*` names, not `claude-*[1m]`.)
8. **`~/.claude/skills/self-improve/SKILL.md:133-134`** — the skill's own
   pre-seeded knowledge block is stale: lists `claude-sonnet-4-6` as a current ID,
   omits `claude-sonnet-5` and the `fable`/`best`-resolves-to-Fable aliases, and
   understates effort support (max on 4.6-gen). Update the pre-seed so future runs
   don't re-litigate.
9. Agent frontmatter sweep (129 agents): only aliases used (109 sonnet, 13 haiku,
   4 opusplan, 3 opus; effort frontmatter only in 3 files, all `high`) — **no
   stale full model IDs in agents**. Alias-based routing silently upgraded to
   Sonnet 5. No `claude-opus-4-1` or 3.x references anywhere in config.

## New capabilities not yet leveraged (what + where)

- **`fable` alias for autonomous runs** → parallelism.md model table +
  plan-mission SKILL.md + autonomous-execution.md (goal-setting via
  docs/en/goal pairs naturally with mission briefs).
- **`fallbackModel` chain** → settings.json (e.g.
  `"fallbackModel": ["claude-opus-4-8", "claude-sonnet-5"]`) — availability
  resilience for long autonomous sessions; compaction-aware since v2.1.178.
- **Sonnet 5 xhigh effort** → parallelism.md effort guidance (implementation
  agents can now escalate to xhigh without moving to Opus).
- **`ultrathink` keyword + `/effort auto`** → extended-thinking.md "How to
  request" section.
- **`ultracode`/workflows** → optional note in extended-thinking.md or
  parallelism.md for hardest interactive sessions (session-only).
- **Batch 300k output beta (`output-300k-2026-03-24`)** → relevant to
  generate-question-bank skill (uses Batch API) and claude-api skill.
- **Advanced tool use betas** (tool search, programmatic tool calling,
  `input_examples`) → claude-api skill reference material.
- **Agent teams** (`CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1`, teammate_idle /
  task_complete hooks, per-teammate model routing) — experimental; already a
  candidate URL (docs/en/agent-teams) from Agent A. Practitioner guidance
  (getpushtoprod 30-tips): 3-5 teammates, 5-6 tasks each, domain separation —
  consistent with existing parallelism.md file-ownership rules.
- **Tokenizer +30% note** → prompting-quality.md / parallelism.md Haiku
  file-count caps and any compaction-threshold assumptions (word-per-token math
  from the 4.6 era overstates capacity by ~30% on Fable 5 / Opus 4.7+).

## Recommended model routing table (diff vs parallelism.md current)

| Role | Current | Recommended | Why |
|---|---|---|---|
| Planning / architecture | `opus` (claude-opus-4-8) | unchanged | Still the right cost/capability point |
| Long-horizon autonomous execution | `opus` (claude-opus-4-8) | **`fable` (claude-fable-5)**, Opus 4.8 as cost fallback | Docs: Fable 5 built for multi-sitting autonomous work; verifies own work; 2x price ($10/$50) |
| Implementation | `sonnet` (**claude-sonnet-4-6**) | `sonnet` (**claude-sonnet-5**) | Alias already resolves there; 1M native, xhigh available, intro $2/$10 to Aug 31 2026 |
| Scoring / dedup / validation | `haiku` (claude-haiku-4-5-20251001) | unchanged | No Haiku 5; still no effort param |

Only the ID strings and the long-horizon row change; alias-based agent
frontmatter needs no edits.

## Warnings (fetch guard)

- No hard failures: all fetched URLs returned 200-equivalent content ≥500 chars.
- Soft warning: Medium article
  (medium.com/@kmhaneem00/9-claude-code-patterns-...) returned only ~2.4KB
  partial content (paywall truncation — 1 of 9 patterns visible). Passes the
  500-char bar but is low-value as a tracked source; do not promote.
- Provenance gate: the only GitHub repo in the search results
  (github.com/jawhnycooke/advanced-claude-code-patterns) FAILED the gate — 8
  stars, created 2025-08-11, last push 2025-08-21. **Not cloned.** No
  github.com/anthropics repos surfaced in either search (Anthropic hits were a
  PDF + webinar pages). Zero clones this run; injection-scan step therefore N/A.

## Coverage

| URL | Result | Size | Bar (>=500) |
|---|---|---|---|
| code.claude.com/docs/en/model-config | 200 | 80,792 chars (persisted) | pass |
| platform.claude.com/docs/en/about-claude/models/overview | 200 | ~28,000 chars | pass |
| anthropic.com/engineering/advanced-tool-use | 200 | ~18,500 chars | pass |
| medium.com/@kmhaneem00/9-claude-code-patterns... | 200 | ~2,400 chars (partial/paywall) | pass, flagged thin-ish |
| getpushtoprod.substack.com/p/30-tips-for-claude-code-agent-teams | 200 | ~8,500 chars | pass |
| WebSearch x2 ("Claude Code advanced patterns 2025", "Claude Code multi-agent best practices") | ok | 9 results each | n/a |

Registry: appended 7 candidate rows to
`~/.claude/skills/self-improve/research-urls.md` (effort docs, Fable 5 launch
page, thinking-steering-and-cost, workflows, goal, advisor, migration-guide) —
no duplicates, active sections untouched.

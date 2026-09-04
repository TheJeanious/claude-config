# Self-Improve Phase 3 — Deduplicated, Scored Findings
Date: 2026-07-23. Sources: Phase 1 agents A/B/C/X, Phase 2 agents D/E/F/G/H.
Rubric: 0-24 dropped; 25-49 → Note; 50-74 capped at Suggestion; 75+ kept as scored.

## Contradiction resolutions

1. **Rules residency** — C/G claimed rules load by pointer ("~70KB kept out of
   resident context"); A/H claimed all 22 rule files are resident every session.
   Resolved by direct re-reading of the current session's injected context: every
   rules/*.md appears in full as global user instructions. **A/H win.**
   prompting-quality.md's "not resident" paragraph is factually wrong.
2. **Effort-level support** — self-improve pre-seed says `max` is Opus 4.8/4.7-only;
   Agent B's live doc read says Opus 4.6/Sonnet 4.6 also support `max`, and Sonnet 5
   supports xhigh/max. **Live docs win** (tier 1); pre-seed is stale (finding C2-g).
3. **arxiv:2604.00025 framing** — pre-seed/config claim "Opus over-elaborates on
   planning tasks"; C's full-text read: zero Claude models, zero planning/agentic
   tasks, single-turn QA only. **Paper text wins.** Practice (brevity constraints)
   retained — independently supported by Anthropic sub-agent guidance (tier 1/3) —
   but the evidence label must be corrected (finding W7). Not frontier-lag: this is
   a citation-accuracy fix, not a rule-vs-research conflict.
4. **Frontier-lag check** — ETH Zurich preprint 2601.20404 (bloated context files
   +>20% cost, no success gain; Medium evidence, High applicability) *supports*
   finding W1 rather than conflicting with any rule. No `[frontier-lag]` suppressions
   were needed this run; no research finding overrode an existing rule.

---

## Critical (must fix before next autonomous run)

**C1 (score 90) — Autonomous template omits the quality-gate permission the
autonomous protocol mandates.** [D]
`templates/autonomous-settings.json` — missing `"Bash(~/.claude/hooks/quality-gate.sh:*)"`
(present in global settings.json:50). `rules/autonomous-execution.md` mandates gates
between every batch → first gate hits a permission prompt with no human present.
Also missing: `Skill(*)` rules, `Bash(~/.claude/hooks/autonomous-toggle.sh off:*)`,
`Bash(command -v:*)`, localhost-curl, everyday utils (sed/awk/echo/touch/jq), and any
`deny` counterweight (`git push --force`, `rm -rf /*`, `Write(.env*)`).
Fix: add the gate + off-toggle + Skill rules + utility set; add a small deny block.

**C2 (score 90) — Ghost MCP servers: Serena and Mem0 are prescribed throughout the
config but configured nowhere.** [A, D, F — three independent confirmations]
No MCP server exists at user scope (`~/.claude/.mcp.json` absent; `~/.claude.json`
mcpServers empty). Yet: `rules/lsp.md:8-11,44-46` mandates Serena tools for all
subagents; `rules/parallelism.md:121` carves a Serena exception; 4 sampled agents
gloss lsp.md as "code navigation for subagents"; `hooks/project-init.sh:24` writes an
unchecked `~/git/serena` path into every repo's `.mcp.json`; templates allowlist 17
mcp__serena/mem0/playwright lines; `CLAUDE.md` + `rules/memory.md` describe a live
Mem0 pipeline; settings.json:107,123-127 allowlist mem0/playwright tools. The
memory-curator promotion path is non-functional; subagent LSP guidance is dead on
arrival; `/sync-claude` strips Serena refs by design, so config tooling already
treats Serena as removed.
Fix (choose one direction): configure the servers at user scope (`claude mcp add
--scope user` for mem0 + playwright; install Serena) — or excise: rewrite lsp.md's
subagent note to Grep/Glob/Read + project typecheck, delete parallelism.md:121
exception, fix 4 agents' Required Rules glosses, guard/remove project-init.sh Serena
block, drop dead mcp__ permissions, and reconcile rules/memory.md with native auto
memory (which is active — 8+ projects have MEMORY.md dirs).

**C3 (score 85) — autonomous-execution.md quality gate contradicts its own commit
discipline.** [F]
Line 75 "exactly one commit per task" vs lines 154-157 mandating `fix(TN):` commits
for gate remediation — first gate-driven fix makes the gate permanently unpassable,
triggering the 2-consecutive-failure STOP on a bookkeeping artifact.
Fix: reword line 75 → "exactly one primary commit per task, plus zero or more
`fix(TN):` commits created by gate remediation."

---

## Warning (should fix)

**W1 (score 90) — All 22 rules/*.md files are resident context in every session
(~15k tokens), contradicting prompting-quality.md's pointer design.** [A, H, X;
supported by preprint 2601.20404]
Zero rule files use `paths:` frontmatter (verified). Biggest single cost lever found.
Fix: add `paths:` frontmatter to file-type-scoped rules (api-design, logging,
observability, error-handling, naming-conventions, testability, testing, environment,
retry-idempotency, api-design…) so they load only when matching files are touched;
rewrite the false paragraph in prompting-quality.md:35-39 to describe actual loading
behavior; then re-decide W9's index question.

**W2 (score 85) — Model routing/version references stale across 7 locations.** [A, B, F, H]
- `rules/parallelism.md:82-95` — sonnet→claude-sonnet-4-6 (now Sonnet 5, 1M native,
  xhigh, intro $2/$10 to Aug 31); long-horizon row should offer `fable`
  (doc-recommended for multi-sitting autonomous work; 2x Opus price; classifier
  fallback→Opus 4.8) with Opus 4.8 as cost alternative; add tokenizer note (Fable
  5/Opus 4.7+ ≈ +30% tokens — affects file-count/compaction math).
- `rules/extended-thinking.md:33-37` — defaults stale/incomplete; add `ultrathink`
  keyword, `/effort auto`, silent clamp-down of unsupported levels; Sonnet 5/Fable 5.
- `rules/skills-guide.md:63` — "(4.5→4.6→4.7)" → version-free "model migration".
- `skills/plan-mission/SKILL.md:351,402` — offer `fable` primary, Opus 4.8 fallback.
- `settings.json:161` — `"claude-fable-5[1m]"` is undocumented; use `"fable"`.
- `skills/self-improve/SKILL.md:115-150` pre-seed block — add Sonnet 5, fable/best
  aliases, corrected effort table (max on 4.6-gen).
- `post-compact-context.md:17-19` + extended-thinking/parallelism duplication —
  regenerate table ONCE in parallelism.md; others become pointers (merges H-R5).

**W3 (score 90) — Orphaned hooks: check-complexity.py and session-start.sh exist but
are never registered.** [A, D]
No PostToolUse or SessionStart blocks in settings.json:162-200; the whole
complexity-gate stack (script, setup-complexity.sh, .venv, requirements.txt, lizard
refs) is dead code. Script's MultiEdit matcher is stale (tool no longer exists) and
it uses the legacy `{"decision":"block"}` schema.
Fix: register both (PostToolUse matcher `Write|Edit`; SessionStart) or delete; move
project-init.sh from UserPromptSubmit to SessionStart at the same time (per-prompt
cost for session-scoped work).

**W4 (score 85) — ~35 stale/dead permission entries in global settings.json.** [D]
14 entries reference `/Users/scottseely/` (different user, can never match); 6
echo-literal variants; broken JSON-mangled mem0 curl at line 78; superseded jiti
literals; project-specific pnpm/localhost/pkill/xargs-kill entries; 9 comment-string
permissions in repo-local settings files; `additionalDirectories` over-breadth
(`/Users/jeanseely` subsumes the rest; /tmp≡/private/tmp).
Fix: purge list per Agent D §2; add small generic set (cat/head/tail/wc/sort/diff/rg/
bash -n, echo:*); decide consciously on home-wide access.

**W5 (score 85) — /tmp used as durable state; checkpoints resume without identity
checks; recount script staged stale.** [E]
- `skills/code-review` Step 0 resumes `/tmp/code-review-findings.md` with no
  scope/HEAD fingerprint → wrong-code review on stale checkpoint. Also Step 1
  inventories the whole repo regardless of scope (floods 11 agents; violates the
  20-30-file cap) and lacks a checklist→subagent_type mapping.
- `skills/review-pr` — same stale-checkpoint hazard (no number/head_sha compare) AND
  reads local files without verifying checkout == PR head_sha.
- `skills/recount` — 340-line script pasted in SKILL.md and staged to
  `/tmp/recount_recipes.py`; build-cookbook/update-cookbook execute the possibly-stale
  copy; table-rewrite regexes fail silently on format drift.
Fix: fingerprint checkpoints (repo + HEAD + scope) and validate on resume; move
recount script to `skills/recount/scripts/` and run from there in all three skills;
add post-substitution assertions; scope code-review's inventory + add split rule.

**W6 (score 80) — sync-claude mutates ~/.claude across 9 phases with no checkpoint,
no post-strip verification, and commits without review.** [E]
Fix: `.sync-progress.md` per-phase checkpoint; frontmatter sanity check after Serena
stripping; present diff summary + confirm before Phase 8 commit.

**W7 (score 85) — Self-perpetuating citation misattribution of arxiv:2604.00025.**
[C, G, H]
Paper tested 31 open-weight models — zero Claude, zero planning/agentic tasks — yet:
`skills/plan-mission/SKILL.md:412-413` ("Opus over-elaborates on planning tasks"),
`skills/self-improve/SKILL.md:233-245` (pre-seed re-injects the inflated claim into
every future run) and `:798-799`, `rules/prompting-quality.md:98-99` (unsourced
"Opus-tier models over-elaborate"). Year cited inconsistently (2025 vs 2026).
Fix: keep the brevity practice; rewrite the pre-seed to describe the paper
accurately; cite Anthropic sub-agent guidance instead of the preprint; strip the
parentheticals at plan-mission:412 and self-improve:798; align the year (2026).

**W8 (score 75) — Skill frontmatter lacks vendor-recommended "pushy" trigger
vocabulary (systemic, 3/3 sampled; Claude undertriggers skills).** [C, G]
Model-side skill selection sees only frontmatter; CLAUDE.md's trigger table only
helps the orchestrator. Fix: append one trigger-phrase sentence to descriptions,
starting with `fix`, `simplify`, `code-review`, `plan-mission`. Same mechanism for
agent descriptions (persona-marketing style → behavior-first; copy
memory-curator.md:3 pattern) as a follow-on.

**W9 (score 85) — CLAUDE.md is 4,898 B (> its own 4KB cap), duplicates the
skills-guide trigger table, and its rules index omits 5 of 22 rule files.** [F, G, H, C]
Index missing: environment, naming-conventions, pr-workflow (load-bearing —
code-principles delegates to it), retry-idempotency, skills-guide. Trigger table
(lines 23-45, ~400 resident tokens) duplicates skills-guide.md + native skill
descriptions. Fix: cut table to 6-8 most-missed triggers; compress "On Compaction"
(H-V1 rewrite); then either add the 4 missing index entries or — if W1 resolves with
rules remaining resident — delete the index entirely. Result ~3.6KB.

**W10 (score 80) — backend-developer.md contradicts itself and observability.md on
latency.** [F, H] Line 8 (SLO-first) vs line 34 ("under 100ms p95" hard-coded).
Fix: line 34 → "Meet the service's p95 target — monitor with RED metrics."

**W11 (score 80) — Agent tool lists contain nonexistent tools and violate the
config's own 3-5 cap.** [F, E]
typescript-pro.md:4 (11 entries incl. tsc/jest/webpack), api-designer.md:4 (9 incl.
postman/swagger-ui); 7 book-* skills declare 8 tools incl. Bash/Agent for prose work;
book-research lacks the WebSearch/WebFetch it actually needs.
Fix: trim agents to Read/Write/MultiEdit/Bash; book skills to Read/Write/Glob
(+WebSearch/WebFetch for book-research only).

**W12 (score 80) — testing-setup scaffolds 80/80/80 coverage vs rules/testing.md's
90/90/90 with no stated rationale.** [E]
Fix: one line — "80 as scaffold floor; raise to 90 per testing.md once real tests
exist" (or align outright).

**W13 (score 80) — Hook defects: autonomous-toggle.sh clobbers its backup on repeat
'on' (evidence: stale settings.autonomous.json/pre-autonomous.json pair in repo);
project-init.sh writes the Serena path with no existence check and runs per-prompt;
quality-gate.sh has no per-gate timeout (autonomous stall risk; macOS needs
gtimeout guard).** [D]
Fix: guard backup copy with `! -f BACKUP`; `[ -d "$SERENA_DIR" ] || exit 0` (or
remove per C2); move to SessionStart; wrap gates in timeout.

**W14 (score 75) — Required Rules entries use bare filenames a blank-slate subagent
cannot resolve.** [F] Fix: prefix `~/.claude/rules/` everywhere (backend-developer,
code-reviewer, typescript-pro sampled; likely systemic).

**W15 (score 80) — cloud-architect.md is the only Opus agent lacking the brevity/
output-format line mandated by prompting-quality.md.** [C] Fix: add one line.

**W16 (score 75) — api-designer.md omits security.md from Required Rules.** [F]
The agent designing external interfaces lacks the input-validation/authz rule.
Fix: add security.md; drop lsp.md (per C2).

**W17 (score 75) — file-organizer duplicate-detection command can never match, and
its "log all moves for undo" promise has no mechanism.** [E]
`md5 | sort | uniq -d` sorts hash+path lines so uniq -d never fires.
Fix: hash-only pipeline; write moves to a timestamped manifest; verify counts.

**W18 (score 75) — code-reviewer.md checklist demands checks its disallowedTools
forbid.** [F] Coverage-report/perf validation need Bash. Fix: rephrase to
read-only-verifiable form (flag absence, never claim percentages).

---

## Suggestion

**S1 (70) — Document background-subagent semantics** (background by default since
v2.1.198, restricted toolset — no LSP, no nested subagents, concurrency env caps,
`isolation: worktree`, `skills:` preload, `maxTurns`) in parallelism.md/
autonomous-execution.md; agent prompts must not assume niche tools exist. [A]
**S2 (70) — Explore agent cost regression**: now inherits main model (Fable/Opus)
instead of Haiku. Add user-level `~/.claude/agents/Explore.md` override with
`model: haiku` (docs endorse). [A]
**S3 (65) — fallbackModel chain** in settings.json (e.g. ["claude-opus-4-8",
"claude-sonnet-5"]) for autonomous availability resilience. [B]
**S4 (70) — Remove boilerplate model-routing line from 17+ non-agent-spawning
skills**; keep per-phase tables only where agents launch. [E]
**S5 (70) — Merge build-cookbook into update-cookbook** (already diverging: stop-on-
error clause) and add PDF output verification (test -s + mtime) per doc-pdf pattern. [E]
**S6 (75→Suggestion by choice) — Split skills/self-improve/SKILL.md (804 lines)**:
move Phase 1/2 agent specs (~265 lines) and the model pre-seed registry to
references/ files loaded per phase, each with an explicit output-file line. [C, G, E]
**S7 (70) — Port the .X-progress.md resumability pattern** to plan-mission
(user-confirmed decisions lost pre-Phase-7; also: branch name never established),
fix (iteration history), upgrade-deps (add clean-tree/baseline preflight + rollback
line). [E]
**S8 (65) — post-compact-context.md calibration**: delete "Commit Format (restored)"
(violates own charter); compress Recovery to 5 lines; add the genuinely-lost items —
re-invoke mid-flight skill, re-verify write-set ownership, re-read .agent-notes/.
If W1 keeps rules resident, Model Routing + Autonomous Restraint sections are
redundant too. [F, H]
**S9 (65) — Scope enterprise rules**: one-line preamble on observability.md and
testing.md exempting static-content/doc-generation/personal-tooling projects. [F]
**S10 (60) — Missing rule categories**: frontend/React conventions, CI/CD pipeline
standards, documentation standards, a11y floor — add lightweight rules or explicit
"intentionally no rule" notes. [F]
**S11 (65) — Verbose-prose compressions** (H rewrites provided): api-designer
"Design Workflow" filler (delete :13-27), environment.md code block, retry-
idempotency implementation block, architect-reviewer 3x blast-radius, backend-
developer rule restatements, parallelism commit-spec inline, self-improve tier-
hierarchy restatement, research-sources second example. [H]
**S12 (65) — Docs-drift checks + preflights**: compliance-setup (Termly/Canny/
SendGrid + legal-translation review flag), testing-setup (vitest-pool-workers),
doc-xlsx (`command -v soffice`), explore (`gh auth status` + clone confirm >3 repos
+ actually-parallel per-repo agents), changelog-generator (no-tags fallback),
sandbox (`docker info` preflight + detect-dir cleanup). [E]
**S13 (60) — WebFetch(*) → bare WebFetch** in settings.json:73 + template:41
(undocumented form). [D]
**S14 (65) — Notification hook** (permission-prompt chime — completes the existing
attention system) and PreCompact snapshot hook. [D]
**S15 (60) — Promote read-only utility permissions to global** (cat/head/tail/wc/
sort/diff/rg/bash -n) so interactive sessions stop prompting. [D]
**S16 (60) — retry-idempotency.md 5s cap unreachable** with 3 attempts — note it
binds only when callers raise maxAttempts, or drop. [F]
**S17 (55) — it-ops-orchestrator**: no Required Rules; cannot dispatch the agents it
routes to — reposition as triage agent returning a routing plan. [F]
**S18 (55) — naming-conventions.md TS-centric symbol rules applied globally** — add
language-idiom scope line (PEP 8, Rust). [F]
**S19 (55) — security-auditor.md restructure**: vague-adverb checklist, zero
headers, 8-item sections — convert to code-reviewer.md style. [G]
**S20 (50) — Soften/cite "validated empirically"** (prompting-quality.md:78) and
register-shifting claims. [C, G]
**S21 (55) — commit skill divergence**: mandatory Jira footer vs commits.md spec vs
harness Co-Authored-By — reconcile or mark project-specific. [E]
**S22 (55) — memory.md write duty vs read-only agents** — add "read-only agents
report observations in final output for the orchestrator to record." [F]
**S23 (50) — Prune/sharpen saturated discovery-query themes** (human-AI collab,
code-metrics) in research-urls.md. [X]

## Note (score 25-49 or informational)

**N1** — Delete stale `.claude/settings.autonomous.json` + `settings.pre-autonomous.json`
toggle artifacts (evidence for W13). [D]
**N2** — code-review SKILL contradictory verdict placement (:488 top vs :497 end —
delete the end instruction) and routing-table row order. [H]
**N3** — self-improve Agent G rubric pointer dangles ("same rubric as /code-review"
— not loaded during runs); point at the Phase 3 rubric below instead. [H]
**N4** — code-reviewer.md:12 vs :15 duplicate security checklist items — merge. [H]
**N5** — notify-on-stop.sh never clears start file (inflated durations); shebang
inconsistency; check-complexity.py swallows exceptions silently — log to
~/.claude/logs. [D]
**N6** — `cleanupPeriodDays` unset; projects/ + file-history/ grow unbounded. [A]
**N7** — health-journal-entry: no existence check for journal repo. generate-
question-bank: no schema validation of question JSON; ships reviewed:false. [E]
**N8** — jira skill: no handling for unconnected atlassian MCP. review skill: state
its niche vs /code-review to stop checklist drift. [E]
**N9** — Registry/fetch-guard: changelog page truncates before Jun 15 (Apr 24–Jun 10
unaudited — add GitHub CHANGELOG.md raw as supplementary source, candidate already
filed); anthropic.com/news/the-making-of-claude-code guessed URL 404'd (not a
registry entry). [A]

## Positives (for the report; not tasked)

- parallelism.md 9-section agent-prompt contract and autonomous-execution.md
  compaction discipline exceed all published art found (C, G confirmed w/ evidence).
- All Opus-routed skill phases pass the brevity/output-shape standing check (G).
- Hook discipline: set -euo pipefail everywhere, role-correct fail-open/closed (D).
- Setup-skill family (auth/payments/analytics/i18n) + doc-pdf + plan-mission are
  near-exemplary on resumability, verification, docs-drift, operational readiness (E).
- Zero intensity-caps language; scoped directives throughout (G #9).
- Cross-file merge-strategy consistency; code-reviewer anti-hallucination guard (F).
- Agent frontmatter is fully alias-based — no stale model IDs in 129 agents (B).

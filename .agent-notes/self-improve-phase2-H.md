# Self-Improve Phase 2 — Agent H: Tightening Audit
Date: 2026-07-23. Read-only audit. Measurements: `wc -c CLAUDE.md` = 4898 bytes;
post-compact-context.md = 31 lines; largest rules: skills-guide.md 183, autonomous-execution.md 179,
architecture.md 129, parallelism.md 121, prompting-quality.md 117 lines (rules total 1723 lines).

---

## Bloat

**B1 — Warning — Entire rules/ directory is resident in every session, contradicting prompting-quality.md's pointer design.**
`~/.claude/rules/*.md` (all 22 files) + `prompting-quality.md` ("Instruction bloat" section, ~lines 30-40).
Direct evidence: in this session's injected context, every rules file appears in full, each labeled
"user's private global instructions for all projects" — not loaded by pointer. prompting-quality.md
claims "Rules are referenced by pointer from CLAUDE.md, not @-imported, so they are not all
resident — keep it that way." That claim is false in practice. Cost: ~62KB ≈ **~15,000 tokens per
session**, dwarfing every other finding in this audit combined.
Fix: identify the injection mechanism (check settings.json / harness memory-dir behavior — newer
Claude Code versions may auto-load `~/.claude/rules/` as managed instructions). Then either
(a) move rules out of the auto-load path to restore pointer semantics, or (b) accept residency and
delete now-redundant duplication: the CLAUDE.md rules index (lines 61-78), post-compact-context.md
sections that restate resident rules (see PC3), and agent-body restatements (R4). Update the
prompting-quality.md paragraph to describe actual behavior either way.

**B2 — Warning — CLAUDE.md exceeds its own 4KB limit.**
`CLAUDE.md` (4898 bytes) vs `prompting-quality.md` "Keep them under 4KB."
Fix: trim the skill-trigger table (lines 23-45, the largest block; see R1) to the 6-8
highest-frequency triggers and compress the On Compaction section (V1). Both together bring the
file to ~3.6KB.

**B3 — Note — No rule file exceeds 200 lines; two are approaching.**
`rules/skills-guide.md` (183) and `rules/autonomous-execution.md` (179).
Fix: no action now; treat 200 as a hard stop on the next addition to either file — split
skills-guide.md into skills vs agents halves if it grows.

**B4 — Note — No sampled agent file exceeds 300 lines** (largest sampled: it-ops-orchestrator.md, 50
lines). post-compact-context.md (31 lines) is well under the 120-line flag. No action.

---

## Redundancy

**R1 — Warning — CLAUDE.md trigger table duplicates skills-guide.md nearly wholesale.**
`CLAUDE.md:23-45` (20 rows) vs `rules/skills-guide.md:11-123` (every CLAUDE.md row has a
near-identical skills-guide row, e.g. `/fix`, `/code-review`, `/update-cookbook`,
`/health-journal-entry`). The harness additionally injects all skill descriptions natively, making
a third copy of the trigger data. Cost: ~400 tokens per session (resident).
Single source of truth: skills-guide.md (+ native skill descriptions).
Fix: cut CLAUDE.md's table to the 6-8 triggers most often missed proactively (`/fix`,
`/code-review`, `/plan-mission`, `/update-config`, `/simplify`, cookbook family as one row);
keep the existing pointer to skills-guide.md for the rest.

**R2 — Suggestion — backend-developer.md body restates rules it already requires.**
`agents/01-core-development/backend-developer.md:10-16` (API Design: versioning `/v1/`/`/v2/`,
`{error, message}` envelope, pagination, schema validation) duplicates `rules/api-design.md`
(referenced at line 59); lines 25-31 (input validation at boundaries, parameterized queries,
no interpolation) duplicate `rules/security.md` (referenced at line 66). Cost: ~150 tokens per
invocation. Single source: the rule files.
Fix: keep only agent-specific bullets (OpenAPI spec requirement, JWT rotation, RBAC, audit
logging, p95 target, DLQ handling); delete bullets restating a Required Rule verbatim.

**R3 — Suggestion — architect-reviewer.md states blast-radius ordering three times in 13 lines.**
`agents/04-quality-security/architect-reviewer.md:9` ("system-first blast radius (data model →
API contracts → service dependencies → files)"), `:11` ("Assess blast radius in order: (1) data
model, (2) API contracts, (3) service dependencies, (4) files"), and `:13` + `:17` (pointers to
architecture.md, which defines it).
Fix: delete line 11; shorten line 9's parenthetical to "system-first blast radius per
`architecture.md`".

**R4 — Suggestion — plan-mission Phase 2 restates architecture.md's blast-radius section in full.**
`skills/plan-mission/SKILL.md:58-84` (~180 words: four Layer blocks with per-layer questions)
duplicates `rules/architecture.md` "Blast radius" (lines ~5-20). plan-mission runs in the main
session where architecture.md is available (and currently resident, see B1).
Fix: compress to: "Work through the four blast-radius layers of `architecture.md` in order —
data model, API contracts, service dependencies, files — answering each layer's questions before
producing the file table." Keep the file-table template.

**R5 — Suggestion — Extended-thinking deprecation and effort defaults stated in two rules files.**
`rules/parallelism.md:91-94` ("Extended thinking is deprecated on Sonnet 4.6 and removed on
`claude-opus-4-8`... `budget_tokens` is a legacy pattern") vs `rules/extended-thinking.md`
"Thinking depth" (defaults per model, "Do NOT use `budget_tokens` — deprecated on Sonnet 4.6,
removed on Opus 4.8", cross-pointer back to parallelism.md). Circular cross-references, same facts.
Single source: extended-thinking.md (it owns thinking behavior).
Fix: in parallelism.md, replace the block-quoted note under the model table with one line:
"Effort/thinking details: see `extended-thinking.md`."

**R6 — Suggestion — self-improve Agent X restates the research-sources tier hierarchy.**
`skills/self-improve/SKILL.md:291-298` re-lists tiers 1-5 with definitions duplicating
`rules/research-sources.md`. The agent is already told to "evaluate against
`research-sources.md` tier".
Fix: keep only the deltas ("Tier 3: only if published ≤18 months by a named org with a track
record; Tier 5: locate-only, never add as candidate"); drop the tier definitions.

**R7 — Suggestion — parallelism.md restates the commit spec inline.**
`rules/parallelism.md` agent-prompt-structure item 9 repeats "`type(scope): description` ≤72
chars, lowercase, no period" — already in `rules/commits.md` (source of truth), `CLAUDE.md:55-57`,
and `post-compact-context.md:21-24`.
Fix: item 9 becomes "One commit per completed task; message format per `~/.claude/rules/commits.md`."

**R8 — Note — self-improve Phase 3 rubric duplicates code-review Step 4 rubric; internal pointer is
inconsistent.** `skills/self-improve/SKILL.md:641-649` (0/25/50/75/100 rubric) is a near-verbatim
copy of `skills/code-review/SKILL.md:390-401`; meanwhile self-improve:486 (Agent G) says "the same
rubric as `/code-review`" — a pointer to a skill that is NOT loaded during a self-improve run.
Cross-skill duplication is acceptable (skills must be self-contained), but the dangling pointer is
not. Fix: change Agent G's line to "using the Phase 3 rubric below."

**R9 — Note — arxiv:2604.00025 rationale cited in 5 locations.**
`rules/prompting-quality.md` ("Scale-aware brevity constraints" — canonical),
`skills/plan-mission/SKILL.md:412`, `skills/self-improve/SKILL.md:233-245` (Agent C pre-seed —
legitimately needed), `skills/self-improve/SKILL.md:798-799`, `rules/parallelism.md` (Opus
compensation, uncited but same content). The behavioral instructions must stay; the repeated
"(per arxiv:2604.00025 — Opus over-elaborates...)" parentheticals need not.
Fix: strip the citation parentheticals from plan-mission:412 and self-improve:798; keep the
instructions themselves.

**R10 — Note — code-reviewer.md checklist has two items that are the same check.**
`agents/04-quality-security/code-reviewer.md:12` ("Zero critical security issues verified") and
`:15` ("No high-priority vulnerabilities found").
Fix: merge into one item: "No critical or high-priority security vulnerabilities."

---

## Verbose prose

**V1 — Suggestion — CLAUDE.md "On Compaction" (lines 85-93).** ~55 words of explanation across 9
lines. Rewrite (~26 words, >50% compression, supports B2):
> ## On Compaction
> CLAUDE.md reloads from disk verbatim after compaction. A `PostCompact` hook injects
> `~/.claude/post-compact-context.md` — the autonomous recovery sequence, content not in any
> instruction file.

**V2 — Warning — api-designer.md "Design Workflow" is pure filler.**
`agents/01-core-development/api-designer.md:13-27` — three phase headers whose entire content is
"Understand business requirements and technical constraints" / "Create comprehensive API designs
with full documentation" / "Optimize for API usability and adoption". Zero actionable content;
~35 words + 6 headers. Fix: delete lines 13-27 entirely (100% compression, nothing lost).

**V3 — Suggestion — environment.md startup-validation code block illustrates an already-clear rule.**
`rules/environment.md:11-22` (~70 words incl. 10-line TS block). Rewrite (~28 words):
> Validate all required env vars at startup, before accepting traffic. Throw a clear
> "Missing required environment variable: X" — never let missing config surface as a cryptic
> runtime error.

**V4 — Suggestion — retry-idempotency.md 26-line implementation block restates the fully-specified
policy above it.** `rules/retry-idempotency.md:37-62`. The policy section already defines attempts,
backoff, jitter, and non-retryable rules. Rewrite (~24 words):
> Implement as `withRetry(fn, maxAttempts = 3, baseDelayMs = 100)`: exponential backoff with
> ±20% jitter, 5s cap; rethrow non-retryable errors (4xx except 429) immediately.

**V5 — Note — research-sources.md "How to cite" has two examples plus a closing rationale sentence
for a non-counterintuitive rule.** `rules/research-sources.md:76-93`. Fix: keep one example
(the USENIX one), delete the second and the trailing "Citing sources in code comments serves
future maintainers..." sentence (~45% of section).

**V6 — Note — it-ops-orchestrator.md routing examples over-illustrate a clear routing table.**
`agents/09-meta-orchestration/it-ops-orchestrator.md:36-49` — three examples (~15 lines) after an
explicit domain-routing list. Fix: keep Example 1 only; delete Examples 2-3 (~10 lines).

---

## Dead content

**D1 — Suggestion — Stale model-migration chain in skills-guide.**
`rules/skills-guide.md:63` — `/claude-api` row says "model migration (4.5→4.6→4.7)" while
`rules/parallelism.md:82-92` and `rules/extended-thinking.md` are already on Opus 4.8.
Fix: change to "model migration" (version-free), so it can't go stale again.
(`CLAUDE.md:40` has the same row without versions — already correct.)

**D2 — Suggestion — CLAUDE.md rules index is out of date.**
`CLAUDE.md:61-78` lists 17 rule files; the directory has 22. Missing: `environment.md`,
`naming-conventions.md`, `pr-workflow.md`, `retry-idempotency.md` (and `skills-guide.md`, which
is referenced separately at line 21). An incomplete index silently hides rules from task-scoped
lookup. Fix: add the four missing one-line entries — or, if B1 resolves in favor of residency,
delete the index entirely (rules would be in context anyway), which also solves B2.

**D3 — Suggestion — code-review skill gives two contradictory verdict-placement instructions.**
`skills/code-review/SKILL.md:488-489` ("State the verdict on its own line in bold **at the top**
of the final report") vs `:497-498` ("**End** with a one-line verdict"). Fix: delete lines
497-498; top placement is the load-bearing instruction.

**D4 — Note — code-review Model Routing table rows are out of execution order.**
`skills/code-review/SKILL.md:16-20` lists Step 2, Step 4, then Step 3. Fix: reorder rows 2/3/4.

**D5 — Note — Citation year mismatch for the same paper.**
`rules/prompting-quality.md` ("arxiv:2604.00025 (Hakim, 2026 — preprint)") vs
`skills/self-improve/SKILL.md:233` ("Hakim, 2025 — preprint"). One is wrong. Fix: verify the
paper's actual year on next research run and align both (arxiv ID 2604.* implies 2026-04).

**D6 — Note — backend-developer.md contradicts itself on the latency target.**
`agents/01-core-development/backend-developer.md:8` ("meet the per-endpoint p95 latency target
defined for the service") vs `:34` ("Response time under 100ms p95"). The line-8 form appears to
be the later, deliberate generalization; line 34 is a stale leftover. Fix: change line 34 to
"Meet the service's p95 target — monitor with RED metrics."

**No open `<!-- Code review: ... -->` comments and no TODO/REVISIT markers found** in CLAUDE.md,
post-compact-context.md, rules/, or the sampled agents (grep verified).

---

## post-compact calibration

post-compact-context.md is 31 lines / 5 sections — broadly well-calibrated. Specific findings:

**PC1 — Suggestion — Recovery section exceeds the 6-line flag threshold.**
`post-compact-context.md:6-15` — 10 lines. Compressible to 5 with no lost behavior:
> ## Autonomous Execution Recovery
> If a mission brief is active: re-read the brief's `README.md` and `decision-journal.md` from
> disk (never trust the compacted summary), check `[x]`/`[ ]` task markers, read the current
> batch's `overview.md`, resume from the first incomplete task.

**PC2 — Note — Header preamble is 5 lines; 2 carry no behavior.**
`post-compact-context.md:1-5` — lines 3-4 ("This file is injected automatically... must not be
paraphrased") describe the mechanism, which `CLAUDE.md:91-93` already states. Fix: keep the title
and "restores critical behavioral rules — do not paraphrase" as one line; delete the rest.

**PC3 — Warning — "Commit Format (restored)" violates the file's own charter.**
`post-compact-context.md:21-24` vs `CLAUDE.md:55-57` (which survives compaction verbatim and
carries the same spec + pointer) and `rules/commits.md`. CLAUDE.md:91-93 defines this file as
"for content that isn't in any instruction file" — commit format is in two instruction files.
Fix: delete the Commit Format section (4 lines saved per compaction event). If B1 resolves with
rules/ remaining resident, "Model Routing (restored)" (:17-19) and "Autonomous Restraint
(restored)" (:26-30) are likewise redundant with resident `parallelism.md` and
`autonomous-execution.md` and can be deleted too — leaving only the Recovery section, the one
piece genuinely not in any auto-restored file. If B1 resolves back to pointer-loading, keep
Model Routing and Autonomous Restraint (they'd be the only post-compaction copies).

---

## Estimated recoverable tokens

| Fix | Scope | Approx. savings |
|-----|-------|-----------------|
| B1 (rules residency) | every session | ~15,000 tokens (if pointer semantics restored) |
| R1 + V1 + D2 (CLAUDE.md trim) | every session | ~450 tokens; brings file under 4KB |
| PC1-PC3 | every compaction event | ~120 tokens |
| R2, V2, V6, R3, R10 | per agent invocation | ~50-200 tokens each |
| V3, V4, V5, R5, R6, R7 | per task-scoped rule read | ~40-150 tokens each |

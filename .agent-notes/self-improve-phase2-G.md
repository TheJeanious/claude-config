# Phase 2 — Agent G: Prompt Structure Audit

Date: 2026-07-23. Read-only. Checklist derived from Agent C's Phase 1 findings
(`.agent-notes/self-improve-phase1-C.md`). Sample audited: all 22 files in
`~/.claude/rules/`, `~/.claude/CLAUDE.md`, agents `backend-developer.md`,
`api-designer.md` (01-core), `code-reviewer.md`, `security-auditor.md`
(04-quality), `memory-curator.md` (09-meta), and SKILL.md for `plan-mission`,
`code-review`, `self-improve`.

---

## Standing check — scale-aware brevity constraints (arxiv:2604.00025)

Opus-routed prompts in the sample and their status:

| Location | Routes to Opus | Brevity constraint | Output shape | Verdict |
|---|---|---|---|---|
| `skills/plan-mission/SKILL.md:403` (Phase 3, architecture decisions) | Yes (Opus + adaptive thinking) | Yes — `:414-415` "Return only the architecture decisions... No prose introduction or trailing summary" | Yes — "numbered ADR list, one sentence each for Context / Decision / Consequences" | PASS |
| `skills/plan-mission/SKILL.md:405` (Phase 5, task decomposition) | Yes | Yes — `:416-417` "Return only the task breakdown... No prose introduction or trailing summary" | Yes — "numbered task list with write-set, read-set, and acceptance criteria per task" | PASS |
| `skills/plan-mission/SKILL.md:351,402` (autonomous brief execution) | Yes (`claude-opus-4-8`) | N/A — this is the executor session whose deliverable is commits/files, not a returned summary; per-task output contracts come from `parallelism.md` task specs | N/A | N/A (rationale stated) |
| `skills/self-improve/SKILL.md:795-799` (Phase 3 dedup when >20 findings) | Conditional Opus | Yes — `:797-798` "Return only the deduplicated, scored findings list — no preamble, no trailing summary" | Yes — scored findings list with 0-100 rubric defined at `:641-649` | PASS |
| `skills/code-review/SKILL.md:14-20` | No Opus routing (sonnet + haiku only) | — | — | N/A |
| All 5 sampled agent files | `model: sonnet` in every frontmatter (backend-developer.md:5, api-designer.md:5, code-reviewer.md:5, security-auditor.md:5, memory-curator.md:5) | — | — | N/A |

**Result: zero Warnings from the standing check within the sample.** Every
Opus-routed skill phase carries both an explicit conciseness constraint and a
defined output shape. Agent C's pre-seeded Misaligned file
(`agents/03-infrastructure/cloud-architect.md`, the only Opus agent lacking a
brevity line) is OUTSIDE this sample; not re-verified here — carry Agent C's
finding forward to Phase 3 as-is.

---

## Findings

### Critical

None.

### Warning

**W1 — Misattributed research claim propagated through the audit machinery
itself (systemic, 3 files). Confidence: 75.**

Agent C's full-text read of arxiv:2604.00025 established: 31 open-weight models,
**zero Claude/Anthropic models tested**, single-turn QA benchmarks only, **no
planning or agentic tasks**. The config asserts otherwise in three places:

- `skills/plan-mission/SKILL.md:412-413` — "(per arxiv:2604.00025 — Opus
  over-elaborates on planning tasks without explicit constraints)". The paper
  tested neither Opus nor planning tasks.
- `skills/self-improve/SKILL.md:233-245` — the pre-seeded finding block states
  "explicit brevity constraints on Opus-tier agents yield up to 26 percentage
  point accuracy gains" and "planning tasks show the sharpest reversal". This
  block re-seeds every future run of the loop with the inflated claim — it is
  self-perpetuating, which is why this is a Warning rather than a Suggestion.
- `skills/self-improve/SKILL.md:799` — "(per arxiv:2604.00025 — Opus
  over-elaborates without it)".
- `rules/prompting-quality.md:94-99` is the closest to correct (hedges "not
  validated on planning tasks or Opus-tier agents specifically") but line 98-99
  still asserts "Opus-tier models over-elaborate without explicit constraint"
  with no source.

Correct form: keep the brevity practices (independently supported by Anthropic's
sub-agent guidance that agents return condensed, distilled summaries) but cite
that guidance instead of the preprint, and rewrite the pre-seeded block in
self-improve/SKILL.md:233-245 to describe what the paper actually shows (general
LLMs, QA benchmarks, no Claude, no agentic tasks). The practice is fine; the
evidence label is wrong.

**W2 — Skill frontmatter descriptions lack "pushy" trigger vocabulary
(systemic — 3/3 sampled skills; principle 7, Partially Misaligned per Agent C).
Confidence: 75.**

Vendor guidance (anthropics/skills skill-creator: Claude "undertriggers" skills;
make descriptions "pushy" with explicit trigger phrases) is not applied in any
sampled frontmatter:

- `skills/plan-mission/SKILL.md:3-7` — describes what it does and its input;
  no "use when the user asks to plan/spec/break down a feature..." phrasing.
- `skills/code-review/SKILL.md:3-8` — capability list + scope default; no
  trigger phrases ("use whenever the user asks for a review, pre-merge check,
  'look over my changes', etc.").
- `skills/self-improve/SKILL.md:3-9` — has a soft when ("Run this
  periodically...") but no trigger vocabulary.

CLAUDE.md:31-56 compensates with an orchestrator-side trigger table, but
model-side skill selection sees only the frontmatter description. Since 3/3
sampled files show it, treat as a systemic pattern across `skills/` (matches
Agent C's repo-wide observation). Correct form: append one sentence of trigger
phrasing to each description, starting with the highest-traffic skills
(Agent C's candidates: `fix`, `simplify`, `code-review`).

### Suggestion

**S1 — `skills/self-improve/SKILL.md` violates progressive disclosure at 804
lines (principle 8 outlier confirmed). Confidence: 75.**
Verified `wc -l` = 804; only companion file is `research-urls.md`. Largest
official Anthropic skill is 541 lines with heavy `references/` use. Concrete
split: Phase 2 agent specs D-H (`:351-616`, ~265 lines) load whole even when
resuming at Phase 3+; the Agent B pre-seeded model/effort registry (`:115-150`)
is reference data, not procedure. Move both into `references/` files read on
demand by the phase that needs them. `skills/code-review/SKILL.md` at 534 lines
is borderline (see N1).

**S2 — CLAUDE.md exceeds its own instruction-bloat budget. Confidence: 75.**
`wc -c` = 4,898 bytes vs `rules/prompting-quality.md:28` "Keep them under 4KB".
Agent C recorded this as "at the edge"; it is in fact over (4,898 > 4,096).
Fix: trim ~800 bytes on next edit — the Key-triggers table (CLAUDE.md:33-53)
duplicates rows now also present in `rules/skills-guide.md` trigger tables and
is the largest single block.

**S3 — `agents/04-quality-security/security-auditor.md` is the weakest file in
the sample against three Aligned principles. Confidence: 75.**
- Right-altitude (principle 1): checklist at `:10-18` is vague-guidance
  altitude — "Controls assessed thoroughly", "Risks evaluated properly",
  "Findings documented comprehensively" are aspirational adverbs, not
  heuristics an agent can act on. Contrast the same repo's
  `code-reviewer.md:9-19`, which pairs each item with a verifiable criterion.
- Structure (principle 3): the body `:10-119` is the only sampled file with
  zero markdown headers — eleven flat "label:" list blocks.
- Constraint budget (principle 5): list blocks run 8 items each (e.g. `:20-28`,
  `:30-38`), above the ≤6-per-section guideline in
  `rules/prompting-quality.md:61-70` (mitigating: they read as topic menus,
  not hard prescriptive constraints).
Correct form: restructure with `##` headers, convert the vague checklist to
verifiable criteria (as code-reviewer.md does), keep ≤6 items per section.

**S4 — Unsourced "validated empirically" claim. Confidence: 50.**
`rules/prompting-quality.md:78` (Register shifting: "Match verb strength to
intent (validated empirically)") carries no citation — the weakest-sourced
claim in the file per Agent C, and arxiv:2604.07192 suggests wording effects
are smaller than constraint-design effects. Fix: cite or soften to "observed
in practice".

### Note

**N1 —** `skills/code-review/SKILL.md` at 534 lines is at the top of the
official-skill range (541). No action needed now; if it grows, split the 11
agent checklists (`:99-337`) into a reference file. Confidence: 50.

**N2 —** Sampled agent `description:` frontmatter is persona-marketing style
("Masters static analysis, design patterns..." — code-reviewer.md:3;
similar backend-developer.md:3, security-auditor.md:3) rather than
trigger/delegation style. Same undertrigger mechanism as W2 applies to
agent delegation; memory-curator.md:3 (behavior-first description) is the
in-sample model to copy. Confidence: 50.

---

## Aligned / Config-is-better confirmations (evidence from sample)

1. **Right-altitude instructions — Aligned. Confirmed.**
   `rules/prompting-quality.md:12-13` weak/strong prompt pair operationalizes
   scoped directives; `agents/09-meta-orchestration/memory-curator.md:13-17`
   four sponge-worthy criteria are decision heuristics, not brittle rules.
   (In-sample counter-instance: security-auditor.md — see S3.)

2. **Minimal high-signal token set — Aligned with tension. Confirmed.**
   `CLAUDE.md:59-83` references all 22 rule files by pointer with one-line
   glosses instead of @-importing (~70,865 bytes of rules kept out of resident
   context). Tension confirmed and sharpened: CLAUDE.md is over, not at, its
   4KB budget (see S2).

3. **Markdown-header structure — Aligned. Confirmed.**
   `rules/parallelism.md:32` numbered agent-prompt sections;
   `skills/plan-mission/SKILL.md` Phase 1-8 `##` headers with per-phase
   confirmation gates. One weak instance: security-auditor.md (S3).

4. **Sub-agent condensed-summary contracts ("P2 pattern") — Config is better.
   Confirmed.** `rules/parallelism.md:32` mandates a 9-section agent prompt
   contract (superset of the published 3-part pattern);
   `memory-curator.md:145-177` specifies the exact report table the agent must
   return ("in this exact structure", empty sections omitted);
   `skills/code-review/SKILL.md:390-412` hands scoring agents a verbatim
   0-100 rubric and verbatim numeric filtering rules.

5. **Constraint design over formatting — Aligned. Confirmed.**
   `rules/prompting-quality.md:61-70` caps hard constraints at ≤6 per section
   (constraint *count*, not format); `skills/code-review/SKILL.md:128-177`
   applies it — the security checklist is split into four named sub-sections
   (Auth coverage / Injection & input / Secrets & data exposure / Transport &
   headers) instead of one 20-item list.

6. **Explain the "why" — Aligned. Confirmed.**
   `rules/commits.md:18` "The body explains *why*, not *what*";
   `rules/parallelism.md:115` anti-pattern table has a dedicated "Why it
   hurts" column; `skills/code-review/SKILL.md:202-203` inline rationale
   ("a hung dependency hangs the caller indefinitely").

7. **Pushy skill descriptions — Partially Misaligned. Confirmed violated**
   in 3/3 sampled skills → W2.

8. **Progressive disclosure — Mostly Aligned, outlier confirmed** → S1/N1.
   Aligned side confirmed: `skills/plan-mission/SKILL.md` = 417 lines,
   single file, within official range.

9. **Scoping over intensity escalation — Aligned. Confirmed.**
   Grep of the full sample for `MUST|NEVER|ALWAYS|CRITICAL` found effectively
   zero intensity usage: only `rules/prompting-quality.md` (quoting "CRITICAL"
   inside the guidance that deprecates it, ~line 19) and one incidental "MUST
   read" in `skills/plan-mission/SKILL.md:246`. CLAUDE.md: zero. Prohibitions
   are expressed as scoped directives ("Do not use arxiv as a source for...",
   `rules/research-sources.md`).

10. **Long-horizon hygiene (compaction, disk as truth, note-taking) — Config
    is better. Confirmed.** `rules/autonomous-execution.md:45` "re-read every
    file from disk — do not trust the compacted summary";
    `skills/self-improve/SKILL.md:29-40` phase-marker resume protocol with
    per-phase `.agent-notes/` outputs; `skills/code-review/SKILL.md:22-33`
    Step-0 findings checkpoint at `/tmp/code-review-findings.md`.

---

## Summary counts

Critical 0 / Warning 2 (W1 systemic citation misattribution incl. the
self-perpetuating pre-seed block; W2 systemic missing trigger phrases) /
Suggestion 4 / Note 2. Standing brevity check: all in-sample Opus routes PASS.
All 10 Agent C principles evidenced or violation-confirmed from the sample;
no alignment claim left without a file:line example.

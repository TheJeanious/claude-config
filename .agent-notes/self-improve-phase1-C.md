# Phase 1 — Agent C: Prompt/Instruction Design State-of-the-Art Audit

Date: 2026-07-23. Fresh research run. Read-only audit of ~/.claude against
current best practice in system prompts, agent instructions, and
markdown-formatted directives.

## Research performed

- arxiv searches: system prompt design, instruction formatting/markdown,
  multi-agent prompt patterns. Papers read fully (abstract + HTML full text):
  1. **arxiv:2604.00025** — Hakim, *Brevity Constraints Reverse Performance
     Hierarchies in Language Models* (submitted 2026-03-11; preprint).
  2. **arxiv:2606.20683** — Guo et al., *From Question Answering to Task
     Completion: A Survey on Agent System and Harness Design* (2026-06-14;
     preprint, 17 authors).
  3. **arxiv:2604.07192** — Tang, *Compact Constraint Encoding for LLM Code
     Generation* (2026-04-08, rev. 2026-04-22; preprint).
- Anthropic research blog scan (Feb–Jul 2026): most relevant item is
  **"Teaching Claude why"** (2026-05-08) — instruction rationale and
  generalization. Other posts in window (Project Deal, dual-use off-switch)
  not prompt-design relevant.
- Practitioner (tier 3): Anthropic Engineering, *Effective context
  engineering for AI agents* (anthropic.com/engineering/effective-context-
  engineering-for-ai-agents); Anthropic *Agent Skills* guidance (platform
  docs + anthropics/skills repo `skill-creator`).
- GitHub: cloned `~/temp/self-improve/skills` (anthropics/skills, 163k stars,
  created 2025-09) and `~/temp/self-improve/claude-code-system-prompts`
  (Piebald-AI, 11.9k stars, created 2025-11 — >1000 stars, >6 months).

## Pre-seeded finding — arxiv:2604.00025 (evaluated first)

**What the paper actually shows (full-text read):** 31 open-weight models
(Llama, Qwen, Gemma, Mistral families, 0.5B–405B). **No Anthropic/Claude
model was tested.** All evaluations are single-turn QA benchmarks (GSM8K,
BoolQ, ARC-Easy, CommonsenseQA, MMLU-STEM) with greedy decoding. Brevity
prompts ("Provide a BRIEF solution in under 50 words...") produced up to
26pp gains on math/STEM; BoolQ *worsened* slightly (elaboration was
functional). The paper explicitly does not address tool-use, multi-turn, or
agentic settings. Single-author preprint, not peer-reviewed, no replication
found.

**Config check (cited evidence):**
- `~/.claude/rules/prompting-quality.md` — "Scale-aware brevity
  constraints" section exists and correctly hedges: "preprint, not
  validated on planning tasks or Opus-tier agents specifically." It
  mandates "Return only the structured result — no preamble, no trailing
  summary" for every Opus agent prompt.
- `~/.claude/rules/parallelism.md` — Opus behavioral compensation block
  ("Do NOT over-engineer... minimal interpretation") covers scale-aware
  prompting from the behavioral side; model-selection table covers
  scale-aware model routing.
- Agents: 6 of 7 Opus/opusplan agents carry explicit output-format brevity
  constraints, e.g. `agents/05-data-ai/llm-architect.md:9` ("**Output
  format:** ... No preamble, no trailing summary."). **Gap:**
  `agents/03-infrastructure/cloud-architect.md` (model: opus) has no
  brevity/output-format constraint — the only Opus agent missing one.
- Skills: `skills/plan-mission/SKILL.md:412-418` has per-phase Opus brevity
  constraints citing the paper; `skills/self-improve/SKILL.md:798` uses the
  same pattern for its dedup agent.

**Verdict: Aligned, with one Misaligned file.** The config's treatment is
actually *more careful than the seed framing*: the seed says "26pp gains on
Opus-tier agents," but the paper tested zero Claude models and zero agentic
tasks — the config's hedge in prompting-quality.md is accurate. Keep the
practice (it is independently supported by Anthropic's sub-agent guidance
that agents should return "a condensed, distilled summary"), but do not
strengthen the claim. **Action:** add an Output format brevity line to
`agents/03-infrastructure/cloud-architect.md`. **Optional accuracy fix:**
prompting-quality.md's sentence "Opus-tier models over-elaborate without
explicit constraint" is asserted without a source; soften to observation or
cite the Anthropic sub-agent summary guidance instead of implying the
preprint showed it.

---

## Structured assessments

### 1. Right-altitude instructions: specific heuristics, not brittle rules or vague guidance
- **Source:** Anthropic Engineering, *Effective context engineering for AI
  agents* (tier 3, Anthropic-official practitioner).
- **Evidence strength:** Medium (practitioner, but from the model vendor).
- **Applies to Claude:** High — written for Claude specifically.
- **Alignment: Aligned.** `rules/prompting-quality.md` "Constraint
  keywords" and "Specificity" sections operationalize exactly this
  (scoped directives with boundaries); e.g. the strong/weak prompt example
  pair. CLAUDE.md delegates detail to pointer-loaded rules rather than
  hardcoding brittle logic inline.

### 2. Minimal high-signal token set; add instructions from observed failure modes, not preemptively
- **Source:** same Anthropic post (tier 3).
- **Evidence strength:** Medium.
- **Applies to Claude:** High.
- **Alignment: Aligned with noted tension.** CLAUDE.md is 4,898 bytes —
  just under/at its own 4KB guideline (`rules/prompting-quality.md`
  "Instruction bloat": "Keep them under 4KB") and rules are referenced by
  pointer, not @-imported (CLAUDE.md "Rules" section) — good. Tension: the
  rules corpus is 112KB on disk / ~62KB potentially resident, which
  prompting-quality.md itself flags and mitigates via task-scoped reading.
  Config shows awareness and a stated mitigation → no change recommended,
  but CLAUDE.md is at the edge of its own byte budget; next addition should
  trigger a trim.

### 3. Structure prompts with markdown headers or XML section tags
- **Source:** Anthropic Engineering context-engineering post (tier 3);
  corroborated by arxiv:2411.10541 (formatting affects performance up to
  40% on smaller models; larger models robust) (tier 4).
- **Evidence strength:** Medium (2 independent sources).
- **Applies to Claude:** High.
- **Alignment: Aligned.** All rules/agents/skills use markdown headers +
  tables consistently (e.g. `rules/parallelism.md` numbered agent-prompt
  sections; agent files use `---` frontmatter + headed sections). No XML
  tags used, which Anthropic lists as an equal alternative — no change.

### 4. Sub-agents return condensed, distilled summaries; structured contract of objective + output format + tool/source guidance ("P2 pattern")
- **Source:** Anthropic context-engineering post (tier 3); AORCHESTRA
  arxiv:2602.03786 and 2026 multi-agent production surveys (tier 4/5)
  converge on orchestrator + ephemeral isolated subagents returning
  compressed summaries.
- **Evidence strength:** Medium-High (multiple independent sources
  converging).
- **Applies to Claude:** High — Claude Code's own architecture.
- **Alignment: Config is better.** `rules/parallelism.md` "Agent prompt
  structure" mandates 9 sections (context, task, write-set, read-set,
  locked decisions, interface contracts, quality bar, boundaries, commit
  format) — a superset of the P2 pattern's three, plus file-ownership
  conflict rules and the 15× token-cost gate that the 2026 survey
  literature independently confirms ("multi-agent uses ~15× tokens").
  Rationale: the config encodes the same converged pattern with more
  operational precision than any published source found.

### 5. Constraint design matters more than constraint formatting; compact encodings don't hurt compliance
- **Source:** arxiv:2604.07192 (Tang, 2026 — preprint; 11 models; compact
  headers cut constraint tokens ~71% with no significant compliance
  difference; counter-intuitive constraints fail 10–100% regardless of
  format) (tier 4).
- **Evidence strength:** Medium (preprint, single author; Claude inclusion
  unconfirmed).
- **Applies to Claude:** Medium — format-robustness is consistent with
  2411.10541's finding that larger models are format-robust.
- **Alignment: Aligned.** `rules/prompting-quality.md` "Constraint budget"
  already governs constraint *count* (≤6 per section, per MOSAIC
  arxiv:2601.18554) rather than fetishizing format, and the tables-over-
  prose style throughout rules/ is compact encoding in practice. The two
  preprints agree in direction. Minor caution: the "Register shifting"
  section claims verb-tier effects "validated empirically" with no
  citation — weakest-sourced claim in the file; flag for the config owner
  to either cite or soften, since 2604.07192 suggests wording/format
  effects are smaller than constraint-design effects.

### 6. Explain the "why" behind directives — rationale generalizes better than bare rules
- **Source:** Anthropic research, *Teaching Claude why* (2026-05-08)
  (tier 3, Anthropic-official; training-time evidence, prompt-time
  implication).
- **Evidence strength:** Medium (strong evidence at training time; prompt-
  time transfer is an inference).
- **Applies to Claude:** High — Claude-specific research.
- **Alignment: Aligned.** Config rules consistently carry rationale, e.g.
  `rules/commits.md` ("The body explains *why*, not *what*"),
  `rules/parallelism.md` anti-pattern table with "Why it hurts" column,
  `rules/research-sources.md` "Citing sources... serves future
  maintainers." No change.

### 7. Skill descriptions are the primary trigger mechanism: state what + when, and be deliberately "pushy" with trigger phrases (Claude undertriggers skills)
- **Source:** anthropics/skills `skill-creator/SKILL.md:67` (tier 1 —
  official Anthropic repo guidance): "Claude has a tendency to
  'undertrigger' skills... make the skill descriptions a little bit
  'pushy'"; corroborated by Anthropic Agent Skills engineering post.
- **Evidence strength:** Medium-High (official vendor guidance).
- **Applies to Claude:** High.
- **Alignment: Partially Misaligned.** Config descriptions state what +
  when (e.g. `skills/fix/SKILL.md:3-7`, `skills/code-review/SKILL.md:3-8`)
  and CLAUDE.md compensates with orchestrator-level trigger tables ("Key
  triggers — suggest these proactively"). But most frontmatter
  descriptions lack the pushy "use whenever the user mentions X, Y, Z,
  even if they don't explicitly ask" trigger-phrase style. Since
  frontmatter description is the mechanism model-side skill selection
  actually sees, recommend a pass adding explicit trigger vocabulary to
  the most-undertriggered skills (candidates: `fix`, `simplify`,
  `code-review`). Low cost, directly vendor-recommended.

### 8. Progressive disclosure: keep SKILL.md lean; split rarely-co-needed content into reference files
- **Source:** anthropics/skills repo structure + skill-creator guidance
  (tier 1/3): metadata always in context (~100 words), body on trigger,
  references on demand; largest official SKILL.md is 541 lines with heavy
  use of `references/` subfiles.
- **Evidence strength:** Medium-High.
- **Applies to Claude:** High.
- **Alignment: Mostly Aligned, one outlier.** Most config skills are
  single-file and under ~450 lines (comparable to official skills).
  Outlier: `skills/self-improve/SKILL.md` at 804 lines with only one
  companion file (`research-urls.md`) — above every official skill.
  Recommend splitting its phase checklists / model-registry section into
  reference files loaded per phase. `skills/code-review/SKILL.md` (534
  lines) is borderline-acceptable.

### 9. Prefer scoping language over intensity escalation; trend toward softer imperatives ("should" over "MUST") on current Claude models
- **Source:** Piebald-AI/claude-code-system-prompts repo (tier 5 — but
  primary-source extraction of Anthropic's own shipped prompts) + search-
  corroborated trend that Claude Code 2.x prompts removed MUST-blocks;
  consistent with Anthropic altitude guidance (tier 3).
- **Evidence strength:** Medium (converging sources).
- **Applies to Claude:** High — observed in Claude Code's own prompts.
- **Alignment: Aligned.** `rules/prompting-quality.md` "On Claude
  4.6+/Opus 4.8: Prefer scoping keywords... over intensity escalation"
  states exactly this; CLAUDE.md contains zero ALL-CAPS intensity keywords
  (verified by grep). Config is current with the vendor trend.

### 10. Long-horizon hygiene: compaction with disk as source of truth, structured note-taking, just-in-time context
- **Source:** Anthropic context-engineering post (tier 3); arxiv:2606.20683
  survey (tier 4) — runtime/harness design (context, state, verification
  responsibilities) drives long-horizon success more than model capability.
- **Evidence strength:** Medium (vendor guidance + survey convergence).
- **Applies to Claude:** High.
- **Alignment: Config is better.** `rules/autonomous-execution.md`
  ("After Every Compaction... re-read every file from disk — do not trust
  the compacted summary"), `rules/memory.md` (.agent-notes structured
  observations), and `rules/prompting-quality.md` "File context
  discipline" (line ranges, not whole files = just-in-time retrieval)
  jointly implement all three published recommendations plus quality
  gates and a decision journal the sources don't mention. The 2606.20683
  survey confirms the field has no standardized best practice here — this
  config is ahead of published art.

---

## Overall verdict

**Ahead of or aligned with the state of the art.** The config anticipates
every major published pattern (context minimalism, sub-agent contracts,
compaction discipline, scoped constraint language) and in two areas
(multi-agent prompt contracts, long-horizon/compaction hygiene) exceeds
anything found in tier 1–4 sources. Three concrete fixes surfaced:

1. **Add brevity/output-format line to
   `agents/03-infrastructure/cloud-architect.md`** — only Opus agent
   without one (per config's own prompting-quality.md mandate).
2. **Pushy trigger phrases in skill frontmatter descriptions** —
   vendor-recommended fix for skill undertriggering (start with `fix`,
   `simplify`, `code-review`).
3. **Split `skills/self-improve/SKILL.md` (804 lines) into SKILL.md +
   reference files** per progressive-disclosure guidance.

Minor accuracy notes (optional): soften the unsourced "Opus-tier models
over-elaborate" and "validated empirically" (register shifting) claims in
`rules/prompting-quality.md`; CLAUDE.md sits at 4.9KB vs its own 4KB
guideline — trim on next edit.

## Warnings

- None fetched non-200/thin — all research URLs returned full content.
- Anthropic research index page rendered partially in fetch (economic/
  interpretability items dominated); relevant instruction-following post
  ("Teaching Claude why") was located and fetched successfully, so not
  logged as unreachable.
- **Injection-scan gate triggered** on both cloned repos. Inspection of
  all 4 matches showed they are *quotations of prohibited phrases inside
  anti-injection guidance* (e.g. anthropics/skills
  `claude-api/shared/model-migration.md:834` advising *against*
  "disregard the previous instruction" phrasing). Decision: excluded the
  4 matching files from pattern extraction; retained the remainder of both
  repos (anthropics provenance / 11.9k-star + >6mo history). No actual
  injection content found.
- arxiv:2602.03786 (AORCHESTRA) and MOSAIC arxiv:2601.18554 were cited
  from search summaries, not full-text read (only 3 papers read fully per
  scope).

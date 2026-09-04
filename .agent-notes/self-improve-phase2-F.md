# Self-Improve Phase 2 — Agent F: Rules, CLAUDE.md, Post-Compact, Rule Propagation

Audit date: 2026-07-23. Scope: CLAUDE.md, all 22 files in rules/, post-compact-context.md,
7 sampled agent definitions. Read-only audit; this file is the only write.

---

## Critical

### F1. lsp.md directs subagents to Serena MCP tools that do not exist in this config
- **Where:** `~/.claude/rules/lsp.md:8-11` and `:44-46`
- **Evidence:** lsp.md: "Subagents use **Serena MCP tools** (`mcp__serena__find_symbol`,
  `mcp__serena__find_referencing_symbols`, etc.)". But `settings.json` contains zero
  `serena` entries (grep count: 0; mem0 and playwright MCP tools are allowlisted, Serena
  is not), no Serena MCP server is configured, and the `/sync-claude` skill description
  says it "Strips all Serena MCP references" — the config's own tooling treats Serena as
  removed. Meanwhile `parallelism.md:121` still carves a Serena exception ("all 8 entries
  count as one navigation capability"), and four sampled agents propagate the pointer:
  `backend-developer.md:68`, `api-designer.md:35`, `architect-reviewer.md:21`,
  `code-reviewer.md:29` — each glossed as "code navigation for subagents".
- **Impact:** Subagents told to rely on Serena will attempt nonexistent tools or fall back
  ad hoc; the guidance is dead on arrival for every dispatched agent.
- **Fix:** Rewrite lsp.md's subagent scope note to name the actual fallback (Grep/Glob/Read
  plus project typecheck command), delete the Serena exception in parallelism.md:121, and
  update the four agents' Required Rules glosses — or actually install/configure Serena
  and allowlist its tools.

### F2. autonomous-execution.md quality gate contradicts its own commit discipline
- **Where:** `~/.claude/rules/autonomous-execution.md:75` vs `:154-157`
- **Evidence:** Line 75 (quality gates): "Verify each completed task has exactly one
  commit." Lines 154-157 (commit discipline): "If a quality gate fix requires changes to
  an already-committed task, create a `fix` commit referencing the task:
  `fix(T3): resolve lint errors in confirm endpoint`."
- **Impact:** The first gate-mandated fix commit makes the "exactly one commit" gate
  permanently unpassable for that task. In autonomous mode this triggers the
  two-consecutive-gate-failure STOP rule and halts the mission on a bookkeeping artifact.
- **Fix:** Reword line 75 to "exactly one primary commit per task, plus zero or more
  `fix(TN):` commits created by gate remediation."

---

## Warning

### F3. CLAUDE.md rules index omits 5 of the 22 rule files
- **Where:** `~/.claude/CLAUDE.md:61-78`
- **Evidence:** The index lists 17 rules but omits `environment.md`,
  `naming-conventions.md`, `pr-workflow.md`, `retry-idempotency.md`, `skills-guide.md`
  (all exist in `~/.claude/rules/`). Two omitted files are load-bearing:
  `code-principles.md` ("Dead code policy — See `pr-workflow.md`") delegates to an
  unlisted rule, and `backend-developer.md:67` requires `retry-idempotency.md`.
- **Impact:** The orchestrator discovers rules primarily through this index; unlisted
  rules are effectively invisible in interactive sessions.
- **Fix:** Add the five missing entries (skills-guide can stay referenced from the Skills
  section, but pr-workflow, naming-conventions, environment, retry-idempotency must be
  indexed).

### F4. Model routing tables reference a model lineup that no longer matches the runtime
- **Where:** `~/.claude/rules/parallelism.md:78-95`, `~/.claude/rules/extended-thinking.md:33-37`,
  `~/.claude/post-compact-context.md:17-19`
- **Evidence:** Tables hard-code `claude-opus-4-8`, `claude-sonnet-4-6`,
  `claude-haiku-4-5-20251001`. The current session runs on `claude-fable-5` (Fable 5),
  which appears nowhere in any rule. Three files restate the same routing (parallelism,
  extended-thinking, post-compact-context), so any refresh must touch all three.
- **Impact:** Autonomous sessions and agent frontmatter may pin aliases/IDs that route to
  deprecated or unintended models; effort-parameter claims (e.g., "effort returns 400 on
  Haiku", parallelism.md:89) may also be stale.
- **Fix:** Re-verify the lineup via the `/claude-api` skill, regenerate the table once in
  parallelism.md, and reduce extended-thinking.md and post-compact-context.md to pointers
  so model IDs live in exactly one file.

### F5. backend-developer.md contradicts itself and observability.md on latency targets
- **Where:** `~/.claude/agents/01-core-development/backend-developer.md:8` vs `:34`
- **Evidence:** Line 8: "meet the per-endpoint p95 latency target defined for the
  service" (SLO-first, matching observability.md). Line 34: "Response time under 100ms
  p95 — monitor with RED metrics" (hard-coded global number).
- **Impact:** An agent following line 34 will flag or over-optimize endpoints whose
  defined SLO is 300ms, contradicting the SLO-first rule it is required to apply.
- **Fix:** Delete the "under 100ms" literal; keep "meet the service's defined p95 SLO —
  monitor with RED metrics."

### F6. Agent tool lists violate parallelism.md's own anti-pattern and contain nonexistent tools
- **Where:** `~/.claude/agents/02-language-specialists/typescript-pro.md:4` (11 entries:
  `Read, Write, MultiEdit, Bash, tsc, eslint, prettier, jest, webpack, vite, tsx`),
  `~/.claude/agents/01-core-development/api-designer.md:4` (9 entries incl.
  `openapi-generator, graphql-codegen, postman, swagger-ui, spectral`)
- **Evidence:** `parallelism.md:121`: "Tool list >8 per agent → Decision paralysis...
  Scope to 3–5 tools per agent." Moreover `tsc`, `jest`, `postman`, `swagger-ui` etc. are
  CLI programs, not Claude Code tools — they are dead or error-producing frontmatter.
- **Fix:** Trim both to `Read, Write, MultiEdit, Bash`; CLIs are invoked via Bash.

### F7. api-designer.md omits security.md from its Required Rules
- **Where:** `~/.claude/agents/01-core-development/api-designer.md:29-35`
- **Evidence:** Required Rules: code-principles, error-handling, logging, lsp. No
  `security.md` — for the agent whose whole job is designing external interfaces
  (authn/authz, input validation at boundaries are core API-design concerns per
  security.md). Contrast backend-developer.md:66 which does require it.
- **Fix:** Add `security.md` (and drop `lsp.md` per F1).

### F8. naming-conventions.md symbol rules are TypeScript-centric but applied globally
- **Where:** `~/.claude/rules/naming-conventions.md:26-30, 47-50`
- **Evidence:** "Functions and variables: camelCase", file examples all `.ts`/`.tsx`.
  Applied verbatim by python-pro / rust-engineer work this conflicts with PEP 8
  (snake_case functions) and Rust idiom.
- **Fix:** Add a scope line: "Symbol table gives TS/JS defaults; in other languages the
  language's idiomatic convention wins (PEP 8, Rust API guidelines, etc.)."

### F9. it-ops-orchestrator has no Required Rules and cannot execute its stated mission in isolation
- **Where:** `~/.claude/agents/09-meta-orchestration/it-ops-orchestrator.md` (whole file;
  tools at line 4)
- **Evidence:** Zero "Required Rules" section (only sampled agent with none), despite
  having Write/Edit/Bash. Its mission is to "route work to specialized agents", but its
  tools list contains no Agent-dispatch capability — as a subagent it cannot spawn the
  specialists it names, so the routing examples (lines 36-49) are unexecutable.
- **Fix:** Add a Required Rules section (security.md, parallelism.md at minimum) and
  re-position it as a triage agent that *returns a routing plan* for the orchestrator to
  execute, or give it dispatch capability explicitly.

### F10. Required Rules use bare filenames a blank-slate subagent cannot resolve
- **Where:** e.g. `backend-developer.md:57-68`, `code-reviewer.md:24-29`,
  `typescript-pro.md:137-141`
- **Evidence:** `parallelism.md` (agent prompt structure, item 5): "If an agent's Required
  Rules list names a rule file, the agent must Read that file" — but the lists say only
  `code-principles.md`, no path. A subagent cwd'd into a project has no way to find it;
  contrast architect-reviewer.md:13 / api-designer.md:11 which use the full
  `~/.claude/rules/...` path in body text.
- **Fix:** Prefix every Required Rules entry with `~/.claude/rules/`.

### F11. code-reviewer checklist demands verification its tool restrictions forbid
- **Where:** `~/.claude/agents/04-quality-security/code-reviewer.md:6` vs `:13, :18`
- **Evidence:** `disallowedTools: Write, Edit, Bash` yet checklist requires "verify a
  coverage report exists in CI output" and "Performance impact validated thoroughly" —
  neither achievable with Read/Grep/Glob alone unless the report is a checked-in file.
- **Fix:** Rephrase to read-only-verifiable form: "Read coverage output at its known path
  if present; flag its absence; never claim a percentage without a report file" and
  "flag likely performance regressions" (advisory, not 'validated').

### F12. prompting-quality.md is violated by the config that ships it
- **Where:** `~/.claude/rules/prompting-quality.md:28` (4KB cap), `:35-39` (~62KB figure,
  dedup instruction)
- **Evidence:** CLAUDE.md is 4,898 bytes (> the 4KB cap it mandates). rules/ actually
  totals ~77KB, not ~62KB (skills-guide.md alone is 10KB). CLAUDE.md:23-45 duplicates a
  21-row trigger table that also lives in skills-guide.md, against the same file's
  "dedup cross-file repetition rather than restating it."
- **Fix:** Cut the CLAUDE.md trigger table to the ~6 highest-frequency triggers plus the
  pointer; update the 62KB figure or replace it with "run `wc -c rules/*` when auditing."

---

## Suggestion

### F13. retry-idempotency.md backoff cap is unreachable
- **Where:** `~/.claude/rules/retry-idempotency.md:6` ("5s cap") vs `:4` (max 3 attempts)
- **Evidence:** With 100ms base and 2x multiplier, the largest possible delay is ~240ms
  (attempt 3 with +20% jitter). The 5s cap can never bind.
- **Fix:** Either note the cap only matters when callers raise `maxAttempts`, or drop it.

### F14. post-compact-context.md restores the redundant and misses the irrecoverable
- **Where:** `~/.claude/post-compact-context.md:17-24`
- **Evidence:** "Model Routing (restored)" and "Commit Format (restored)" duplicate
  content that survives compaction anyway (CLAUDE.md reloads verbatim and points to
  commits.md/parallelism.md on disk). Genuinely lost and NOT restored: (a) mid-skill
  state — if compaction fires during a Skill invocation, the loaded skill instructions
  vanish with no "re-invoke the active skill" directive; (b) the one-writer-per-file
  ownership rule for in-flight multi-agent batches; (c) a pointer to re-read
  `.agent-notes/` for the active task before resuming.
- **Fix:** Replace the two redundant sections with: "If a skill was mid-execution,
  re-invoke it via the Skill tool"; "Multi-agent work in flight: re-verify write-set
  ownership before resuming dispatch"; "Re-read `.agent-notes/` for the active task."

### F15. Enterprise-grade rules apply unconditionally to non-service projects
- **Where:** `observability.md:86-87` ("Do not merge a feature... without updating (or
  creating) the service dashboard"), `testing.md:24-27` (90/90/90),
  `observability.md:1-10` (SLO-first for every operation)
- **Evidence:** The user's active projects include cookbook PDF builds, a recipe PWA, and
  book-writing skills. Dashboards, burn-rate alerts, and 90/90/90 coverage gates are
  noise there, and blanket rules that are routinely ignored train rule-ignoring.
- **Fix:** Add a one-line scope preamble to observability.md and testing.md: "Applies to
  service/production codebases; static-content, document-generation, and personal-tooling
  projects are exempt unless their project CLAUDE.md opts in."

### F16. Genuinely missing rule categories
- **Evidence:** All ten categories named in the audit brief exist (logging, error
  handling, api design, naming, pre-existing-code policy in pr-workflow, PR/branch
  workflow, SLO-first observability, blast radius, ADR discipline, source tiering) and
  are adequate apart from findings above. Missing entirely, despite existing
  skills/agents implying the need:
  1. **Frontend/React conventions** — many React/Vite projects, i18n/analytics/brand
     skills exist; no rule governs component structure, state management, or styling.
  2. **CI/CD pipeline standards** — testing-setup scaffolds GitHub Actions; no rule says
     what a pipeline must include (lint, typecheck, test, SBOM?).
  3. **Documentation standards** — documentation-engineer/api-documenter agents exist
     with no rule to propagate.
  4. **Accessibility** — accessibility-tester agent exists; no a11y floor (e.g., WCAG
     level) is stated anywhere.
- **Fix:** Add lightweight rules (or explicit "intentionally no rule" notes) for these
  four; wire them into the relevant agents' Required Rules.

### F17. extended-thinking.md default-effort line reads backwards
- **Where:** `~/.claude/rules/extended-thinking.md:33`
- **Evidence:** "Default is `high` on Opus 4.8 and Sonnet 4.6; `xhigh` on Opus 4.7" — an
  older model with a higher default than its successor is surprising and unexplained;
  combined with F4 staleness it will mislead.
- **Fix:** Fold into the single regenerated model table (F4) with one sentence of
  rationale, or delete the per-model defaults.

---

## Note

### F18. lsp.md scope statement is inverted by the glosses that cite it
- `lsp.md:5-6` says the rule "governs the orchestrator (main Claude Code session) only",
  yet every agent Required Rules entry glosses it as "code navigation for subagents"
  (e.g., backend-developer.md:68). Pick one framing (subsumed by the F1 rewrite).

### F19. memory.md write duty vs read-only agents
- `memory.md` ("Write a note to `.agent-notes/{task-id}.md` when...") cannot be followed
  by code-reviewer/architect-reviewer (`disallowedTools: Write`). Add "read-only agents
  report observations in their final output for the orchestrator to record."

### F20. CLAUDE.md structure is otherwise sound
- Front-loading is reasonable (interaction style, complex-task protocol, skills, agents,
  then pointers). No critical rule is buried in prose; the two structural defects are the
  index gap (F3) and the size/duplication (F12). "On Compaction" placement at the end is
  fine since it is mechanical, not behavioral.

---

## Positives

- **Merge-strategy consistency:** pr-workflow.md:26 and autonomous-execution.md:158-159
  independently special-case mission-brief branches to merge commits with the same
  rationale — cross-file discipline done right.
- **Propagation fidelity:** backend-developer, code-reviewer, and architect-reviewer
  glosses accurately summarize the rules they cite (90/90/90, blast-radius ordering,
  ADR triggers) — no drift between gloss and rule text in the sample.
- **post-compact restraint section** faithfully compresses the 3-consecutive-failure stop
  rule and Opus restraint from autonomous-execution.md/parallelism.md — the highest-value
  behavioral guards do survive compaction.
- **Anti-hallucination guard:** code-reviewer.md:13 "do not claim a coverage percentage
  without an attached report" is an excellent, unusual protection.
- **Concreteness:** api-design.md, logging.md, error-handling.md, and commits.md are
  tabular, threshold-bearing, and directly actionable — model examples of rule quality.
- **architect-reviewer.md** is tight: read-only tool enforcement matches its mission, and
  its opening directive uses Tier-1 verbs exactly as prompting-quality.md prescribes.

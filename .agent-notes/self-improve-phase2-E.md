# Self-Improve Phase 2 — Agent E: Skills Quality Audit

Date: 2026-07-23. Scope: all 41 `~/.claude/skills/*/SKILL.md` files.
Dimensions: completeness, model routing, research integration, verification,
agent prompt quality, parallelism, resumability, operational readiness.

---

## Per-skill findings

### code-review (skills/code-review/SKILL.md — 534 lines)
**Strengths:** Best-in-class parallelism (11 simultaneous agents, Step 2); explicit
model routing table (lines 14-20: Sonnet reviewers, Haiku dedup/scoring); research
integration (Agents 2 & 5 use WebSearch/NVD/OSV, lines 125, 213); checkpoint
resumability (Step 0, lines 22-32); operational readiness is a first-class reviewer
(Agent 11, lines 307-337); numeric confidence rubric with filtering (lines 388-412).
**Gaps:**
1. *Stale-checkpoint hazard* (lines 24-32): Step 0 resumes from
   `/tmp/code-review-findings.md` with no fingerprint of scope/commit. A leftover
   checkpoint from a different repo, branch, or earlier diff is silently loaded and
   Steps 1-2 skipped — findings would describe the wrong code. Checkpoint should
   record `git rev-parse HEAD` + scope string and Step 0 must verify both match
   before resuming.
2. *Inventory ignores scope* (lines 46-71): "Determine scope" says staged-changes
   default, but the Step 1 `find` command always enumerates the entire repo and
   "Each agent receives the full file inventory" (line 88). For staged-scope runs
   this floods 11 agents with the whole tree — also conflicts with
   `prompting-quality.md`'s 20-30 file/agent cap. No instruction to split inventory
   across agents when it exceeds the cap.
3. *Agent-to-checklist mapping is vague* (line 94-95): "Agents are: general-purpose,
   code-reviewer, security-auditor... as appropriate" — no explicit mapping of the
   11 checklists to subagent_types, and the agent prompts lack the parallelism.md
   structure (context/read-set/quality bar) beyond the checklist itself.
**Priority:** High.
**Recommendation:** Add scope+HEAD fingerprint to the checkpoint header and a
verification clause in Step 0; make Step 1 filter the inventory to the determined
scope (staged files + their imports) with a split rule at >30 files/agent; add a
one-line `checklist → subagent_type` table.

### review-pr (skills/review-pr/SKILL.md — 239 lines)
**Strengths:** Delegates to /code-review rather than duplicating (Phase 3, line 86);
retry policy wired to `retry-idempotency.md` (lines 234-237); single-API-call comment
posting (line 238); resumable via findings checkpoint (Phase 0); never-submit rule.
**Gaps:**
1. *Local checkout vs. PR head mismatch* (Phase 2, lines 78-81): reads "the full
   current file content from disk" without verifying the local checkout is at
   `head_sha`. If the local branch is stale or different, review findings and Phase 4
   line numbers are computed against the wrong code. Add: `git fetch` + verify
   `git rev-parse HEAD == head_sha`, or check out the PR (`gh pr checkout`) first.
2. *Checkpoint staleness* (Phase 0, lines 37-48): resumes from
   `/tmp/review-pr-findings.md` without comparing the stored `number`/`head_sha` to
   the PR in `$ARGUMENTS` — resuming while reviewing a different PR silently posts
   the old PR's findings. Verify identifiers match before skipping Phases 1-3.
**Priority:** High.
**Recommendation:** Both fixes are 3-4 lines each; the second is a one-clause guard.

### plan-mission (skills/plan-mission/SKILL.md — 417 lines)
**Strengths:** Exemplary on nearly every dimension: system-first blast radius
(Phase 2), full operational-readiness phase (Phase 4: SLIs, rollback classification,
on-call story, backwards compat), per-task observability + rollback in task specs
(Phase 7 step 5), pre-flight baseline checks (Phase 8), detailed model routing table
with Opus brevity constraints (lines 396-417), document hygiene rules.
**Gaps:**
1. *No interruption checkpoint*: Phases 1-6 accumulate confirmed user decisions
   (blast radius, architecture decisions, operational readiness, task decomposition,
   stop conditions) entirely in conversation. An interruption or compaction before
   Phase 7 writes the brief loses all confirmations. The setup skills' progress-file
   pattern (write confirmed state after each phase) would fix this.
2. *Branch name never established*: Phase 7 README includes "Branch info" and Phase 8
   checks "feature branch doesn't already exist," but no phase defines the branch
   name or asks the user.
**Priority:** Medium.
**Recommendation:** Write `plans/[feature]/.planning-progress.md` after each
confirmed phase; add branch naming (per `pr-workflow.md` conventions) to Phase 7.

### upgrade-deps (skills/upgrade-deps/SKILL.md — 386 lines)
**Strengths:** Excellent agent prompts (Phase 4, lines 278-311: context, filtered
findings, write-set, read-set, quality bar, file-ownership rule); parallel research
(Phase 2) and parallel language agents (Phase 5); resume file with saved state
(Phase 0); bounded review loop with RECURRING-finding stop rule (Phase 6);
escalation to /plan-mission for complex scope (Phase 3).
**Gaps:**
1. *No clean-tree preflight*: unlike plan-mission Phase 8, nothing verifies the
   working tree is clean and the baseline builds/tests green before agents start
   editing manifests. Upgrades on a dirty tree mix unrelated changes and make the
   Phase 6 review scope wrong.
2. *No per-phase model routing*: only the generic boilerplate line (line 14).
   Phase 2 research agents and Phase 6 scoring could be routed explicitly (research
   → Sonnet; APPROVE/finding-classification → Haiku), per parallelism.md.
3. *No rollback note*: dependency upgrades are trivially reversible (revert
   lockfile), but the skill never says so — a one-line rollback classification would
   satisfy the operational-readiness bar.
**Priority:** Medium.
**Recommendation:** Add a Phase 0.5 preflight (clean tree + baseline test run);
replace the boilerplate routing line with a 3-row table.

### fix (skills/fix/SKILL.md — 118 lines)
**Strengths:** Model routing table (lines 15-21); disciplined loop with
same-vs-different error branching (Phase 3 Step C); regression re-check with global
iteration budget (Phase 4); strong rules (no skip/xfail, minimum change, confirm
before editing tests); agent prompts reference parallelism.md structure with
read/write-sets.
**Gaps:** No resumability — an interrupted 5-iteration loop loses diagnosis and
change history (which the escalation message at lines 82-89 needs). Routing is
all-Sonnet; hard multi-cause bugs arguably warrant Opus for the debugger per
`extended-thinking.md`, at least as an escalation after iteration 2.
**Priority:** Medium.
**Recommendation:** Append per-iteration state (error, files changed, diagnosis
summary) to a `.fix-progress.md`; note an Opus escalation path for the debugger
after 2 failed same-error iterations.

### explore (skills/explore/SKILL.md — 125 lines)
**Strengths:** Resume check with supplement/regenerate choice (Step 0); research
integration for EOL/CVE tech-health via WebSearch/NVD/OSV (lines 84-99); retry
policy referenced for clones (line 51); model routing table (lines 12-17).
**Gaps:**
1. *Parallelism declared but never invoked*: routing table names "Per-repo analysis
   agents" but the body ("Analyze each repository", line 53) is written as a
   sequential loop — no instruction to batch independent per-repo analyses as
   parallel agents, and no prompt structure (context/task/read-set/output contract)
   for the specialist agents invoked at line 73.
2. *No preflight for `gh`*: Setup assumes `gh` is installed and authenticated;
   failure surfaces as an opaque error. Also clones potentially many org repos
   without asking the user or bounding count/disk.
3. Duplicated routing: boilerplate line 8 AND table lines 12-17.
**Priority:** Medium.
**Recommendation:** Add "launch one Sonnet agent per repo in parallel; each writes
only its own section, output = one inventory row + component doc" with the
parallelism.md prompt fields; add `gh auth status` preflight and a confirm step
before cloning >3 repos.

### sync-claude (skills/sync-claude/SKILL.md — 265 lines)
**Strengths:** Clear protection invariants (never touch settings.json, never remove
local-unique); explicit Judgment Rules with a safe default (lines 241-265); ignore
list with reasons; scoped `git add`.
**Gaps:**
1. *No resumability*: 9 phases mutating many files with no checkpoint — an
   interruption mid-Phase-4 leaves ~/.claude half-synced with no record of what was
   already processed, and a re-run re-applies judgment from scratch.
2. *Commits without review* (Phase 8): merged CLAUDE.md content and judgment-based
   updates are committed with no dry-run/diff-summary confirmation step. Given
   CLAUDE.md governs all future sessions, a "present diff summary, confirm, then
   commit" gate is warranted.
3. No verification phase: nothing validates the result (e.g., frontmatter of synced
   agents still parses, `tools:` lines are well-formed after Serena stripping —
   regex surgery on frontmatter can corrupt files silently).
**Priority:** High (it rewrites the config that governs everything else).
**Recommendation:** Add a `.sync-progress.md` per-phase checkpoint, a post-strip
frontmatter sanity check, and a user confirmation before Phase 8 commit.

### sandbox (skills/sandbox/SKILL.md — 198 lines)
**Strengths:** Excellent completeness — every phase has an explicit stop condition
with fix commands (Keychain secrets, missing template, build failure); secrets
redacted in printed commands and never written to disk; volume-based resumability
by design (Phase 6, Notes).
**Gaps:** No `docker info` preflight (daemon down surfaces at Phase 5 as a build
error); the Phase 3 detect clone `/tmp/claude-sandbox-detect-$$` is never cleaned
up. Both minor.
**Priority:** Low. Add a preflight `docker info >/dev/null || stop` and an
`rm -rf "$DETECT_DIR"` after Phase 3.

### recount (skills/recount/SKILL.md — 382 lines)
**Strengths:** Fully deterministic (pure script); reports unmatched entries for
human decision (step 4); documents its own semantics (Notes).
**Gaps:**
1. *Script embedded in SKILL.md and staged via /tmp*: the 340-line script is pasted
   into the skill (loaded into context every invocation) and written to
   `/tmp/recount_recipes.py`, which `build-cookbook` (line 21-24) and
   `update-cookbook` (line 20-25) then execute *if it exists* — a stale copy from an
   older skill version runs silently, and /tmp is periodically purged and
   world-writable.
2. *Silent regex failure*: the table-rewrite regexes fall through unchanged on
   no-match; nothing asserts the summary/GF/Total substitutions actually occurred,
   so a format drift in RECIPE-STATUS.md yields "recount complete" with stale
   numbers.
**Priority:** High (correctness of three downstream skills depends on it).
**Recommendation:** Move the script to `skills/recount/scripts/recount_recipes.py`;
have all three skills run it from that path (kills both staleness and the /tmp
concern, and drops ~330 lines from context). Add post-substitution assertions
(e.g., re-read file, verify the Total row equals the computed total).

### build-cookbook / update-cookbook (skills/build-cookbook/SKILL.md,
### skills/update-cookbook/SKILL.md)
**Strengths:** Clear arg tables, only-commit-if-changed discipline, dependency-error
remediation (`pip3 install ...`), stop-on-nonzero (update-cookbook step 3).
**Gaps:**
1. *Near-duplicate skills*: identical commands and commit flow; they differ only in
   default arg (all vs. small-batch) and minor notes. Two skills + two CLAUDE.md
   trigger rows + two skills-guide rows for one behavior — maintenance drift risk
   (build-cookbook step 3 lacks the "stop on non-zero, do not commit" clause
   update-cookbook has, an already-visible divergence).
2. *No PDF verification*: success = exit 0; nothing checks the output PDF exists,
   is newer than before, and is non-empty (contrast doc-pdf's mandatory
   post-operation verification, doc-pdf lines 53-64).
3. Both inherit the stale-/tmp-script issue (see recount).
**Priority:** Medium.
**Recommendation:** Merge into one skill (keep `update-cookbook`, alias or delete
`build-cookbook`); add a verify step (`test -s <pdf> && stat mtime newer`).

### update-recipe-app (skills/update-recipe-app/SKILL.md — 60 lines)
**Strengths:** Tight pipeline with stop-on-failure at each step; tests gate the
commit; only-commit-if-changed; valuable operational notes (dist/ gitignored, image
handling, CI behavior).
**Gaps:** None significant for its size. **Priority:** Low.

### auth-setup (skills/auth-setup/SKILL.md — 447 lines)
**Strengths:** Model for the setup family: resume file with inputs + step
checkboxes (Step 0); stop-on-verify-failure policy (lines 33-37); research
integration verifying live OAuth endpoints/scopes before templating (Step 1b —
excellent); mandatory tests (14b); tsc + full manual verify (Step 15); complete
Operational Readiness section with SLIs, failure modes, rollback classification
(lines 413-426).
**Gaps:** Verify Steps 2-7 require a live OAuth app + browser flow — no note on
what to do when providers aren't configured yet (partial verify vs. leave step
unchecked). Minor. **Priority:** Low.

### payments-setup (skills/payments-setup/SKILL.md — 500 lines)
**Strengths:** Same strong pattern as auth-setup; Stripe docs drift check
(Step 2b); idempotency treated as first-class (unique constraint called out as the
idempotency key, Step 4; idempotency test mandated, 15b); operational readiness
with the charged-but-no-pack failure mode and replay mitigation (lines 461-473).
**Gaps:** None significant. **Priority:** Low.

### compliance-setup (skills/compliance-setup/SKILL.md — 361 lines)
**Strengths:** Resume + progress file; IRREVERSIBLE marker on account deletion with
audit-log requirement (Step 3e, lines 140-143); tests step; operational readiness
with mixed rollback classification (lines 349-361).
**Gaps:** Unlike auth/payments/analytics, no docs-drift check for its external
surfaces (Termly embed API, Canny SDK, SendGrid send API, R2 presigning) — these
drift just as much as OAuth endpoints. Step 5 has Claude translate legal-adjacent
consent strings into 17 locales with no review flag (higher-stakes than UI chrome).
**Priority:** Medium.
**Recommendation:** Add a Step 2b-style WebFetch check for Termly/Canny/SendGrid;
add a note that legal-consent translations need human/legal review before ship.

### analytics-setup (skills/analytics-setup/SKILL.md — 435 lines)
**Strengths:** Plan-before-code with explicit user approval gate (Step 3); "Events
NOT recommended" anti-noise section; PostHog docs drift check (Step 4b); tests incl.
no-consent assertion (13b); operational readiness with ad-blocker failure mode.
**Gaps:** None significant. **Priority:** Low.

### i18n-setup (skills/i18n-setup/SKILL.md — 307 lines)
**Strengths:** Resume file; three-file NAMESPACES sync called out repeatedly;
route test with persisted-value assertion (Step 8b); operational readiness for the
language endpoint (lines 277-295); graceful handling of missing API key (Step 10
leaves checkbox unchecked for later resume — nice touch).
**Gaps:** No cost/scale warning before running the Claude-powered translate script
across 17 locales × N namespaces; no i18next docs drift check. **Priority:** Low.

### testing-setup (skills/testing-setup/SKILL.md — 372 lines)
**Strengths:** Thorough input gathering (9 questions driving every adaptation);
resume file; merge-don't-replace discipline for existing configs; bootstrap test so
CI is green immediately (Step 12); full verify chain (Step 13).
**Gaps:** No docs-drift check for `@cloudflare/vitest-pool-workers` (a fast-moving
package whose config shape has broken repeatedly); coverage threshold is 80/80/80
while `rules/testing.md` mandates 90/90/90 — undocumented divergence between skill
and rule (one of them should state why).
**Priority:** Medium (the 80 vs 90 contradiction will surface in audits repeatedly).
**Recommendation:** Either align to 90/90/90 or add one line: "80 as scaffold
floor; raise to 90 per testing.md once real tests exist."

### project-bootstrap (skills/project-bootstrap/SKILL.md — 186 lines)
**Strengths:** Correct dependency ordering with user-confirmed auto-adds (Step 3);
inputs collected once upfront with dedup across sub-skills (Step 4); resume file;
stop-on-sub-skill-verify-failure with resume pointer (Step 5.3).
**Gaps:** Sequential-only execution is justified (shared files: package.json,
index.ts, App.tsx) but never stated — one line would prevent a future "why not
parallel" edit. Progress file duplicates sub-skill progress files (each sub-skill
also writes its own) without saying which wins on resume. **Priority:** Low.

### powerpoint-addin-setup (skills/powerpoint-addin-setup/SKILL.md — 380 lines)
**Strengths:** Resume file; documents the failure modes that actually bite (cert
trust, Cmd+Q quirk, office.js-from-CDN rule) with troubleshooting sections; verify
step with failure policy.
**Gaps:** No docs-drift check for the Office manifest schema. Verify steps 2-4
require a human in PowerPoint — not automatable, fine, but the skill could say
"report these as manual checks." **Priority:** Low.

### brand-knowvah (skills/brand-knowvah/SKILL.md — 387 lines)
**Strengths:** Resume file; every step conditioned on which sibling skills ran;
verify includes behavioral checks (theme toggle, sidebar persistence, mobile).
**Gaps:** None significant; frontend-only so no operational-readiness need.
**Priority:** Low.

### self-improve (skills/self-improve/SKILL.md — 804 lines)
**Strengths:** The most complete skill in the repo: phase-level resumability with
agent-note outputs; fetch guards; provenance + injection gates on cloned repos;
pre-seeded knowledge to prevent false positives; convergence alarm against silent
"you're fine" drift; explicit Opus routing with brevity constraints (Rules).
**Gaps:** At 804 lines it exceeds every size guidance in `prompting-quality.md`;
agent specs (D-H) could live in per-agent files (like plan-mission's task files)
loaded on demand, keeping the orchestrator body ~250 lines. Phase 2 launches five
agents but the orchestrator prompt for each is the SKILL.md section — sections D-H
mostly follow context/task/output structure but omit explicit write-set (each
writes one `.agent-notes/` file — stated only in the completion note at line 614,
easy for a spawned agent to miss since it gets only its own section).
**Priority:** Medium.
**Recommendation:** Move each Phase 1/2 agent spec to
`skills/self-improve/agents/<X>.md` with an explicit output-file line at the top.

### doc-pdf (skills/doc-pdf/SKILL.md — 332 lines)
**Strengths:** The reference implementation for completeness: preflight for system
binaries, timeouts on external conversions, mandatory post-operation verification
(lines 30-64); progressive-disclosure references (reference.md, forms.md).
**Gaps:** None significant. **Priority:** Low.

### doc-xlsx (skills/doc-xlsx/SKILL.md — 290 lines)
**Strengths:** Mandatory recalc + error-fix loop (lines 136-148); formulas-not-
hardcodes rule with examples; verification checklist; data_only footgun warned.
**Gaps:** "You can assume LibreOffice is installed" (line 73) — no preflight,
inconsistent with sibling doc-pdf's `command -v` pattern; a missing LibreOffice
surfaces as an opaque recalc.py failure. **Priority:** Medium (one-line fix:
`command -v soffice || clear error`).

### webapp-testing (skills/webapp-testing/SKILL.md — 103 lines)
**Strengths:** Prerequisites install command; decision tree; black-box script
discipline protecting context; networkidle pitfall documented.
**Gaps:** None significant for scope. **Priority:** Low.

### file-organizer (skills/file-organizer/SKILL.md — 226 lines)
**Strengths:** Plan-approve-execute flow; confirm-before-delete; archive-over-
delete philosophy.
**Gaps:** "Log all moves for potential undo" (line 136) specifies no mechanism —
no manifest file format or undo procedure, so the promise is empty; no post-move
verification (file count before/after). The md5 duplicate pipeline (line 63) sorts
hash+path lines, so `uniq -d` never matches (paths differ) — the duplicate
detection command as written finds nothing. **Priority:** Medium (broken command).
**Recommendation:** Hash-only sort (`awk '{print $NF, $0}'`-style or
`md5 -q`/`md5sum | awk '{print $1}' | sort | uniq -d` then re-grep); write moves to
a timestamped manifest (`~/.file-organizer-log/<date>.tsv`) and verify counts.

### video-downloader (skills/video-downloader/SKILL.md — 92 lines)
**Strengths:** Clear CLI reference; auto-install; playlist guard.
**Gaps:** No failure guidance (age-restricted/private/geo-blocked, disk space).
Boilerplate routing line meaningless here (no agents). **Priority:** Low.

### changelog-generator (skills/changelog-generator/SKILL.md — 98 lines)
**Strengths:** Sensible filtering; developer→customer translation examples;
ask-before-overwrite.
**Gaps:** Default scope path fails when the repo has no tags (`git describe` errors,
line 30) — needs a fallback (e.g., last 30 days or full history with confirmation).
**Priority:** Low. One-line fix.

### generate-question-bank (skills/generate-question-bank/SKILL.md — 122 lines)
**Strengths:** Excellent batch-job lifecycle: dry-run first, resume after
interruption, stale-state recovery, single-chapter testing, per-chapter re-run for
failed batches, verification of output counts, gitignore discipline.
**Gaps:** Verification counts questions but never validates schema (a malformed
question JSON passes); content ships `reviewed: false` and is committed without a
sampling step. **Priority:** Low.

### health-journal-entry (skills/health-journal-entry/SKILL.md — 108 lines)
**Strengths:** Duplicate-date check; matches voice from recent entries; no-invented-
details rule; AskUserQuestion "Other" duplication quirk documented.
**Gaps:** No existence check for the journal file/repo before editing.
**Priority:** Low.

### commit (skills/commit/SKILL.md — 43 lines)
**Strengths:** Tight rules (no --no-verify, no amend, no secrets, heredoc format);
branch-name ticket extraction with fallback question.
**Gaps:** Mandatory `Jira:` footer diverges from `rules/commits.md` (which defines
`Refs:`/`Closes:` and no Jira requirement) and omits the harness's Co-Authored-By
footer — three commit-message specs now disagree. **Priority:** Low, but the
divergence should be reconciled or documented as project-specific.

### jira (skills/jira/SKILL.md — 38 lines)
**Strengths:** Clean arg parsing, branch-name fallback, transition matching.
**Gaps:** No handling for atlassian MCP being unconnected/unauthenticated (the
likely first failure a user hits). **Priority:** Low.

### review (skills/review/SKILL.md — 57 lines)
**Strengths:** Lightweight fork to code-reviewer agent; clear severity output.
**Gaps:** Its checklist is a condensed duplicate of /code-review's Agents 1-2-4-6-9
— drift risk between three review skills (review, code-review, review-pr). Could
state its niche ("fast single-agent pass; use /code-review for the full parallel
audit") to justify coexistence. **Priority:** Low.

### internal-comms (skills/internal-comms/SKILL.md — 33 lines)
**Strengths:** Simple router to example formats; explicit fallback when examples/
missing (line 32). **Gaps:** None for scope. **Priority:** Low.

### book-plan / book-outline / book-draft / book-edit / book-research /
### book-title / book-marketing (7 files, 42-84 lines each)
**Strengths:** Consistent Input → Phases → Output shape; empty-args prompts; clear
scope boundaries and next-skill handoffs; save-location suggestions.
**Gaps (family-wide):** All seven declare `allowed-tools: Bash, Read, Grep, Glob,
Agent, Write, Edit, TodoWrite` (e.g. book-title/SKILL.md:7) — prose-generation
skills need at most Read/Write/Glob; 8 tools violates parallelism.md's 3-5 tool
scoping and grants Bash/Agent for no stated reason. book-research recommends
credible source types but never invokes WebSearch (it has no WebSearch/WebFetch in
allowed-tools despite being the one book skill that would legitimately use them).
**Priority:** Low.
**Recommendation:** Trim tool lists to `Read, Write, Glob` (add WebSearch/WebFetch
to book-research only).

---

## Cross-skill patterns

### P1 — Boilerplate model-routing line pasted where it's meaningless (Warning)
The identical sentence "Model routing: Sonnet for implementation; Haiku for
verification/scoring; Opus only for explicit architectural decisions." appears in
17+ skills, including skills that never spawn agents (video-downloader:6,
file-organizer:6, doc-pdf:7, doc-xlsx:7, internal-comms:7) and skills that ALSO
have a real routing table, duplicating it (explore:8 vs 12-17; review-pr:12 vs
19-27). It costs tokens on every load and dilutes the skills where routing is real.
**Fix:** Delete the line from non-agent-spawning skills; keep only per-phase tables
where agents are actually launched (fix, code-review, explore, plan-mission,
changelog-generator). Where a table exists, drop the duplicate line.

### P2 — /tmp as durable state (Warning)
Three distinct hazards share one root cause — /tmp is volatile, world-writable, and
unversioned:
- recount writes the script to `/tmp/recount_recipes.py`; build-cookbook:21 and
  update-cookbook:20 execute it if present (stale-version execution).
- code-review and review-pr checkpoint findings to `/tmp/*.md` with no scope
  fingerprint (wrong-context resume).
**Fix:** Ship scripts inside the skill directory; put checkpoints in the project
(`.claude/` or `.agent-notes/`) or stamp them with repo+HEAD and validate on resume.

### P3 — Resumability is excellent in the setup family, absent in the mutating
### orchestrators (Warning)
The `.X-progress.md` pattern (inputs + step checkboxes + stop-on-verify-failure) is
consistently applied across auth/payments/compliance/analytics/i18n/testing/
powerpoint/brand/bootstrap/upgrade-deps — a genuine strength. But the skills with
the most expensive-to-lose state lack it: sync-claude (mutates ~/.claude across 9
phases), plan-mission (user-confirmed decisions across 6 phases), fix (iteration
history). **Fix:** Port the existing pattern to those three.

### P4 — Verification asymmetry: exit code ≠ verified output (Suggestion)
doc-pdf codifies "never declare success blind" (reopen output, assert non-empty).
build-cookbook/update-cookbook (PDFs), recount (regex substitutions), sync-claude
(post-strip frontmatter) all treat exit-0 as success with no output validation.
**Fix:** Add one output assertion per skill, modeled on doc-pdf lines 53-64.

### P5 — Docs-drift checks exist for OAuth/Stripe/PostHog but not the other
### external surfaces (Suggestion)
Step 1b/2b/4b in auth/payments/analytics is a great pattern (WebFetch current docs
before templating). compliance-setup (Termly/Canny/SendGrid/R2), testing-setup
(vitest-pool-workers), powerpoint-addin-setup (manifest schema) template equally
drift-prone surfaces with no check. **Fix:** Replicate the pattern where template
breakage is plausible; skip where templates are self-contained.

### P6 — Operational readiness: adopted by the setup family and plan-mission,
### absent from code-mutating utility skills (Note)
auth/payments/compliance/analytics/i18n all carry SLI + failure-mode + rollback
sections; plan-mission enforces them per task; code-review audits them (Agent 11).
upgrade-deps and fix change production code with no rollback classification — both
are trivially "Reversible (git revert)" and should say so in one line, so
autonomous runs inherit the classification.

### P7 — Duplicate skills (Suggestion)
build-cookbook ≈ update-cookbook (same commands, different default); review's
checklist ⊂ code-review. Consolidate or state each variant's niche explicitly to
stop divergence (build-cookbook already lacks update-cookbook's stop-on-error
clause — divergence has begun).

### P8 — Spawned-agent prompt structure is strong where it matters most
(Positive) upgrade-deps Phase 4, plan-mission Phase 7 task files, and fix Phase
2/3 all follow parallelism.md's prompt anatomy (context/task/write-set/read-set/
quality bar). The weak spots are explore's unspecified specialist invocations and
code-review's checklist-only agent prompts.

---

## Priority index

| Priority | Skills |
|----------|--------|
| High | code-review (stale checkpoint, scope/inventory), review-pr (head_sha mismatch, stale checkpoint), sync-claude (no resume, unreviewed commit), recount (/tmp script + silent regex) |
| Medium | plan-mission (no checkpoint), upgrade-deps (no preflight), fix (no resume), explore (parallelism unstated, gh preflight), testing-setup (80 vs 90 contradiction), compliance-setup (docs drift, legal i18n), doc-xlsx (LibreOffice preflight), file-organizer (broken dup command, no undo manifest), build/update-cookbook (merge + verify), self-improve (size/agent-spec extraction) |
| Low | all remaining (auth-setup, payments-setup, analytics-setup, i18n-setup, brand-knowvah, powerpoint-addin-setup, project-bootstrap, sandbox, doc-pdf, webapp-testing, generate-question-bank, update-recipe-app, changelog-generator, health-journal-entry, commit, jira, review, internal-comms, video-downloader, 7× book-*) |

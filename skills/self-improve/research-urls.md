# Self-Improve Research URLs

Maintained by the self-improve skill. Agents A, B, and C pull their fetch
targets from the relevant section below. After each run, the skill updates
`last-verified` and `status` for each URL that was fetched.

Unreachable or thin URLs are added to `code-review-tasks.md` with a
replacement recommendation. Do not remove entries mid-run — set status to
`unreachable` and let the task file drive the update.

**Status values:** `active` | `unreachable` | `deprecated` | `unknown`

**Thin-content bar (applies to both active retention AND candidate promotion):**
- Agent A URLs: response ≥ 1000 chars, not a redirect stub / login wall / paywall teaser
- Agent B / C URLs: response ≥ 500 chars, same exclusions
A 200 status alone is not sufficient for either retention or promotion.

**Staleness threshold:** `active` entries with `last-verified` older than 90 days
decay to `unknown` on the next run. An `unknown` entry is re-verified before use;
it is not removed. This prevents the trusted set from silently accumulating sources
that were valid once and have since rotted.

Last full verification: 2026-07-23 (all active entries fetched and verified;
note: the changelog page truncates at ~35 days of entries — Apr 24–Jun 10 2026
window was unauditable from it; GitHub raw CHANGELOG.md filed as candidate)
Note: platform.claude.com/docs/en/docs/claude-code/* URLs verified 404 on 2026-06-09.
Claude Code docs now live at code.claude.com/docs/en/.
Note: platform.claude.com/docs/en/models/overview verified 404 on 2026-06-10.

---

## Agent A — Claude Code ecosystem

| URL                                                       | Purpose                                          | Last Verified | Status |
| --------------------------------------------------------- | ------------------------------------------------ | ------------- | ------ |
| https://code.claude.com/docs/en/changelog                 | PRIMARY: scan for new/changed/deprecated Claude Code features (last 90 days); page truncates ~35 days back — pair with GitHub CHANGELOG.md for older entries | 2026-07-23    | active |
| https://www.anthropic.com/blog                            | SECONDARY/optional: occasional Claude Code launch posts; thin (press newsroom) — use only if the changelog misses a topic | 2026-07-23    | active |
| https://platform.claude.com/docs/en/docs/claude-code/overview   | Core feature overview                            | 2026-06-10    | unreachable |
| https://platform.claude.com/docs/en/docs/claude-code/hooks      | Hook events and configuration                    | 2026-06-10    | unreachable |
| https://platform.claude.com/docs/en/docs/claude-code/settings   | Settings reference                               | 2026-06-10    | unreachable |
| https://platform.claude.com/docs/en/docs/claude-code/memory     | Memory system docs                               | 2026-06-10    | unreachable |
| https://platform.claude.com/docs/en/docs/claude-code/mcp        | MCP integration docs                             | 2026-06-10    | unreachable |
| https://platform.claude.com/docs/en/docs/claude-code/sub-agents | Sub-agent docs                                   | 2026-06-10    | unreachable |
| https://code.claude.com/docs/en/overview                  | Core feature overview — replaces unreachable platform.claude.com URL | 2026-07-23 | active |
| https://code.claude.com/docs/en/hooks                     | Hook events and configuration — replaces unreachable platform.claude.com URL | 2026-07-23 | active |
| https://code.claude.com/docs/en/settings                  | Settings reference — replaces unreachable platform.claude.com URL | 2026-07-23 | active |
| https://code.claude.com/docs/en/memory                    | Memory system docs — replaces unreachable platform.claude.com URL | 2026-07-23 | active |
| https://code.claude.com/docs/en/mcp                       | MCP integration docs — replaces unreachable platform.claude.com URL | 2026-07-23 | active |
| https://code.claude.com/docs/en/sub-agents                | Sub-agent docs — replaces unreachable platform.claude.com URL | 2026-07-23 | active |
| https://code.claude.com/docs/en/tutorials                 | Common workflows / tutorials — replaces unreachable platform.claude.com URL | 2026-07-23 | active |
| https://claude.com/blog/a-harness-for-every-task-dynamic-workflows-in-claude-code | Dynamic workflows deep dive from the Claude Code team (orchestration patterns) — promoted 2026-07-23 (fully read, ~45KB) | 2026-07-23 | active |

---

## Agent B — Model version and API surface

| URL                                                             | Purpose                            | Last Verified | Status |
| --------------------------------------------------------------- | ---------------------------------- | ------------- | ------ |
| https://code.claude.com/docs/en/model-config                    | Model aliases and effort levels    | 2026-07-23    | active |
| https://platform.claude.com/docs/en/about-claude/models/overview | Current model IDs and deprecations | 2026-07-23    | active |

---

## Agent C — Prompt structure and instruction design

| URL                                | Purpose                                                                  | Last Verified | Status |
| ---------------------------------- | ------------------------------------------------------------------------ | ------------- | ------ |
| https://www.anthropic.com/research | Recent Anthropic papers on instruction-following and agent orchestration | 2026-07-23    | active |
| https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents | Anthropic engineering: context engineering principles for agents — promoted 2026-07-23 (fully read by Agent C) | 2026-07-23 | active |

---

## Candidate URLs (not yet promoted — promote to an active section after one fetch that passes the thin-content bar above; 200 status alone is not sufficient)

| URL                                                                                       | Purpose                                                                                    | Suggested by    | Date Added |
| ----------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------ | --------------- | ---------- |
| https://modelcontextprotocol.io/docs                                                      | MCP protocol spec and server SDK docs                                                      | human           | 2026-06-05 |
| https://github.com/punkpeye/awesome-mcp-servers                                           | Community catalog of MCP servers by category                                               | human           | 2026-06-05 |
| https://semgrep.dev/docs                                                                  | Semgrep rule-based static analysis — offloads security pattern matching from LLM           | human           | 2026-06-05 |
| https://ast-grep.github.io/guide/introduction.html                                        | ast-grep structural search beyond current lsp.md coverage                                  | human           | 2026-06-05 |
| https://stryker-mutator.io/docs                                                           | Mutation testing (JS/TS/Python) — tells LLM which tests are structurally weak              | human           | 2026-06-05 |
| https://hypothesis.readthedocs.io/en/latest                                               | Property-based testing for Python — offloads edge-case discovery                           | human           | 2026-06-05 |
| https://fast-check.dev                                                                    | Property-based testing for JS/TS — offloads edge-case discovery                            | human           | 2026-06-05 |
| https://platform.claude.com/docs/en/docs/claude-code/tutorials                                  | Claude Code tutorials — unreachable 2026-06-09; replaced by code.claude.com/docs/en/tutorials (promoted 2026-06-10) | human           | 2026-06-05 |
| https://platform.claude.com/docs/en/models/overview                                       | FAIL: 404 on 2026-06-10 — corrected URL candidate still unreachable; find replacement for model IDs at platform.claude.com or docs.anthropic.com | Agent A         | 2026-06-09 |
| https://code.claude.com/docs/en/changelog                                                 | PROMOTED 2026-06-21 to Agent A primary (passed thin-content bar) — see Agent A section      | Discovery agent | 2026-06-05 |
| https://github.com/anthropics/claude-code                                                 | Official Claude Code GitHub repo — issues, discussions, example configs                    | Discovery agent | 2026-06-05 |
| https://registry.modelcontextprotocol.io/                                                 | Official MCP Registry for server discovery by category                                     | Discovery agent | 2026-06-05 |
| https://blog.modelcontextprotocol.io/posts/2025-11-25-first-mcp-anniversary/              | MCP 1-year anniversary: spec maturity, tool patterns, protocol evolution                   | Discovery agent | 2026-06-05 |
| https://smartscope.blog/en/generative-ai/claude/claude-code-best-practices-advanced-2026/ | Claude Code advanced best practices 2026: hooks, subagents, context management             | Discovery agent | 2026-06-05 |
| https://ofox.ai/blog/claude-code-hooks-subagents-skills-complete-guide-2026/              | Claude Code complete guide: hooks, subagents, skills configuration                         | Discovery agent | 2026-06-05 |
| https://beam.ai/agentic-insights/multi-agent-orchestration-patterns-production            | 6 multi-agent orchestration patterns for production systems                                | Discovery agent | 2026-06-05 |
| https://arxiv.org/abs/2512.12688                                                          | Theoretical foundations of prompt engineering — formal constraint specification (Dec 2025) | Discovery agent | 2026-06-05 |
| https://arxiv.org/abs/2509.17548                                                          | Prompts as software engineering artifacts — versioning, testing, maintenance               | Discovery agent | 2026-06-05 |
| https://arxiv.org/html/2501.15000v1                                                       | MDEval: evaluating and enhancing markdown awareness in LLMs — format effectiveness         | Discovery agent | 2026-06-05 |
| https://arxiv.org/html/2411.10541v1                                                       | Does prompt formatting impact LLM performance? Empirical study (Nov 2024)                  | Discovery agent | 2026-06-05 |
| https://arxiv.org/abs/2505.02133                                                          | Enhancing LLM code generation via multi-agent collaboration and runtime debugging          | Discovery agent | 2026-06-05 |
| https://arxiv.org/html/2508.00083v1                                                       | Survey: code generation with LLM-based agents — patterns and failure modes                 | Discovery agent | 2026-06-05 |
| https://arxiv.org/html/2601.00509                                                         | LLM-assisted secure code generation via RAG and multi-tool feedback                        | Discovery agent | 2026-06-05 |
| https://arxiv.org/pdf/2504.18985                                                          | Tracking LLM test generation maturity in industry — continuous evaluation                  | Discovery agent | 2026-06-05 |
| https://arxiv.org/html/2511.21382v1                                                       | LLMs for unit test generation: achievements, challenges, defect rates                      | Discovery agent | 2026-06-05 |
| https://arxiv.org/pdf/2604.03196                                                          | From claims to reality: code review agents in pull requests — empirical                    | Discovery agent | 2026-06-05 |
| https://arxiv.org/pdf/2509.21361                                                          | Maximum effective context window for real-world LLM applications (~20K tokens)             | Discovery agent | 2026-06-05 |
| https://arxiv.org/pdf/2604.08290                                                          | Tokalator: context engineering toolkit for AI coding assistants                            | Discovery agent | 2026-06-05 |
| https://arxiv.org/abs/2510.05748                                                          | Communication enables cooperation in LLM multi-agent systems                               | Discovery agent | 2026-06-05 |
| https://arxiv.org/pdf/2506.02943                                                          | Multi-agent LLMs for JUnit test generation — hallucination to consensus                    | Discovery agent | 2026-06-05 |
| https://arxiv.org/pdf/2603.15911                                                          | Human-AI synergy in agentic code review — collaboration patterns                           | Discovery agent | 2026-06-05 |
| https://code.claude.com/docs/en/agent-teams                                               | Agent teams: parallel teammates with independent context, SendMessage coordination          | Agent A         | 2026-06-20 |
| https://code.claude.com/docs/en/agent-view                                                | Background agents: run/monitor many parallel full sessions from one screen                  | Agent A         | 2026-06-20 |
| https://code.claude.com/docs/en/routines                                                  | Routines: Anthropic-hosted scheduled/cron + GitHub-event-triggered Claude Code runs         | Agent A         | 2026-06-20 |
| https://code.claude.com/docs/en/worktrees                                                 | Worktree isolation for subagents (isolation: worktree) and base-branch selection            | Agent A         | 2026-06-20 |
| https://code.claude.com/docs/en/skills                                                    | Skills config: context: fork, run-in-subagent, disable-model-invocation, frontmatter        | Agent A         | 2026-06-20 |
| https://claude.com/blog/steering-claude-code-skills-hooks-rules-subagents-and-more        | Official guide: choosing CLAUDE.md vs rules vs skills vs subagents vs hooks by context cost, compaction persistence, authority | Discovery agent | 2026-07-23 |
| https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents         | Anthropic engineering: harness design for multi-context-window autonomous work — bears on autonomous-execution.md | Discovery agent | 2026-07-23 |
| https://www.anthropic.com/engineering/writing-tools-for-agents                            | Anthropic engineering: designing agent tools that minimize context consumption              | Discovery agent | 2026-07-23 |
| https://www.anthropic.com/engineering/equipping-agents-for-the-real-world-with-agent-skills | Anthropic engineering: Agent Skills design + progressive disclosure principle             | Discovery agent | 2026-07-23 |
| https://www.anthropic.com/engineering/multi-agent-research-system                         | Anthropic engineering: production multi-agent orchestration lessons — bears on parallelism.md | Discovery agent | 2026-07-23 |
| https://www.anthropic.com/engineering/code-execution-with-mcp                             | Anthropic engineering: code execution instead of direct MCP tool calls for token efficiency | Discovery agent | 2026-07-23 |
| https://www.anthropic.com/research/building-effective-agents                              | Anthropic: workflows vs agents distinction, simplicity/transparency/ACI principles          | Discovery agent | 2026-07-23 |
| https://resources.anthropic.com/hubfs/2026%20Agentic%20Coding%20Trends%20Report.pdf       | Anthropic 2026 Agentic Coding Trends Report (PDF, 834KB verified; needs PDF reader not WebFetch) | Discovery agent | 2026-07-23 |
| https://code.claude.com/docs/en/hooks-guide                                               | Official hooks how-to guide (distinct from hooks reference already active)                  | Discovery agent | 2026-07-23 |
| https://arxiv.org/abs/2605.10039                                                          | Preprint: factorial study of config-file structure variables on coding-agent instruction adherence — directly bears on CLAUDE.md/rules design | Discovery agent | 2026-07-23 |
| https://arxiv.org/abs/2601.20404                                                          | Preprint: impact of AGENTS.md files on coding-agent efficiency/token cost — bloated context files can add >20% cost | Discovery agent | 2026-07-23 |
| https://arxiv.org/abs/2503.13657                                                          | Preprint: MAST taxonomy — why multi-agent LLM systems fail (1,600+ traces; spec ambiguity, coordination, verification gaps) | Discovery agent | 2026-07-23 |
| https://arxiv.org/abs/2507.13334                                                          | Preprint: survey of context engineering for LLMs (write/select/compress/isolate strategies) | Discovery agent | 2026-07-23 |
| https://arxiv.org/abs/2510.00615                                                          | Preprint: ACON — optimized context compression for long-horizon agents, 26-54% peak-token reduction, gradient-free | Discovery agent | 2026-07-23 |
| https://arxiv.org/abs/2606.22528                                                          | Preprint: governance decay — context compaction silently erases safety constraints in long-horizon agents; bears on post-compaction re-read rule | Discovery agent | 2026-07-23 |
| https://arxiv.org/abs/2505.16944                                                          | Preprint: AgentIF — benchmark of instruction following under long agentic system prompts    | Discovery agent | 2026-07-23 |
| https://arxiv.org/abs/2502.12197                                                          | Preprint: system prompt robustness — instructions in system vs user message follow differently | Discovery agent | 2026-07-23 |
| https://arxiv.org/abs/2605.23574                                                          | Preprint: quantitative goal persistence in long-horizon agents (PushBench; false completion, progress drift) | Discovery agent | 2026-07-23 |
| https://arxiv.org/abs/2509.25370                                                          | Preprint: Agent Error Taxonomy + AgentDebug — where LLM agents fail and root-cause recovery | Discovery agent | 2026-07-23 |
| https://arxiv.org/abs/2604.03515                                                          | Preprint: source-code taxonomy of coding-agent scaffold architectures (compaction, tools, loops) | Discovery agent | 2026-07-23 |
| https://arxiv.org/abs/2604.07192                                                          | Preprint: compact constraint encoding for LLM code gen — token economics vs constraint compliance; extends MOSAIC findings in prompting-quality.md | Discovery agent | 2026-07-23 |
| https://arxiv.org/abs/2601.10343                                                          | Preprint: OctoBench — scaffold-aware instruction following in repository-grounded agentic coding | Discovery agent | 2026-07-23 |
| https://arxiv.org/abs/2606.25257                                                          | Preprint: empirical study of how developers maintain and evolve agent instruction files over time | Discovery agent | 2026-07-23 |
| https://arxiv.org/abs/2508.14419                                                          | Preprint: static analysis as a feedback loop for LLM-generated code — evidence for tool offloading | Discovery agent | 2026-07-23 |
| https://blog.jetbrains.com/research/2025/12/efficient-context-management/                 | JetBrains Research: observation masking matches LLM summarization quality on SWE-bench at lower compute | Discovery agent | 2026-07-23 |
| https://martinfowler.com/articles/reliable-llm-bayer.html                                 | Martin Fowler site: building reliable agentic AI systems in production (Bayer case study)   | Discovery agent | 2026-07-23 |
| https://cursor.com/blog/semsearch                                                         | Cursor: semantic search vs grep for coding agents — 12.5% avg accuracy gain; bears on lsp.md search guidance | Discovery agent | 2026-07-23 |
| https://testdouble.com/insights/keep-your-coding-agent-on-task-with-mutation-testing      | Test Double: mutation testing as a feedback loop to keep coding agents on task — pairs with stryker candidate | Discovery agent | 2026-07-23 |
| https://code.claude.com/docs/llms.txt                                                     | Complete Claude Code docs index — discover all pages before exploring                       | Agent A         | 2026-07-23 |
| https://code.claude.com/docs/en/best-practices                                            | Official prompting and context-management best practices                                    | Agent A         | 2026-07-23 |
| https://code.claude.com/docs/en/context-window                                            | Context window mechanics, startup context layout, what survives compaction                  | Agent A         | 2026-07-23 |
| https://code.claude.com/docs/en/workflows                                                 | Dynamic workflows: JS harnesses that spawn/coordinate subagents, saved to ~/.claude/workflows | Agent A       | 2026-07-23 |
| https://code.claude.com/docs/en/features-overview                                         | Extension decision guide: CLAUDE.md vs rules vs skills vs hooks vs subagents                | Agent A         | 2026-07-23 |
| https://code.claude.com/docs/en/permission-modes                                          | Permission modes incl. auto mode, dontAsk, manual alias                                     | Agent A         | 2026-07-23 |
| https://code.claude.com/docs/en/channels                                                  | Channels: MCP servers pushing external events (Telegram/Discord/webhooks) into sessions     | Agent A         | 2026-07-23 |
| https://code.claude.com/docs/en/large-codebases                                           | Monorepo config: claudeMdExcludes, nested CLAUDE.md/rules layout                            | Agent A         | 2026-07-23 |
| https://github.com/anthropics/claude-code/blob/main/CHANGELOG.md                          | Full changelog history — web changelog page truncates at ~35 days of entries                | Agent A         | 2026-07-23 |
| https://platform.claude.com/docs/en/build-with-claude/effort                              | Effort parameter reference (levels per model, API semantics)                                | Agent B         | 2026-07-23 |
| https://platform.claude.com/docs/en/about-claude/models/introducing-claude-fable-5-and-claude-mythos-5 | Fable 5 / Mythos 5 launch details and API changes                              | Agent B         | 2026-07-23 |
| https://platform.claude.com/docs/en/build-with-claude/thinking-steering-and-cost          | Adaptive thinking: steering, cost control (replaces budget_tokens patterns)                 | Agent B         | 2026-07-23 |
| https://code.claude.com/docs/en/goal                                                      | Goal setting for long-running Fable 5 sessions (keep working until outcome holds)           | Agent B         | 2026-07-23 |
| https://code.claude.com/docs/en/advisor                                                   | Advisor model: mid-task second-model consultation (advisorModel setting)                    | Agent B         | 2026-07-23 |
| https://platform.claude.com/docs/en/about-claude/models/migration-guide                   | Migration guide to Opus 4.8 (and tracking future model migrations)                          | Agent B         | 2026-07-23 |

---

## Discovery Queries

Organized by theme. The discovery agent runs all of these each pass via
WebSearch, evaluates results against `research-sources.md` tier criteria,
fetches the top candidates to assess content quality, and adds qualifying
new entries to **Candidate URLs** above. Queries are maintained here so they
are versioned and curated independently of the skill logic.

Speed is not a criterion for self-improve runs. Breadth is. Add queries
freely; remove only if a theme is fully saturated in the active URL list.

### Claude Code and Anthropic

- `"Claude Code" new features 2025 2026`
- `site:platform.claude.com "Claude Code"`
- `site:anthropic.com/research agent instruction-following`
- `"Claude Code" hooks settings agents best practices`
- `Anthropic model capabilities limitations coding 2026`

### Agentic coding and AI-assisted development

- `agentic coding patterns best practices 2025 2026`
- `AI coding assistant workflow integration research`
- `LLM code generation quality techniques research`
- `AI pair programming patterns developer experience`
- `autonomous coding agent design research`

### Context management

- `LLM context window management strategies research`
- `long context LLM agent techniques 2025`
- `conversation context preservation LLM`
- `"context window" coding assistant optimization`
- `LLM working memory agent architecture research`

### Staying on task and instruction following

- `LLM instruction following research 2025 2026`
- `agent task completion multi-step execution research`
- `LLM task drift focus system prompt research`
- `"instruction following" system prompt structure effectiveness`
- `LLM goal persistence agent research`

### Compaction and summarization

- `LLM context compaction summarization agent research`
- `conversation summarization LLM memory research`
- `LLM memory hierarchies agent architecture`
- `"context compression" LLM agent research 2025`

### Expressing constraints

- `LLM constraint specification prompt engineering research`
- `system prompt guardrails constraint satisfaction research`
- `instruction adherence LLM agent study`
- `"constraint keywords" LLM prompt effectiveness`
- `hard vs soft constraints LLM agent behavior`

### Human-AI collaboration

- `human-AI collaboration software development research`
- `developer AI workflow integration best practices 2025`
- `interactive programming AI assistant research`
- `human in the loop agent design research`
- `"co-pilot" programming patterns effectiveness`

### Multi-agent orchestration

- `multi-agent orchestration patterns research 2025`
- `LLM agent coordination communication research`
- `"agentic systems" design patterns evaluation`
- `parallel agent execution coordination research`
- `multi-agent task decomposition research`

### Prompt engineering and system prompt design

- `prompt engineering research arxiv 2025 2026`
- `system prompt structure LLM effectiveness research`
- `"chain of thought" agent reasoning prompt research`
- `LLM prompt design principles empirical research`
- `instruction format markdown LLM response quality`

### Reliability and error handling

- `LLM agent reliability robustness research`
- `error recovery agentic systems research`
- `LLM hallucination mitigation coding context`
- `agent failure modes detection recovery research`

### Code quality and testing with LLMs

- `LLM test generation quality research`
- `AI code review effectiveness research`
- `LLM refactoring code quality research 2025`
- `test-driven development AI assistant research`

### Tool-augmented LLMs — offloading to specialized tools

The key question per query: what tasks are LLMs structurally bad at that a
deterministic or specialized tool does reliably? Look for accuracy improvement
evidence, not just integration tutorials.

**Research and paradigms:**
- `"tool augmented" LLM code generation accuracy research 2025 2026`
- `"tool use" LLM agent developer tools coding accuracy improvement`
- `LLM specialized tool integration research ReAct coding`
- `"function calling" LLM code analysis accuracy research`
- `tool-calling LLM agent correctness improvement empirical`

**MCP ecosystem — practical catalog:**
- `"model context protocol" MCP server tools catalog 2025`
- `awesome MCP servers developer tools list`
- `site:github.com "awesome-mcp" OR "mcp-servers" list`
- `MCP server static analysis linting code intelligence`
- `"modelcontextprotocol" developer tools integration`

**Static analysis and security offloading:**
- `semgrep LLM code review integration accuracy`
- `"static analysis" LLM agent integration developer tools`
- `AST tree-sitter LLM code understanding accuracy`
- `"language server protocol" LLM agent integration accuracy`
- `ShellCheck bandit trivy LLM security agent integration`

**Code intelligence beyond LSP:**
- `code search semantic LLM agent accuracy tools`
- `symbol indexing LLM agent ctags universal-ctags`
- `"code intelligence" tools LLM developer agent 2025`
- `ripgrep ast-grep LLM agent structural search tools`

**Test quality and coverage offloading:**
- `mutation testing LLM agent code quality stryker mutmut`
- `"property based testing" LLM agent code generation`
- `code coverage analysis LLM integration accuracy`
- `"test quality" automated tools LLM agent integration`

**Dependency, vulnerability, and schema tools:**
- `dependency analysis tools LLM agent accuracy`
- `SBOM vulnerability scanning LLM agent integration`
- `OpenAPI schema validation LLM agent accuracy`
- `"json schema" validator LLM agent contract testing`
- `secret detection gitleaks LLM agent security`

**Architecture and complexity tools:**
- `cyclomatic complexity tools LLM agent code review`
- `dependency graph visualization LLM coding agent`
- `"code metrics" automated tools LLM agent integration`
- `architecture fitness functions automated LLM agent`

# Self-Improve Phase 1 — Agent X (Discovery) — 2026-07-23

## Candidate rows added to research-urls.md (29)

**Anthropic / official (Tier 1):**
| URL | Purpose |
|-----|---------|
| https://claude.com/blog/steering-claude-code-skills-hooks-rules-subagents-and-more | Choosing CLAUDE.md vs rules vs skills vs subagents vs hooks by context cost, compaction persistence, authority |
| https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents | Context engineering principles for agents |
| https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents | Harness design for multi-context-window autonomous work |
| https://www.anthropic.com/engineering/writing-tools-for-agents | Designing agent tools that minimize context consumption |
| https://www.anthropic.com/engineering/equipping-agents-for-the-real-world-with-agent-skills | Agent Skills design + progressive disclosure |
| https://www.anthropic.com/engineering/multi-agent-research-system | Production multi-agent orchestration lessons |
| https://www.anthropic.com/engineering/code-execution-with-mcp | Code execution instead of direct MCP calls for token efficiency |
| https://www.anthropic.com/research/building-effective-agents | Workflows vs agents; simplicity/transparency/ACI principles |
| https://resources.anthropic.com/hubfs/2026%20Agentic%20Coding%20Trends%20Report.pdf | Anthropic 2026 Agentic Coding Trends Report (PDF) |
| https://code.claude.com/docs/en/hooks-guide | Official hooks how-to guide (distinct from active hooks reference) |

**arxiv preprints (Tier 4, AI/ML — flagged preprint):**
| URL | Purpose |
|-----|---------|
| https://arxiv.org/abs/2605.10039 | Factorial study: config-file structure variables vs coding-agent instruction adherence |
| https://arxiv.org/abs/2601.20404 | AGENTS.md impact on agent efficiency; bloated context files add >20% cost |
| https://arxiv.org/abs/2503.13657 | MAST: why multi-agent LLM systems fail (NeurIPS 2025) |
| https://arxiv.org/abs/2507.13334 | Survey of context engineering (write/select/compress/isolate) |
| https://arxiv.org/abs/2510.00615 | ACON context compression, 26-54% peak-token reduction |
| https://arxiv.org/abs/2606.22528 | Governance decay: compaction silently erases safety constraints |
| https://arxiv.org/abs/2505.16944 | AgentIF: instruction following under long agentic prompts |
| https://arxiv.org/abs/2502.12197 | System prompt robustness (system vs user message placement) |
| https://arxiv.org/abs/2605.23574 | Quantitative goal persistence in long-horizon agents (PushBench) |
| https://arxiv.org/abs/2509.25370 | Agent Error Taxonomy + AgentDebug |
| https://arxiv.org/abs/2604.03515 | Source-code taxonomy of coding-agent scaffold architectures |
| https://arxiv.org/abs/2604.07192 | Compact constraint encoding: token economics vs compliance |
| https://arxiv.org/abs/2601.10343 | OctoBench: scaffold-aware instruction following in agentic coding |
| https://arxiv.org/abs/2606.25257 | How developers maintain/evolve agent instruction files |
| https://arxiv.org/abs/2508.14419 | Static analysis as feedback loop for LLM-generated code |

**Practitioner (Tier 3, ≤18 months, named orgs):**
| URL | Purpose |
|-----|---------|
| https://blog.jetbrains.com/research/2025/12/efficient-context-management/ | Observation masking matches LLM summarization on SWE-bench, cheaper |
| https://martinfowler.com/articles/reliable-llm-bayer.html | Reliable agentic AI systems in production (Bayer) |
| https://cursor.com/blog/semsearch | Semantic search vs grep: 12.5% avg accuracy gain for agents |
| https://testdouble.com/insights/keep-your-coding-agent-on-task-with-mutation-testing | Mutation testing as agent feedback loop |

## Discovery Summary

- Queries run: 81 (all 80 registry queries + 1 supplemental site:anthropic.com/engineering after it surfaced organically).
- Results evaluated: ~420 search hits; ~60 shortlisted against tier/novelty/actionability; 6 verification fetches.
- Candidates added: 29 — themes: Claude Code steering (official), context engineering/compaction (7), instruction adherence & config-file structure (7), multi-agent failure/orchestration (2), goal persistence & agent failure taxonomies (3), coding-agent scaffold architecture (2), tool offloading (3), skills/tools design (3).
- Biggest gap closed: the Anthropic engineering blog (8 Tier 1 pages) was entirely absent from the registry despite being the most authoritative source for agent/skill/hook design.
- Weak themes: human-AI collaboration and code-metrics/complexity-tool queries returned mostly Tier 5 marketing content or already-registered work — those query sets are near-saturated; consider pruning or sharpening them.
- Note: 2026-02 ETH Zurich finding (bloated AGENTS.md raises cost >20% without success gains) directly challenges the aggregate ~62KB rules/ footprint — flagged for Phase 2 audit attention.

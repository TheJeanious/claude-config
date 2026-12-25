# Code Navigation with LSP

LSP plugins are installed: typescript-lsp, pyright-lsp, rust-analyzer-lsp,
csharp-lsp, jdtls-lsp, clangd-lsp. No LSP is installed for Go, PHP,
Ruby, or PowerShell — use ast-grep there. These provide semantic
navigation that is faster and more precise than text search.

**Priority order for code search:**
1. **LSP** — types, and every use of a known symbol. Load it with ToolSearch.
2. **ast-grep** — definitions, calls, and code shapes:
   ```sh
   ast-grep outline src/a.ts                  # symbols in a file
   ast-grep run -p 'foo($$$)' --lang ts src   # calls; $O.foo($$$) for methods
   ```
   No match may mean a wrong pattern (`foo($$$)` finds nothing in C): use the
   rule form in `~/.claude/docs/reference/lsp.md` before trusting an empty result.
3. **Grep/Glob** — text, docs, logs, several names at once, unknown names.

`hooks/gate-code-search.py` blocks a Bash grep or rg for one call or definition once
and gives the ast-grep command; run that.

## Diagnostics

After every file edit, LSP automatically reports type errors and
warnings. Do not run a separate build step to check for type errors —
read the diagnostics that LSP already pushed. Fix all reported errors
before moving on.

## Subagent note

Subagents do not have the LSP tool in their frontmatter. For symbol-level
navigation in subagent context, use:

- **Grep/Glob** for discovery — finding files, string literals, and
  locating a symbol's first occurrence when the name isn't yet known
- **`ast-grep`** for structural search — the same tasks the orchestrator
  table above assigns to ast-grep (argument-shape matches, missing
  `else` branches, swallowed-catch detection, and so on)
- The project's typecheck command (`tsc --noEmit`, `mypy`, etc.) after
  edits, as the quality bar — instead of reading LSP diagnostics, which
  subagents cannot see

Both `ast-grep` and a typecheck command are shell commands, so they bind
only agents whose frontmatter grants Bash. An agent without Bash uses
Grep for structural approximation and leaves the typecheck to the
orchestrator's quality gate.

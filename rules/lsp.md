# Code Navigation with LSP

LSP plugins are installed: typescript-lsp, pyright-lsp, rust-analyzer-lsp,
csharp-lsp, jdtls-lsp, clangd-lsp. No LSP is installed for Go, PHP, Ruby,
or PowerShell — use ast-grep there.
These provide semantic navigation that is faster and more precise than
text search.

**Priority order for code search:**
1. **LSP** — symbol is known; use go-to-definition, find-references, hover
2. **ast-grep** — pattern is structural; use when shape matters, not just text
3. **Grep/Glob** — last resort: non-code content, unknown symbol name, unsupported file type

> **Subagent scope:** This rule governs the orchestrator only. Subagents have
> no LSP tool — see the Subagent note section below.

## When to use LSP (not Grep)

Use LSP for any task where you know the symbol name:

| Task | Use LSP | Avoid |
|------|---------|-------|
| Find where a function is defined | go to definition | Grep or ast-grep for function name |
| Find all callers of a function | find references | Grep or ast-grep for function name |
| Find where a variable is declared | go to definition | Grep or ast-grep for var name |
| Find all usages of a variable | find references | Grep or ast-grep for var name |
| Find all implementations of an interface | find implementations | Grep or ast-grep |
| Get type signature of a symbol | hover info | Read the file |
| List all symbols in a file | symbol listing | Read + scan manually |
| Trace a call chain | call hierarchy | Grep repeatedly |

## When to use ast-grep (not Grep)

`ast-grep` understands code structure via tree-sitter. Use `ast-grep`, not
Grep, for any search that involves code shape rather than exact text.
Claude Code does not detect these cases on its own — invoke `ast-grep` explicitly:

| Task | Use ast-grep | NOT Grep |
|------|-------------|----------|
| Find all `await` calls not inside `try/catch` | structural pattern | regex guess |
| Find function calls with a specific argument shape | `ast-grep run -p 'fn($A, null)'` | brittle regex |
| Find all `if` statements missing an `else` | structural query | impossible cleanly |
| Detect interpolated SQL / command injection patterns | AST pattern | regex false-positives |
| Find deprecated API call patterns | pattern with wildcards | text search |
| Locate all `catch` blocks that swallow errors silently | structural match | noisy regex |

**Quick reference:**
```bash
# Search for a pattern in a language
ast-grep run -p 'console.log($$$)' --lang ts

# Run a named rule file
ast-grep scan --rule rules/no-promise-all-settled.yaml

# Rewrite: rename a function call
ast-grep run -p 'foo($A)' -r 'bar($A)' --lang ts
```

Wildcards: `$VAR` matches a single node; `$$$ARGS` matches zero-or-more nodes.

## When to use Grep/Glob (not LSP or ast-grep)

Use Grep/Glob only for non-code content or when ast-grep doesn't support
the file type:

- Searching for a string literal in comments, docs, or config files
- Discovering which files contain a topic or term (initial orientation)
- File types without tree-sitter grammar support in ast-grep
- Initial discovery when you don't yet know the symbol name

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

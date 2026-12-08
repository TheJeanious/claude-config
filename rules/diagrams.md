---
paths:
  - "**/*.mmd"
  - "**/*.md"
---

# Diagrams

Mermaid is the default for every generated diagram — fenced ```` ```mermaid ````
blocks in Markdown, `.mmd` files standalone. Do not use ASCII art or prose
where a diagram type fits.

Two exceptions only:
- The destination has a fixed renderer that only supports PlantUML — match it
  there and say why.
- The project already standardizes on another notation — match it; don't
  convert existing diagrams as a side effect of unrelated work.

Full rubric (diagram type by question), tie-breakers, and quality bar
(label every edge, cap ~15 nodes, current-or-proposed not both):
`~/.claude/docs/reference/diagrams.md`.

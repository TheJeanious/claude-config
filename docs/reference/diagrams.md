# Diagrams — reference

Lookup material for `rules/diagrams.md`.

## Mermaid is the default

Use Mermaid for all generated diagrams.

- In Markdown, use a fenced block: ```` ```mermaid ````
- For standalone diagrams outside prose, use a `.mmd` file
- Never use ASCII art or a prose description where a diagram type
  from the rubric below fits
- One diagram per fenced block — do not stack multiple diagram
  definitions in a single fence

### When the target cannot render Mermaid

Two cases, and only these two:

- **The destination has a fixed renderer that only supports
  PlantUML.** Match that renderer's notation there, and say in
  your response why.
- **The project already standardizes on PlantUML.** Match the
  project. Do not convert its existing diagrams as a side effect
  of unrelated work.

Neither case is a reason to reach for another notation by default.
If a local renderer or preprocessor is available, Mermaid wins.

## Rubric — pick by the question the diagram answers

| The question | Diagram type | Opener |
|---|---|---|
| Who calls whom, in what order? | Sequence | `sequenceDiagram` |
| What are the types and how do they relate? | Class | `classDiagram` |
| What does the control flow / branching look like? | Flowchart | `flowchart TD` |
| What are the deployable parts and their interfaces? | Flowchart (subgraphs) | `flowchart TD` |
| Where does it run — hosts, containers, regions? | Flowchart (subgraphs) | `flowchart TD` |
| What states can this entity be in, and what transitions are legal? | State | `stateDiagram-v2` |
| What is the database schema? | ER | `erDiagram` |
| What does this payload look like? | no Mermaid form; use a table or code block | — |
| What is the network topology / subnetting? | no Mermaid form; use a table or code block | — |
| How does the work break down hierarchically? | Mind map | `mindmap` |
| What is the schedule and what blocks what? | Gantt | `gantt` |
| What does this screen look like? | no Mermaid form; use a table or code block | — |
| What are the system boundaries at C4 level 1–3? | C4 | `C4Context` / `C4Container` |
| What is the end-to-end user experience over time? | Journey | `journey` |
| What happened, and when? | Timeline | `timeline` |
| How do options compare on two axes? | Quadrant | `quadrantChart` |

### Tie-breakers

- **Sequence vs. Flowchart** — sequence when *who* does it matters
  (multiple participants exchanging messages); flowchart when only
  *what happens next* matters (branching inside one component).
- **Component vs. Deployment (flowchart subgraphs)** — group by
  logical structure (what talks to what) for component views;
  group by physical placement (what runs where) for deployment
  views. Label each subgraph with which kind it is.
- **Class vs. ER** — class for code types and behavior; ER for
  persisted schema. Do not use one to document the other.
- **State vs. Flowchart** — state when the subject is a single
  entity's lifecycle; flowchart when the subject is a process.
- If two types both fit, pick the one with fewer elements. A
  diagram that needs a legend to read has the wrong type.

## Quality bar

- Label every edge. An unlabeled arrow states a relationship
  exists but not what it is.
- Cap at ~15 nodes. Past that, split into a high-level diagram
  plus per-area detail diagrams rather than shrinking the font.
- Diagram the current or proposed state, not both in one figure.
- Prefer Mermaid's built-in C4 and Gantt syntax over hand-drawn
  approximations of a standard notation.

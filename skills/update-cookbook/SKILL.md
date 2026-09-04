---
name: update-cookbook
description: >
  Regenerate one or all Jeanius Kitchen cookbook PDFs after adding or
  changing recipes. Runs recount first, builds the specified PDF(s),
  and commits all updated files.
  Usage: /update-cookbook [small-batch|main|v2|compact|condensed|minimal|all]
  Default (no args): small-batch only (fastest; use `all` to rebuild everything).
---

# /update-cookbook — Cookbook PDF Updater

Run the steps below from the repo root. Report what was built and
whether a commit was created or skipped.

## Steps

1. **Recount** — refresh photo and GF status counts:

   If `/tmp/recount_recipes.py` already exists, run it directly:
   ```bash
   python3 /tmp/recount_recipes.py
   ```
   If the script is missing, invoke the `/recount` skill first to write
   and run it, then continue here.

2. **Determine which cookbooks to build** from the skill args:

   | Arg | Script |
   |-----|--------|
   | `small-batch` (default) | `python3 recipes/cookbook/create_cookbook_pdf_small_batch.py` |
   | `main` | `python3 recipes/cookbook/create_cookbook_pdf.py` |
   | `v2` | `python3 recipes/cookbook/create_cookbook_pdf_v2.py` |
   | `compact` | `python3 recipes/cookbook/create_cookbook_pdf_compact.py` |
   | `condensed` | `python3 recipes/cookbook/create_cookbook_pdf_condensed.py` |
   | `minimal` | `python3 recipes/cookbook/create_cookbook_pdf_minimal.py` |
   | `all` | run all six scripts above in order |

   If no arg is provided, default to `small-batch`.

3. **Run each selected script** from the repo root. Run them one at a
   time — they are long-running and produce output. If a script exits
   non-zero, stop and report the error; do not commit.

4. **Check for changes** — only stage files that actually changed:
   ```bash
   git diff --name-only recipes/cookbook/*.pdf \
     recipes/RECIPE-STATUS.md recipes/small-batch/RECIPE-LIST.md
   ```

5. **Commit** (only if files changed):
   ```bash
   git add recipes/cookbook/*.pdf recipes/RECIPE-STATUS.md \
           recipes/small-batch/RECIPE-LIST.md
   git commit -m "chore(cookbook): regenerate PDFs and update counts"
   ```
   If nothing changed, report "cookbook is already up to date" and skip.

## Output to report

- Which PDFs were built and whether each succeeded or failed
- Any individual entry changes from recount (photo Yes/No flips, new entries)
- Final recipe counts (total, with photo, without photo)
- Whether a commit was created or skipped

## Notes

- **Default is `small-batch`** — it's the fastest script and the most
  actively maintained cookbook. Use `all` when you've added recipes to
  the main collection, or specify the exact book(s) you changed.
- Build times: `small-batch` and `v2` are fastest (~30s); `main`,
  `compact`, `condensed` take 1–3 minutes each.
- If a script fails with a missing dependency, run:
  `pip3 install reportlab markdown pillow`
- After committing, run `git push` to deploy. Cloudflare Pages does
  not host the cookbook PDFs, but keeping them committed keeps the
  repo the source of truth.
- Run `/update-recipe-app` separately if you also need to update the
  recipe PWA data — the two skills are independent.

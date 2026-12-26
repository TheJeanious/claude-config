---
name: create-repo
description: >
  Create a new GitHub repository and its local folder at
  ~/git/<org>/<repo>. Private unless the user explicitly says otherwise.
  Use when asked to create, start or set up a new repo or repository.
  Usage: /create-repo [org] [name]
---

# /create-repo

All creation goes through `scripts/create-repo.sh`. Do not run
`gh repo create` or `git init` by hand, because the script holds the safety
checks.

## 1. Ask before creating anything

Ask for whichever of these the user has not already stated. Do not infer
either one from the current folder.

1. **Repo name**
2. **Organization**: get the choices from
   `bash ~/.claude/skills/create-repo/scripts/create-repo.sh --list-owners`
   (the first line is the personal account) and offer them with
   `AskUserQuestion`.

Ask for the name as a plain question in your reply, since it is free text.

## 2. Visibility

The repo is private. Pass `--public` only when the user has explicitly said
the repo is public or not private. Silence, an open-source licence or a
public-sounding name does not count.

## 3. Run the script

```bash
bash ~/.claude/skills/create-repo/scripts/create-repo.sh <org> <name>
```

It creates `~/git/<org>/<name>` (reusing an existing org folder regardless of
capitalisation), makes an empty initial commit if there are none, creates the
GitHub repo and pushes. It never stages files.

If it reports that the folder is not empty, show the user the folder's
contents and ask whether to use it. Re-run with `--adopt` only after a yes.
Existing commits will be pushed; uncommitted files will not.

On any other error, report it and stop. Do not delete a GitHub repo or a
local folder to retry.

## 4. Report

Give the repo link, visibility and local path from the script's output.

## Testing the script

`bash ~/.claude/skills/create-repo/scripts/test-create-repo.sh` uses a fake
`gh`, so it creates nothing on GitHub.

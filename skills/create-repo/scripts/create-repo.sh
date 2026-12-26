#!/usr/bin/env bash
# Create a GitHub repo and its local clone at $GIT_ROOT/<owner>/<name>.
# Usage: create-repo.sh <owner> <name> [--public] [--adopt]
#        create-repo.sh --list-owners
set -euo pipefail

GIT_ROOT="${GIT_ROOT:-$HOME/git}"
VISIBILITY=private
ADOPT=no

die() { echo "error: $*" >&2; exit 1; }

list_owners() {
  gh api user --jq .login
  gh api user/orgs --jq '.[].login'
}

parse_args() {
  [ $# -ge 2 ] || die "usage: create-repo.sh <owner> <name> [--public] [--adopt]"
  OWNER="$1"
  NAME="$2"
  shift 2
  for flag in "$@"; do
    case "$flag" in
      --public) VISIBILITY=public ;;
      --adopt) ADOPT=yes ;;
      *) die "unknown option: $flag" ;;
    esac
  done
}

validate_names() {
  local pattern='^[A-Za-z0-9._-]+$' value
  for value in "$OWNER" "$NAME"; do
    [[ "$value" =~ $pattern && "$value" != "." && "$value" != ".." ]] ||
      die "invalid owner or repo name: '$value' (letters, digits, . _ - only)"
  done
}

check_remote_free() {
  local out
  if out="$(gh repo view "$OWNER/$NAME" --json url --jq .url 2>&1)"; then
    die "$OWNER/$NAME already exists on GitHub"
  fi
  # Only "not found" means free; auth or network errors must stop the run.
  [[ "$out" == *"Could not resolve to a Repository"* ]] || die "$out"
}

# Reuse an existing org folder whatever its capitalisation.
resolve_dir() {
  local parent="$GIT_ROOT/$OWNER" found
  if [ -d "$GIT_ROOT" ]; then
    found="$(find "$GIT_ROOT" -mindepth 1 -maxdepth 1 -type d -iname "$OWNER" | head -n 1)"
    [ -n "$found" ] && parent="$found"
  fi
  DIR="$parent/$NAME"
}

check_local() {
  [ -e "$DIR" ] || return 0
  [ -d "$DIR" ] || die "$DIR exists and is not a folder"
  if [ -e "$DIR/.git" ]; then
    check_local_repo
  fi
  if [ -n "$(ls -A "$DIR")" ] && [ "$ADOPT" = no ]; then
    die "$DIR is not empty; re-run with --adopt to use it"
  fi
}

check_local_repo() {
  if git -C "$DIR" remote get-url origin >/dev/null 2>&1; then
    die "$DIR already has an origin remote"
  fi
  if ! git -C "$DIR" rev-parse -q --verify HEAD >/dev/null &&
    [ -n "$(git -C "$DIR" ls-files)" ]; then
    die "$DIR has staged files and no commits; commit or unstage them first"
  fi
}

prepare_local() {
  mkdir -p "$DIR"
  [ -e "$DIR/.git" ] || git -C "$DIR" init -q -b main
  # Never stages files: only what the user already committed gets pushed.
  git -C "$DIR" rev-parse -q --verify HEAD >/dev/null ||
    git -C "$DIR" commit -q --allow-empty -m "chore: initial commit"
}

remote_url() {
  if [ "$(gh config get git_protocol)" = ssh ]; then
    gh repo view "$OWNER/$NAME" --json sshUrl --jq .sshUrl
  else
    echo "$(gh repo view "$OWNER/$NAME" --json url --jq .url).git"
  fi
}

publish() {
  local url
  gh repo create "$OWNER/$NAME" "--$VISIBILITY" >/dev/null
  url="$(remote_url)"
  git -C "$DIR" remote add origin "$url"
  git -C "$DIR" push -q -u origin HEAD ||
    die "$OWNER/$NAME was created but the push failed; fix and run: git -C '$DIR' push -u origin HEAD"
}

main() {
  gh auth status >/dev/null 2>&1 || die "gh is not logged in; run: gh auth login"
  if [ "${1:-}" = --list-owners ]; then
    list_owners
    return
  fi
  parse_args "$@"
  validate_names
  check_remote_free
  resolve_dir
  check_local
  prepare_local
  publish
  echo "repo: $OWNER/$NAME"
  echo "visibility: $(gh repo view "$OWNER/$NAME" --json visibility --jq .visibility)"
  echo "path: $DIR"
  echo "origin: $(git -C "$DIR" remote get-url origin)"
}

main "$@"

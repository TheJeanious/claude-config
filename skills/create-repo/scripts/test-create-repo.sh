#!/usr/bin/env bash
# Tests for create-repo.sh: fake gh + local bare remote, nothing touches GitHub.
set -uo pipefail

SCRIPT="$(cd "$(dirname "$0")" && pwd)/create-repo.sh"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
FAILS=0

mkdir -p "$TMP/bin" "$TMP/remotes"
cat > "$TMP/bin/gh" <<'FAKE'
#!/usr/bin/env bash
bare() { echo "$FAKE_REMOTES/${1/\//_}.git"; }
case "$1 $2" in
  "auth status") exit 0 ;;
  "config get") echo https ;;
  "api user") echo me ;;
  "api user/orgs") echo acme ;;
  "repo view")
    [ -d "$(bare "$3")" ] || { echo "Could not resolve to a Repository" >&2; exit 1; }
    case "$*" in
      *visibility*) cat "$(bare "$3")/visibility" ;;
      *) b="$(bare "$3")"; echo "${b%.git}" ;;
    esac ;;
  "repo create")
    git init -q --bare -b main "$(bare "$3")"
    case "$4" in --public) v=PUBLIC ;; *) v=PRIVATE ;; esac
    echo "$v" > "$(bare "$3")/visibility" ;;
esac
FAKE
chmod +x "$TMP/bin/gh"

export PATH="$TMP/bin:$PATH" FAKE_REMOTES="$TMP/remotes" GIT_ROOT="$TMP/git"
export GIT_AUTHOR_NAME=t GIT_AUTHOR_EMAIL=t@t.test
export GIT_COMMITTER_NAME=t GIT_COMMITTER_EMAIL=t@t.test

check() { # description, expected, actual
  if [ "$2" = "$3" ]; then echo "ok   $1"
  else echo "FAIL $1: expected '$2', got '$3'"; FAILS=$((FAILS + 1)); fi
}
run() { bash "$SCRIPT" "$@" >"$TMP/out" 2>&1; echo $?; }
vis() { cat "$TMP/remotes/$1.git/visibility" 2>/dev/null; }

check "lists owners" "me acme" "$(bash "$SCRIPT" --list-owners | tr '\n' ' ' | sed 's/ $//')"

check "creates repo" 0 "$(run acme one)"
check "private by default" PRIVATE "$(vis acme_one)"
check "local path is root/org/name" yes "$([ -d "$TMP/git/acme/one/.git" ] && echo yes)"
check "main pushed" "chore: initial commit" "$(git -C "$TMP/remotes/acme_one.git" log -1 --format=%s main)"

check "public only with flag" 0 "$(run acme two --public)"
check "public visibility" PUBLIC "$(vis acme_two)"

check "rejects existing GitHub repo" 1 "$(run acme one)"
check "rejects bad name" 1 "$(run acme 'bad name')"
check "rejects dot-dot name" 1 "$(run acme ..)"
check "rejects unknown flag" 1 "$(run acme three --nope)"

mkdir -p "$TMP/git/acme/full" && echo secret > "$TMP/git/acme/full/.env"
check "refuses non-empty folder" 1 "$(run acme full)"
check "no remote made on refusal" "" "$(vis acme_full)"
check "adopts with flag" 0 "$(run acme full --adopt)"
check "uncommitted files not pushed" "" "$(git -C "$TMP/remotes/acme_full.git" ls-tree -r --name-only main)"

git init -q -b main "$TMP/git/acme/staged" && echo x > "$TMP/git/acme/staged/a"
git -C "$TMP/git/acme/staged" add a
check "refuses staged files without commits" 1 "$(run acme staged --adopt)"

git init -q -b main "$TMP/git/acme/linked"
git -C "$TMP/git/acme/linked" remote add origin https://example.test/x.git
check "refuses folder with origin" 1 "$(run acme linked --adopt)"

echo "failures: $FAILS"
[ "$FAILS" -eq 0 ]

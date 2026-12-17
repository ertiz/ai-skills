#!/usr/bin/env bash
# Self-check for the registry and SKILL.md validators in lib/common.sh.
set -uo pipefail
. "$(dirname "${BASH_SOURCE[0]}")/lib/common.sh"

T="$(mktemp -d)"; trap 'rm -rf "$T"' EXIT
fails=0
expect() { # expect <pass|fail> <description> <command...>
  local want="$1" what="$2"; shift 2
  if "$@" >/dev/null 2>&1; then got=pass; else got=fail; fi
  [ "$got" = "$want" ] || { echo "NOT OK  $what (expected $want)"; fails=$((fails + 1)); }
}

skill() { mkdir -p "$T/$1"; printf '%s\n' "$2" > "$T/$1/SKILL.md"; }
skill good   $'---\nname: good\ndescription: >\n  Folded text\n  over two lines.\nlicense: MIT\n---\n# Body'
skill quoted $'---\nname: "quoted"\ndescription: \'One line\'\n---'
skill nodesc $'---\nname: nodesc\n---\ndescription: in the body does not count'
skill nofm   $'# No frontmatter\nname: nofm'
skill open   $'---\nname: open\ndescription: never closed'

expect pass "folded description"      check_skill_md "$T/good" good t
expect pass "quoted scalars"          check_skill_md "$T/quoted" quoted t
expect fail "name differs from id"    check_skill_md "$T/good" other t
expect fail "missing description"     check_skill_md "$T/nodesc" nodesc t
expect fail "no frontmatter"          check_skill_md "$T/nofm" nofm t
expect fail "unclosed frontmatter"    check_skill_md "$T/open" open t
expect fail "missing SKILL.md"        check_skill_md "$T" x t
[ "$(frontmatter_field "$T/good/SKILL.md" description)" = "Folded text over two lines." ] \
  || { echo "NOT OK  folded description value"; fails=$((fails + 1)); }

REGISTRY="$T/r.json"
entry='{"id":"a","name":"A","description":"d","source":"https://gitlab.com/x/a.git","branch":"main","source_path":".","destination":"skills/a","enabled":true}'
reg() { echo "{\"skills\":[$1]}" > "$REGISTRY"; }
reg "$entry";                                                   expect pass "valid entry" check_registry
reg "$entry,$entry";                                            expect fail "duplicate id" check_registry
reg "$(echo "$entry" | jq -c '.destination = "skills/../.github"')"; expect fail "destination escapes skills/" check_registry
reg "$(echo "$entry" | jq -c '.destination = "."')";            expect fail "destination is repo root" check_registry
reg "$(echo "$entry" | jq -c '.source_path = "../x"')";         expect fail "source_path with .." check_registry
reg "$(echo "$entry" | jq -c '.source = "https://u:tok@gitlab.com/x/a.git"')"; expect fail "credentials in source" check_registry
reg "$(echo "$entry" | jq -c '.branch = "--upload-pack=x"')";   expect fail "branch looks like an option" check_registry
reg "$(echo "$entry" | jq -c 'del(.enabled)')";                 expect fail "missing enabled" check_registry
echo 'not json' > "$REGISTRY";                                  expect fail "invalid JSON" check_registry

[ $fails -eq 0 ] && echo "All validator checks passed." || exit 1

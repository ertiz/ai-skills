#!/usr/bin/env bash
# Validate the registry and every enabled skill as it sits in this repository.
set -euo pipefail
. "$(dirname "${BASH_SOURCE[0]}")/lib/common.sh"

need jq
check_registry || exit 1

rc=0
find_forbidden=()
for pattern in "${FORBIDDEN[@]}"; do find_forbidden+=(-o -name "$pattern"); done

for id in $(enabled_ids); do
  dir="$ROOT/$(field "$id" destination)"
  if [ ! -d "$dir" ]; then
    err "$id: $(field "$id" destination) is missing; run scripts/sync-skills.sh $id"; rc=1; continue
  fi
  check_skill_md "$dir" "$id" "$id" || rc=1
  bad="$(find "$dir" \( -false "${find_forbidden[@]}" \) -print)"
  if [ -n "$bad" ]; then
    err "$id: files that must not be published:"; echo "$bad" >&2; rc=1
  fi
  [ $rc -ne 0 ] || echo "OK      $id"
done

# skills/ holds only what the registry describes.
for dir in "$ROOT"/skills/*/; do
  [ -d "$dir" ] || continue
  name="$(basename "$dir")"
  [ -n "$(field "$name" destination)" ] || { err "skills/$name is not in the registry"; rc=1; }
done

exit $rc

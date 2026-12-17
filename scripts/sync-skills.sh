#!/usr/bin/env bash
# Sync enabled skills from their GitLab repositories into this repository.
# Usage: scripts/sync-skills.sh [skill-id ...]     (default: every enabled skill)
set -euo pipefail
. "$(dirname "${BASH_SOURCE[0]}")/lib/common.sh"

need git jq rsync
check_registry || exit 1

WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT

sync_one() {
  local id="$1" source branch source_path destination clone src sha pattern
  local -a excludes=()
  source="$(field "$id" source)"; branch="$(field "$id" branch)"
  source_path="$(field "$id" source_path)"; destination="$(field "$id" destination)"
  [ -n "$source" ] || { err "$id: not in the registry"; return 1; }
  [ "$(field "$id" enabled)" = true ] || { err "$id: disabled in the registry"; return 1; }

  clone="$WORK/$id"
  if ! GIT_TERMINAL_PROMPT=0 git clone --quiet --depth 1 --branch "$branch" -- "$source" "$clone" 2>"$WORK/git.err"; then
    err "$id: cannot clone $source at branch '$branch' (missing repository, branch, or access): $(tail -n 1 "$WORK/git.err")"
    return 1
  fi

  src="$clone/$source_path"
  [ -d "$src" ] || { err "$id: source_path '$source_path' does not exist in $source@$branch"; return 1; }
  # A symlinked source_path could point outside the clone and publish local files.
  case "$(cd "$src" && pwd -P)/" in
    "$(cd "$clone" && pwd -P)/"*) ;;
    *) err "$id: source_path '$source_path' resolves outside the repository"; return 1 ;;
  esac
  check_skill_md "$src" "$id" "$id (source)" || return 1

  for pattern in "${FORBIDDEN[@]}"; do excludes+=(--exclude="$pattern"); done
  while IFS= read -r pattern; do
    [ -n "$pattern" ] && excludes+=(--exclude="$pattern")
  done < <(jq -r --arg id "$id" '.skills[] | select(.id == $id) | .exclude // [] | .[]' "$REGISTRY")

  sha="$(git -C "$clone" rev-parse --short HEAD)"
  mkdir -p "$ROOT/$destination"
  rsync -a --delete --delete-excluded "${excludes[@]}" "$src/" "$ROOT/$destination/"
  echo "OK      $id  $branch@$sha  ->  $destination"
}

ids="$*"
[ -n "$ids" ] || ids="$(enabled_ids)"
[ -n "$ids" ] || { echo "No enabled skills in the registry."; exit 0; }

failed=""
for id in $ids; do
  sync_one "$id" || { failed="$failed $id"; echo "FAILED  $id"; }
done

if [ -n "$failed" ]; then
  err "sync failed for:$failed (their destinations were left untouched)"
  exit 1
fi

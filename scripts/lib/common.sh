#!/usr/bin/env bash
# Shared by sync-skills.sh, validate-skills.sh and test.sh.

ROOT="${SKILLS_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)}"
REGISTRY="${SKILLS_REGISTRY:-$ROOT/skills-registry.json}"

# Never copied from a source repository, and rejected if found in skills/.
# .env.* also drops .env.example on purpose: strict beats leaking a real one.
FORBIDDEN=(.git .gitlab .github .gitlab-ci.yml .env '.env.*' .netrc .npmrc '*.pem' '*.key'
  .DS_Store __pycache__ '*.pyc' node_modules .venv .claude .idea .vscode)

err() { echo "ERROR: $*" >&2; }

need() {
  local tool
  for tool in "$@"; do
    command -v "$tool" >/dev/null 2>&1 || { err "required tool not found: $tool"; exit 2; }
  done
}

# field <id> <key>: one registry value of one skill.
field() {
  jq -r --arg id "$1" --arg k "$2" '.skills[] | select(.id == $id) | .[$k] // empty' "$REGISTRY"
}

enabled_ids() { jq -r '.skills[] | select(.enabled) | .id' "$REGISTRY"; }

# The registry decides which directory rsync --delete runs on, so it is validated strictly.
check_registry() {
  local problems
  [ -f "$REGISTRY" ] || { err "registry not found: $REGISTRY"; return 1; }
  problems="$(jq -r '
    def str($v): ($v | type) == "string" and $v != "";
    def segs($v): $v | split("/") | any(. == "..");
    if (.skills | type) != "array" then "top-level \"skills\" must be an array" else
      (.skills | group_by(.id)[] | select(length > 1) | "duplicate id: \(.[0].id)"),
      (.skills[] | (.id // "<no id>" | tostring) as $id |
        (select((str(.id) and (.id | test("^[a-z0-9]+(-[a-z0-9]+)*$")) and (.id | length) <= 64) | not)
          | "\($id): id must be 1-64 chars of lowercase letters, digits and single hyphens"),
        (select(str(.name) | not) | "\($id): name is required"),
        (select(str(.description) | not) | "\($id): description is required"),
        (select((str(.source) and (.source | test("^https://[^@[:space:]]+$"))) | not)
          | "\($id): source must be an https:// URL without embedded credentials"),
        (select((str(.branch) and (.branch | test("^[A-Za-z0-9_][A-Za-z0-9._/-]*$"))) | not)
          | "\($id): branch is required (letters, digits, . _ / -)"),
        (select((str(.source_path) and (.source_path | startswith("/") | not) and (segs(.source_path) | not)) | not)
          | "\($id): source_path must be relative to the repository root (\".\" for the root), without \"..\""),
        (select(.destination != "skills/\($id)") | "\($id): destination must be \"skills/\($id)\""),
        (select((.enabled | type) != "boolean") | "\($id): enabled must be true or false"),
        (select(has("category") and (str(.category) | not)) | "\($id): category must be a non-empty string"),
        (select(has("exclude") and ((.exclude | type) != "array" or (.exclude | all(type == "string" and . != "") | not)))
          | "\($id): exclude must be an array of non-empty strings"))
    end' "$REGISTRY" 2>&1)" || { err "registry is not valid JSON: $problems"; return 1; }
  [ -z "$problems" ] && return 0
  while IFS= read -r line; do err "registry: $line"; done <<<"$problems"
  return 1
}

# frontmatter_field <SKILL.md> <key>: a top-level scalar, with folded/multi-line values joined.
# shortcut: not a YAML parser, reads only top-level "key: scalar"; upgrade if skills need nested metadata validated.
frontmatter_field() {
  awk -v k="$2" '
    NR == 1 { if ($0 !~ /^---[ \t]*$/) exit; next }
    /^---[ \t]*$/ { exit }
    found && /^[ \t]+[^ \t]/ { sub(/^[ \t]+/, ""); v = v (v == "" ? "" : " ") $0; next }
    found && /^[ \t]*$/ { next }
    found { exit }
    index($0, k ":") == 1 {
      v = substr($0, length(k) + 2); gsub(/^[ \t]+|[ \t]+$/, "", v)
      if (v ~ /^[>|][+-]?$/) v = ""
      found = 1
    }
    END { gsub(/^["\047]|["\047]$/, "", v); print v }' "$1"
}

# check_skill_md <skill-dir> <expected-name> <label>
check_skill_md() {
  local file="$1/SKILL.md" name desc rc=0
  [ -f "$file" ] || { err "$3: SKILL.md not found"; return 1; }
  awk 'NR == 1 { if ($0 !~ /^---[ \t]*$/) exit 1; next } /^---[ \t]*$/ { ok = 1; exit } END { exit !ok }' "$file" \
    || { err "$3: SKILL.md has no YAML frontmatter block (--- ... ---)"; return 1; }
  name="$(frontmatter_field "$file" name)"
  desc="$(frontmatter_field "$file" description)"
  [ -n "$name" ] || { err "$3: SKILL.md frontmatter has no name"; rc=1; }
  # The Agent Skills spec requires name == directory name; here that is the registry id.
  [ -z "$name" ] || [ "$name" = "$2" ] || { err "$3: SKILL.md name '$name' must equal the skill id '$2'"; rc=1; }
  [ -n "$desc" ] || { err "$3: SKILL.md frontmatter has no description"; rc=1; }
  [ "${#desc}" -le 1024 ] || { err "$3: SKILL.md description is ${#desc} chars (max 1024)"; rc=1; }
  return $rc
}

#!/usr/bin/env bash
set -euo pipefail

SKILL_NAME="gitlab-engineering-operations"
SOURCE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SOURCE_FILE="${SOURCE_DIR}/SKILL.md"
MODE="global"
PROJECT_DIR=""
UNINSTALL=0
WINDOWS=0
case "$(uname -s)" in MINGW*|MSYS*|CYGWIN*) WINDOWS=1 ;; esac

usage() {
  cat <<'EOF'
GitLab Engineering Operations skill installer

Usage:
  ./install.sh [--global]
  ./install.sh --project /absolute/path/to/project
  ./install.sh --uninstall [--global | --project /absolute/path/to/project]
  ./install.sh --help

Modes:
  --global             Install for the current user (default).
  --project PATH       Install in one project for supported coding agents.

The skill is linked to this repository. Keep this checkout in a stable location.
Command files under commands/ are linked into the target's .claude/commands/; links to
command files that no longer exist are removed. The mode used is recorded in
.geolab-install (in this checkout) so /geolab:update can rerun it. --uninstall removes
only links that point into this checkout.
No glab authentication or GitLab project settings are changed.
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --global)
      MODE="global"
      shift
      ;;
    --project)
      [[ $# -ge 2 ]] || { echo "ERROR: --project requires a path." >&2; exit 2; }
      MODE="project"
      PROJECT_DIR="$2"
      shift 2
      ;;
    --uninstall)
      UNINSTALL=1
      shift
      ;;
    --help|-h)
      usage
      exit 0
      ;;
    *)
      echo "ERROR: Unknown argument: $1" >&2
      usage >&2
      exit 2
      ;;
  esac
done

if [[ ! -f "${SOURCE_FILE}" ]]; then
  echo "ERROR: SKILL.md not found at ${SOURCE_FILE}" >&2
  exit 1
fi

link_skill() {
  local target="$1"
  local source="$2"
  mkdir -p "$(dirname "$target")"

  if [[ -e "$target" && ! -L "$target" ]]; then
    # Without symlink support, Git Bash copies; a copy of this skill is refreshed, anything else kept.
    if [[ "$WINDOWS" == 1 && -f "$target/SKILL.md" ]] && grep -q "^name: ${SKILL_NAME}$" "$target/SKILL.md"; then
      rm -rf "$target" && cp -R "$source" "$target"
      echo "COPY: $target refreshed (no symlink support; set MSYS=winsymlinks:nativestrict to link)"
      return 0
    fi
    echo "SKIP: $target exists and is not a symlink. No files were overwritten."
    return 0
  fi

  if [[ -L "$target" ]]; then
    local current
    current="$(readlink "$target" || true)"
    if [[ "$current" == "$source" ]]; then
      echo "OK:   $target already points to this skill."
      return 0
    fi
  fi

  ln -sfn "$source" "$target"
  echo "LINK: $target -> $source"
}

link_command() {
  local cmd_file="$1"
  local cmd_name
  # Files are stored colon-free (Windows cannot check out ':'); the link takes
  # the slash-command name from the frontmatter, e.g. geolab:flow:show.
  cmd_name="$(sed -n 's/^name:[[:space:]]*//p' "$cmd_file" | head -n 1 | tr -d '\r')"
  [[ -n "$cmd_name" ]] || cmd_name="$(basename "$cmd_file" .md)"
  case "$(uname -s)" in MINGW*|MSYS*|CYGWIN*) cmd_name="${cmd_name//:/-}" ;; esac
  local target="$2/${cmd_name}.md"

  mkdir -p "$2"

  if [[ -e "$target" && ! -L "$target" ]]; then
    if [[ "$WINDOWS" == 1 ]] && grep -q "^name: geolab" "$target"; then
      cp "$cmd_file" "$target"
      echo "COPY: $target refreshed"
      return 0
    fi
    echo "SKIP: $target exists and is not a symlink. No files were overwritten."
    return 0
  fi

  if [[ -L "$target" ]]; then
    local current
    current="$(readlink "$target" || true)"
    if [[ "$current" == "$cmd_file" ]]; then
      echo "OK:   $target already points to $cmd_file."
      return 0
    fi
  fi

  ln -sfn "$cmd_file" "$target"
  echo "LINK: $target -> $cmd_file"
}

# Links into this checkout's commands/ whose file is gone (renamed or removed command).
prune_commands() {
  local dir="$1" link dest
  [[ -d "$dir" ]] || return 0
  for link in "$dir"/geolab*.md; do
    [[ -L "$link" ]] || continue
    dest="$(readlink "$link" || true)"
    if [[ "$dest" == "${SOURCE_DIR}/commands/"* && ! -e "$dest" ]]; then
      rm "$link" && echo "DROP: $link (command no longer exists)"
    fi
  done
}

# Remove only symlinks that point into this checkout.
unlink_into_source() {
  local path="$1" dest
  [[ -L "$path" ]] || return 0
  dest="$(readlink "$path" || true)"
  if [[ "$dest" == "$SOURCE_DIR" || "$dest" == "${SOURCE_DIR}/"* ]]; then
    rm "$path" && echo "UNLINK: $path"
  fi
}

skill_targets() {
  local base="$1"
  if [[ "$MODE" == "global" ]]; then
    echo "${base}/.agents/skills/${SKILL_NAME}" "${base}/.claude/skills/${SKILL_NAME}" \
      "${base}/.config/opencode/skills/${SKILL_NAME}" "${base}/.gemini/skills/${SKILL_NAME}"
  else
    echo "${base}/.agents/skills/${SKILL_NAME}" "${base}/.claude/skills/${SKILL_NAME}" \
      "${base}/.opencode/skills/${SKILL_NAME}" "${base}/.gemini/skills/${SKILL_NAME}"
  fi
}

if [[ "$UNINSTALL" == 1 ]]; then
  base="$HOME"
  if [[ "$MODE" == "project" ]]; then
    [[ -d "$PROJECT_DIR" ]] || { echo "ERROR: project directory does not exist: $PROJECT_DIR" >&2; exit 2; }
    base="$(cd "$PROJECT_DIR" && pwd)"
  fi
  for t in $(skill_targets "$base"); do unlink_into_source "$t"; done
  for l in "${base}/.claude/commands"/geolab*.md; do unlink_into_source "$l"; done
  echo "Uninstalled (${MODE}). Other files were left alone; project .geolab/ folders are untouched."
  exit 0
fi

link_commands() {
  local commands_dir="$1"
  if [[ ! -d "${SOURCE_DIR}/commands" ]]; then
    return 0
  fi
  prune_commands "$commands_dir"
  for cmd_file in "${SOURCE_DIR}/commands"/*; do
    [[ -f "$cmd_file" ]] || continue
    link_command "$cmd_file" "$commands_dir"
  done
}

if [[ "$MODE" == "global" ]]; then
  # Codex shared/global skills directory.
  link_skill "${HOME}/.agents/skills/${SKILL_NAME}" "${SOURCE_DIR}"

  # Claude Code personal skills directory.
  link_skill "${HOME}/.claude/skills/${SKILL_NAME}" "${SOURCE_DIR}"

  # OpenCode global skills directory.
  link_skill "${HOME}/.config/opencode/skills/${SKILL_NAME}" "${SOURCE_DIR}"

  # Gemini CLI global skills directory.
  link_skill "${HOME}/.gemini/skills/${SKILL_NAME}" "${SOURCE_DIR}"

  # Claude Code command files (global).
  link_commands "${HOME}/.claude/commands"

  echo
  echo "Global installation finished."
  echo "The skill remains linked to: ${SOURCE_DIR}"
else
  if [[ -z "$PROJECT_DIR" ]]; then
    echo "ERROR: project path is required." >&2
    exit 2
  fi

  PROJECT_DIR="$(cd "$PROJECT_DIR" 2>/dev/null && pwd)" || {
    echo "ERROR: project directory does not exist: $PROJECT_DIR" >&2
    exit 1
  }

  # Project-scoped skill discovery locations.
  link_skill "${PROJECT_DIR}/.agents/skills/${SKILL_NAME}" "${SOURCE_DIR}"
  link_skill "${PROJECT_DIR}/.claude/skills/${SKILL_NAME}" "${SOURCE_DIR}"
  link_skill "${PROJECT_DIR}/.opencode/skills/${SKILL_NAME}" "${SOURCE_DIR}"
  link_skill "${PROJECT_DIR}/.gemini/skills/${SKILL_NAME}" "${SOURCE_DIR}"

  # Claude Code command files (project-scoped).
  link_commands "${PROJECT_DIR}/.claude/commands"

  echo
  echo "Project-local installation finished for: ${PROJECT_DIR}"
  echo "The skill remains linked to: ${SOURCE_DIR}"
fi

# /geolab:update reruns the installer in the mode recorded here.
if [[ "$MODE" == "project" ]]; then
  printf 'mode: project\nproject: %s\n' "$PROJECT_DIR" > "${SOURCE_DIR}/.geolab-install"
else
  printf 'mode: global\n' > "${SOURCE_DIR}/.geolab-install"
fi

# Optional, offered once: pick a Git workflow strategy. Never selects one by itself.
offer_workflow() {
  local flow="${SOURCE_DIR}/scripts/geolab-flow.py"
  local marker="${XDG_CONFIG_HOME:-${HOME}/.config}/geolab/.flow-offered"
  local scope=(--global)
  [[ "$MODE" == "project" ]] && scope=(--project --project-dir "$PROJECT_DIR")

  command -v python3 >/dev/null 2>&1 || return 0
  # Already configured for this scope, or already offered: stay quiet.
  if [[ "$MODE" == "project" ]]; then
    [[ -e "${PROJECT_DIR}/.geolab/flow.md" ]] && return 0
  else
    [[ -e "${XDG_CONFIG_HOME:-${HOME}/.config}/geolab/flow.md" || -e "$marker" ]] && return 0
  fi

  echo
  if [[ ! -t 0 || ! -t 1 ]]; then
    echo "Optional: no Git workflow strategy is selected. Choose one later with /geolab:flow."
    return 0
  fi

  mkdir -p "$(dirname "$marker")" && : > "$marker"
  local answer id
  read -r -p "Optional: choose a Git workflow strategy now? Skipping is fine. [y/N] " answer
  [[ "$answer" =~ ^[Yy] ]] || { echo "Skipped. Choose later with /geolab:flow."; return 0; }
  python3 "$flow" list
  read -r -p "Strategy ID (empty to skip): " id
  [[ -n "$id" ]] || { echo "Skipped. Choose later with /geolab:flow."; return 0; }
  python3 "$flow" set "$id" "${scope[@]}" || return 0
  read -r -p "Write this configuration? [y/N] " answer
  [[ "$answer" =~ ^[Yy] ]] || { echo "Nothing written."; return 0; }
  python3 "$flow" set "$id" "${scope[@]}" --write || true
}
offer_workflow

echo
echo "Verify that your coding agent discovers '${SKILL_NAME}'."
echo "Restart/reload the agent if its skill list is cached."
echo "This installer does not install glab, change authentication, or alter GitLab settings."

---
name: geolab:flow
description: Configure and inspect the active Git workflow strategy for geolab
---

# /geolab:flow — Git workflow strategy

Configure, inspect, and validate the optional Git workflow strategy used by geolab. A workflow is **never selected by default**.

## Commands

| Command | Purpose |
|---------|---------|
| `/geolab:flow` | Show active workflow, available strategies, scope, and status |
| `/geolab:flow list` | List all 10 strategy IDs and names from the catalog |
| `/geolab:flow show <strategy-id>` | Show strategy details and open the strategy's HTML diagram in the user's browser |
| `/geolab:flow set <strategy-id> --global` | Configure the user's global workflow |
| `/geolab:flow set <strategy-id> --project` | Configure the current repository's workflow |
| `/geolab:flow unset --global` | Remove the global workflow selection (confirmation required) |
| `/geolab:flow unset --project` | Remove the project workflow selection (confirmation required) |
| `/geolab:flow detect` | Inspect repository evidence and report the likely model; does not activate it |
| `/geolab:flow validate` | Compare repository conventions and branch state against the configured strategy; reports drift without auto-migrating |

## Strategy IDs

`git-flow`, `github-flow`, `gitlab-flow`, `trunk-based`, `feature-branch`, `forking`, `oneflow`, `release-flow`, `environment-branching`, `scaled-trunk-based`.

## Configuration precedence

1. Explicit user instruction for the current task.
2. Project-local geolab workflow configuration (`<project>/.geolab/flow.md`).
3. Global geolab workflow configuration (`~/.config/geolab/flow.md`).
4. Repository-native instructions and observed conventions.
5. No selected workflow: operate conservatively, follow repo rules, and ask before workflow-specific choices.

## Boundaries

Selecting a workflow never automatically renames branches, rewrites history, changes GitLab protections, force-pushes, or deploys software. Destructive operations require explicit user authorization.

## Files

- Global config: `~/.config/geolab/flow.md`
- Project config: `<project>/.geolab/flow.md`
- Catalog: `<skill>/catalog/workflow-strategies.json` (single source for strategy content)
- Diagrams: `<skill>/catalog/diagrams/<diagram_file>` — use the strategy's `diagram_file` field; it does not always equal the ID

These paths are agent-neutral: Claude Code, Codex, OpenCode, and Gemini CLI all read the same files. If a legacy `.claude/flow/geolab-project.md` or `~/.claude/flow/geolab-global.md` exists and the new path does not, read it and offer to move it.

## Script

`python3 <skill-dir>/scripts/geolab-flow.py` does the file work for `list`, `show`, `status` (bare `/geolab:flow`), `set`, `unset`, and `validate-catalog`. It never touches git or GitLab.

- For `show`, run `show <strategy-id> --open`: it prints the details and opens the HTML diagram in the default browser. Still summarize the details in your reply and give the diagram path. If no browser can be opened (headless or SSH session), the script says so; then give only the path.
- `set` and `unset` only print a preview. Show the preview to the user, get confirmation, then repeat the command with `--write`.
- `set` refuses to replace an existing configuration; after the user confirms the replacement, add `--force`.
- After `set`, fill in the generated `## Repository adaptation` section with the repository's real branch names, protected branches, and merge method.
- `detect` and `validate` have no script: they are read-only judgement. Inspect branches (`git branch -a`), CI configuration, `CONTRIBUTING`, protected branches, and recent merge history; report the likely model (`detect`) or the drift from the configured strategy (`validate`). Change nothing.
- A hand-written configuration (any Markdown without a catalog `id:`) is valid and is reported as `custom`.

## How `set` writes the configuration

There are no per-strategy template files; the catalog is the single source. The generated file has YAML frontmatter (`id`, `name`, `category`, `scope`, `source`, `catalog_version`) followed by `Working principles`, `Flow`, `Watch out`, `Repository adaptation`, `Scope`, and `Boundaries` sections. A catalog upgrade never rewrites an existing configuration; `catalog_version` shows which catalog generated it.

After `set --write`, the script prints `releases built in: yes|no`. **yes:** tell the user release management is now on (unless `.geolab/release.md` says off; then ask whether to turn it back on). **no:** ask whether the project wants releases anyway and record the answer with `geolab-settings.py release on|off --write` (SKILL.md section 12 "Releases and the workflow").

Reject any `<strategy-id>` that is not in the catalog. This repository's own `.geolab/flow.md` is a hand-written configuration for `git-flow`, which is equally valid.

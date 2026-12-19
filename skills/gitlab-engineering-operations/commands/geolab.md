---
name: geolab
description: GitLab Engineering Operations — main entry point for all /geolab:* commands
---

# /geolab — GitLab Engineering Operations

> **Load the skill first.** This file summarizes one operation. The rules, including automatic work-item management (section 3.9), live in the `gitlab-engineering-operations` skill. Before acting, load it (Claude Code: the Skill tool with `gitlab-engineering-operations`; any other agent: read `SKILL.md` in the skill directory) and read the project state with `python3 <skill-dir>/scripts/geolab-workitems.py status`.

Main entry point. All GitLab operation commands are listed here.

## Subcommands

| Command | Purpose |
|---------|---------|
| `/geolab:discover` | Discovers repository, GitLab server, project, branch, and `glab` status |
| `/geolab:labels` | Inspects existing labels and proposes missing taxonomy labels; creates them on approval |
| `/geolab:pipeline` | Watches CI pipelines to terminal status; triages errors |
| `/geolab:mr` | Manages merge requests and links them to work items |
| `/geolab:flow` | Configures, inspects, and validates the optional Git workflow strategy (10 strategies; none selected by default) |
| `/geolab:flow:show` | Shows one strategy's details and opens its HTML diagram in the browser (shortcut for `/geolab:flow show`) |
| `/geolab:workitems` | Shows work-item management status and reconciles this session's work against GitLab work items |
| `/geolab:workitems:list` | Lists work items, read-only; `--filter=bugs`, `mine`, `blocked`, `label=...`, `milestone=...` |
| `/geolab:workitems:on` | Turns automatic work-item management on (the default where `.geolab/` exists) |
| `/geolab:workitems:off` | Turns automatic work-item management off for this project |
| `/geolab:wiki` | Drafts, previews, and publishes the project's wiki pages after releases and milestones (publishing requires approval) |
| `/geolab:wiki:on` | Turns wiki management on for this project |
| `/geolab:wiki:off` | Turns wiki management off for this project |
| `/geolab:release` | Controls the release lifecycle (tag/release creation requires approval); `on`/`off` sets release management, which by default follows the workflow |
| `/geolab:automerge` | Turns automerge into the integration branch on or off (off by default); never merges into the default branch |
| `/geolab:update` | Updates the skill from its own repository and refreshes agent connections |
| `/geolab:init` | Analyzes the project, presents description/topics/label suggestions; after approval applies repo fixes and starts the automated workflow |

## Operating principles

1. **Discovery-first:** The project environment is discovered before every action.
2. **Work-item-first:** Every meaningful task has a corresponding GitLab work item; duplicates are not created.
3. **Pipeline monitoring:** Pipelines started by the agent are watched until terminal status.
4. **Automated workflow:** After `init`, pipeline monitoring, MR creation, and work item advancement proceed without asking the user.
5. **Approval required:** Deletion, force-push, tag/release creation, publishing to the wiki, push to protected branches, and production deploy always require explicit user approval. Automerge on authorizes merges into the integration branch only.

For more details, see `USAGE.md`.

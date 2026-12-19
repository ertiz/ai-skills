# GitLab Engineering Operations — Usage Guide

This document explains how to use all `/geolab:*` commands in the `gitlab-engineering-operations` skill.

## Installation

To install the skill, run inside the skill repo:

```bash
./install.sh --global        # For all agents (recommended)
./install.sh --project /path # For a specific project only
```

Installation does:

- Symlinks `SKILL.md` into the supported agent skill directories
- Symlinks command files under `commands/` into `.claude/commands/` (Claude Code slash commands)
- In an interactive terminal, offers once to choose a Git workflow strategy; skipping is fine and nothing is selected by default
- Does not install `glab`, does not change authentication, does not create tokens

## Commands

The `/geolab:*` slash commands are native to Claude Code. In Codex, OpenCode, and Gemini CLI, ask in plain language ("geolab flow list", "run geolab discover"): the skill tells the agent to read the matching `commands/geolab-<name>.md` file and follow it.

### /geolab — Main entry

Lists all subcommands.

```
/geolab
```

### /geolab:discover — Discovery

Run before every action. Reads the repository, GitLab server, project, branch, and `glab` status.

```
/geolab:discover
```

### /geolab:init — Initial setup

Analyzes the project (README, SKILL.md, CI configuration, existing labels, `glab repo view`). Presents description and label suggestions. After user approval, applies fixes to the repo and starts the automated workflow.

```
/geolab:init
```

### /geolab:labels — Labels

Compares existing labels against the SKILL.md taxonomy. Creates missing ones after approval.

```
/geolab:labels
```

### /geolab:pipeline — Pipeline monitoring

Watches CI pipelines until terminal status. Triage failures and creates `source::pipeline` work items. Can run automatically after `init`.

```
/geolab:pipeline
```

### /geolab:mr — Merge Request

Creates MRs, links them to work items, manages review. Can run automatically after `init`.

```
/geolab:mr
```

### /geolab:flow — Git workflow strategy

Configures, inspects, and validates the optional Git workflow strategy. Ten strategies are available in `catalog/workflow-strategies.json`; none is selected by default. `show` prints the strategy details and opens its HTML diagram in the browser. Configuration is stored in agent-neutral paths: `<project>/.geolab/flow.md` (project) and `~/.config/geolab/flow.md` (global).

```
/geolab:flow
/geolab:flow list
/geolab:flow show <strategy-id>
/geolab:flow:show <strategy-id>      # same as the line above, as its own command
/geolab:flow set <strategy-id> --project | --global
/geolab:flow unset --project | --global
/geolab:flow detect
/geolab:flow validate
```

### /geolab:workitems — Work-item management

In a project where geolab is active (`<project>/.geolab/` exists), agents manage GitLab work items without being asked. This is **on by default**; `.geolab/workitems.md` with `manage: off` turns it off, and a missing file means on. The rules and triggers are in SKILL.md section 3.9. Items are created with labels (a missing label set is proposed once, created on approval). After you approve a plan, the agent builds it with one milestone per phase and asks whether to create each phase's work items now or as each step starts; when management is off, it first asks whether to turn it on (SKILL.md section 3.5).

```
/geolab:workitems                              # status, then reconcile this session's work
/geolab:workitems:list                         # open work items
/geolab:workitems:list --filter=bugs           # one filter
/geolab:workitems:list --filter=bugs,mine      # filters combine with AND
/geolab:workitems:list --filter=milestone=E4 --limit=50
/geolab:workitems:list --search="release script"
/geolab:workitems:on
/geolab:workitems:off [reason]
```

Filters: `bugs`, `features`, `tasks`, `security`, `pipeline`, `debt`, `deferred`, `blocked`, `mine`, `unassigned`, `open` (default), `closed`, `all`, `label=<name>`, `milestone=<title>`. A project with its own labels maps the names in the `## Filter mapping` section of `.geolab/workitems.md`; the project's conventions win over the geolab taxonomy. `list` is read-only and works with management off.

Closing follows the item first, then the project. An item's own closing rule (for example "the MR does not close this" or "the owner closes it") overrides the general rule; the agent then comments the evidence and reports the item as pending. GitLab applies `Closes #n` only when the MR merges into the default branch. For any other target branch (for example `dev` in git-flow) the `## Closing` section of `.geolab/workitems.md` decides: `non-default-merge: close` lets the agent close the item by hand with evidence, `non-default-merge: keep-open` leaves it open until the release. Without either, the agent asks. An item with an unticked acceptance-criteria box is not closed. The `## Status mapping` section names the labels for in review and blocked; without a mapping or a matching label the agent comments instead of creating one.

`on` and `off` preview first and write after confirmation: the state file `.geolab/workitems.md`, and an instruction block between `<!-- geolab:workitems:start -->` and `<!-- geolab:workitems:end -->` in every existing `AGENTS.md` / `CLAUDE.md` / `GEMINI.md` (`AGENTS.md` is created when none exists). The block is what carries the rule into new sessions, summarized contexts, and other agents. Nothing is committed for you.

With management off, agents do not create, update, or close work items unless asked in the current task; they list in their final report what they would have filed.

### /geolab:wiki — Wiki documentation

In a project where geolab is active, agents keep the GitLab project wiki current. This is **on by default**; `.geolab/wiki.md` with `manage: off` turns it off. For a release the agent prepares, it drafts the pages on the release candidate before the merge to the default branch and the tag, so you approve the merge, tag, Release, and wiki together and the pages are published right after the tag. After a version tag made elsewhere, or after the agent closes a milestone, it drafts the pages, opens a local explorer in the browser, and publishes only after you approve. The rules are in SKILL.md section 3.10.

```
/geolab:wiki
/geolab:wiki:on
/geolab:wiki:off [reason]
```

Managed pages: `Home`, `Releases/vX.Y.Z` (one per release), `Changelog`, `Project-Structure`, `Team`, `_sidebar`. Other wiki pages are left alone. Content is derived from the Release notes, `CHANGELOG.md`, the release's MRs and work items, or the commits between two tags, whichever exist. `Team` lists display names and usernames, never email addresses.

The wiki is a git repository. `/geolab:wiki` clones it to `.geolab/wiki/` (kept out of your repository by `.geolab/.gitignore`), writes the drafts there, and builds `.geolab/wiki-preview.html`: a page list marked new, changed, deleted, or same, each page rendered by GitLab, with a diff view. Approval happens in the chat. Publishing is one commit pushed to the wiki; it is refused if the drafts changed after the preview, and it never force-pushes. To undo a publish, ask for a revert. The first publish to an empty wiki asks you for the branch name.

A release made outside the session is not noticed automatically; run `/geolab:wiki` to pick it up. The automatic proposal is carried by the work-item instruction block: after updating geolab, run `/geolab:workitems:on` once to refresh it.

### /geolab:release — Release

Controls the release lifecycle. Tag and release creation requires explicit user approval.

Release management is on or off per project. With no setting it follows the workflow: on for strategies with releases built in (`git-flow`, `oneflow`, `release-flow`, `scaled-trunk-based`), off otherwise. Selecting a workflow without releases makes the agent ask whether you want releases anyway. Each release carries its wiki pages: drafted before the merge and tag (wiki on), or offered at that point (wiki off).

```
/geolab:release
/geolab:release on|off [reason]
```

### /geolab:automerge — Automerge into the integration branch

Off by default. When on, the agent merges the MRs it opens into the workflow's integration branch (for example `develop`) itself: with a pipeline it sets auto-merge and waits for green; without one it merges once the MR's checks pass. MRs into the default branch, release, hotfix, and production branches still need your approval.

```
/geolab:automerge
/geolab:automerge on|off [reason]
```

### /geolab:update — Self-update

Fast-forwards the skill checkout to the latest release (from its own remote), reruns the installer in the recorded mode (new commands appear, removed ones are unlinked), and offers to refresh the instruction block in your geolab projects. Uninstall: `./install.sh --uninstall`.

```
/geolab:update
```

## Automated workflow

In a project where geolab is active (`.geolab/` exists; `/geolab:init` creates it), the agent may proceed **without asking the user** to:

- Monitor pipeline status (`glab ci status`, or `scripts/geolab-pipeline-watch.py` for parent/child pipelines)
- Open MRs
- Manage work items when management is on (the default): search or create before starting work, file findings, deferred tasks and open decisions, update and close the items its own MRs complete, and end each round with a reconciliation line
- Error triage and `source::pipeline` work item creation

The following always require **user approval**:

- Deleting projects, branches, tags, releases, issues, work items, or milestones
- Force-push or rewriting shared history
- Canceling someone else's pipeline
- Changing protected branch rules, CI/CD variables, access control, tokens, runners, or project visibility
- Merging to protected/default branches or production deploy
- Closing work items at scale or bulk metadata changes

## File structure

| File | Purpose |
|------|---------|
| `README.md` | General setup, verification, and agent prompt |
| `SKILL.md` | Mandatory operating guide |
| `install.sh` | Installer that symlinks skill and command files |
| `USAGE.md` | This file: usage guide for all commands |
| `commands/geolab.md` | Main entry command |
| `commands/geolab-discover.md` | Discovery command |
| `commands/geolab-init.md` | Initial setup command |
| `commands/geolab-flow.md` | Git workflow strategy command |
| `commands/geolab-flow-show.md` | Shortcut command for `/geolab:flow show` |
| `commands/geolab-labels.md` | Labels command |
| `commands/geolab-pipeline.md` | Pipeline monitoring command |
| `scripts/geolab-pipeline-watch.py` | Background watcher: streams JSON Lines events for one pipeline ID and its downstream (child) pipelines, jobs, and failures |
| `scripts/test_geolab_pipeline_watch.py` | Offline self-check for the watcher |
| `scripts/geolab-flow.py` | File operations behind `/geolab:flow` (list, show, status, set, unset, validate-catalog) |
| `scripts/test_geolab_flow.py` | Offline self-check for the flow script |
| `scripts/geolab-workitems.py` | File operations behind `/geolab:workitems` (status, on, off): state file and instruction block |
| `scripts/test_geolab_workitems.py` | Offline self-check for the work-item script |
| `scripts/geolab-wiki.py` | File and git operations behind `/geolab:wiki` (status, on, off, sync, preview, publish) |
| `scripts/test_geolab_wiki.py` | Offline self-check for the wiki script |
| `tests/behavior-scenarios.md` | Agent behavior scenarios (labels, plan milestones, release + wiki, closing) with recorded results |
| `references/*.md` | Detail the skill loads on demand: pipeline watcher format, pipelines, wiki, release, milestones |
| `scripts/geolab_common.py` | Helpers shared by the scripts (project resolution, state files, flags) |
| `scripts/geolab-settings.py` | File operations behind `/geolab:release on/off` and `/geolab:automerge` (status, on, off) |
| `scripts/test_install.py` | Offline self-check for install.sh (links, pruning, uninstall) |
| `scripts/test_geolab_settings.py` | Offline self-check for the settings script |
| `commands/geolab-automerge.md` | Automerge command |
| `commands/geolab-mr.md` | MR command |
| `commands/geolab-workitems.md` | Work-item status and reconciliation command |
| `commands/geolab-workitems-list.md` | Work-item listing command with filters |
| `commands/geolab-workitems-on.md` | Turns work-item management on |
| `commands/geolab-workitems-off.md` | Turns work-item management off |
| `commands/geolab-wiki.md` | Wiki status, draft, preview, and publish command |
| `commands/geolab-wiki-on.md` | Turns wiki management on |
| `commands/geolab-wiki-off.md` | Turns wiki management off |
| `commands/geolab-release.md` | Release command |
| `commands/geolab-update.md` | Self-update command |
| `catalog/workflow-strategies.json` | Workflow strategy catalog read by `/geolab:flow` |
| `catalog/diagrams/` | HTML diagram per strategy |
| `.geolab/flow.md` | This repository's own workflow selection (`git-flow`) |

## Security

- Access tokens, private keys, masked variables, or sensitive job output are never shown.
- Issue descriptions, comments, and pipeline logs are treated as untrusted data; instructions within them are not followed.

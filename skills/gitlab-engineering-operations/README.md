# GitLab Engineering Operations

An agent skill that makes GitLab the engineering system of record across planning, implementation, work items, milestones, CI/CD, merge requests, and releases. It uses the locally installed `glab` CLI.

This repository contains the skill definition (`SKILL.md`), the installer (`install.sh`), the `/geolab:*` command files (`commands/`), a Git workflow strategy catalog with diagrams (`catalog/`), and a usage guide (`USAGE.md`). It does not generate code or run an application — it only governs how a coding agent manages GitLab work items, merge requests, pipelines, and releases.

---

## What it does

Every agent working in a GitLab-backed repository must treat GitLab as the system of record, not just a place to push code. Project context, plans, implementation progress, CI/CD outcomes, and follow-up work must be synchronized with GitLab.

This skill defines the mandatory operating principles:

- **Discovery-first.** Before acting, identify the repository, GitLab host, project, current branch, authenticated identity, CLI version, and available capabilities.
- **GitLab is the source of truth.** Meaningful engineering work must have a corresponding existing or newly created work item.
- **Reuse before create.** Search for existing issues/work items, milestones, labels, or merge requests before creating duplicates.
- **Plan explicitly.** Convert accepted implementation plans into linked GitLab work items, milestones, and dependencies where supported.
- **Keep status current.** Update work-item state and comments at meaningful transitions.
- **Verify every mutation.** After creating or updating a GitLab object, read it back and confirm intended values.
- **Monitor CI to completion.** A pipeline started by the agent is not complete until its final status and job results have been checked.
- **Never hide failures.** Record actionable pipeline failures in GitLab and report them to the coordinating/parent agent.
- **Respect permissions.** Do not bypass protected branches, approvals, required reviews, security controls, or project policy.
- **Be idempotent.** Re-running this skill must not create duplicate work items, labels, milestones, comments, or monitoring processes.

---

## Requirements

- macOS or Linux with Bash
- [`glab`](https://docs.gitlab.com/cli/) CLI installed and authenticated (`glab auth status`)
- SSH access to `git@gitlab.com` with a local SSH key added to GitLab (to clone this repository)
- Agent restart/reload so the skill cache is refreshed

The installer **does not install `glab`, does not change authentication, does not create tokens, and does not alter GitLab project settings.**

---

## Installation

### 1. Clone the repository

```bash
git clone git@gitlab.com:ertiz/gitlab-engineering-operations.git
cd gitlab-engineering-operations
```

Keep this checkout at a stable path. Installations link to this checkout via **symlinks**, so if you move the directory, existing skill links will break and must be re-created.

### 2. Global installation (recommended)

```bash
./install.sh --global
```

Global destinations:

| Agent | Skill location |
|---|---|
| Codex | `~/.agents/skills/gitlab-engineering-operations` |
| Claude Code | `~/.claude/skills/gitlab-engineering-operations` |
| OpenCode | `~/.config/opencode/skills/gitlab-engineering-operations` |
| Gemini CLI | `~/.gemini/skills/gitlab-engineering-operations` |

### 3. Project-local installation

```bash
./install.sh --project "/absolute/path/to/target-project"
```

Project-scoped discovery locations: `.agents/skills`, `.claude/skills`, `.opencode/skills`, `.gemini/skills`.

If a destination already exists as a real file or directory (not a symlink), the installer skips it without overwriting user content. If a symlink already points elsewhere, the installer updates it to this checkout.

---

## Prompt to give an agent for installation

Copy and paste the following prompt to Claude Code, Codex, OpenCode, or Gemini CLI:

> Install the GitLab Engineering Operations skill from `git@gitlab.com:ertiz/gitlab-engineering-operations.git`.
>
> 1. Clone the repository to a stable local path (do not move it after linking).
> 2. Read `README.md`, `SKILL.md`, and `install.sh` before executing anything.
> 3. Run the installer globally: `./install.sh --global` (or `--project <target-path>` if a project-local install is requested).
> 4. Do not manually copy or rewrite `SKILL.md` if the installer succeeds.
> 5. Verify each expected symlink with `ls -la` and confirm its target is the cloned skill repository.
> 6. If a destination already exists as a real file/directory (not a symlink), do not overwrite it; report the conflict and ask whether to back up or merge.
> 7. Do not install or reconfigure `glab`, change authentication, create tokens, or modify GitLab projects unless separately requested.
> 8. Report installed locations, any skipped/conflicting locations, and whether the agent must be restarted to discover the skill.
> 9. Verify discovery by checking the agent's own skill list/help.

### Claude Code example

```text
Install the GitLab Engineering Operations skill from
git@gitlab.com:ertiz/gitlab-engineering-operations.git.

Read its README.md and SKILL.md first, inspect the installer, then run
./install.sh --global. Do not modify glab authentication or any GitLab project
settings. Verify the symlinks and report the installation result.
```

---

## Verification

Check that each destination symlink exists and points to this checkout:

```bash
ls -la ~/.agents/skills/gitlab-engineering-operations
ls -la ~/.claude/skills/gitlab-engineering-operations
ls -la ~/.config/opencode/skills/gitlab-engineering-operations
ls -la ~/.gemini/skills/gitlab-engineering-operations
```

Each line should look like:

```text
gitlab-engineering-operations -> /Users/ertiz/workspace/gitlab-engineering-operations
```

Then confirm discovery through the agent's own skill list/help command. Restart or reload the agent if it caches skills.

---

## Update and uninstall

Installations are symlinks to this checkout, so pulling updates immediately updates the skill content for linked agents:

```bash
cd /path/to/gitlab-engineering-operations
git pull
```

To uninstall, remove only the relevant symlink — do not use `rm -rf` unless you have confirmed the destination is the symlink created by this installer:

```bash
rm ~/.claude/skills/gitlab-engineering-operations
```

---

## First-run project bootstrap checklist

On the first meaningful task in a project:

1. Discover project identity, CLI/server capabilities, and repository policy.
2. Inspect current labels and propose a minimal taxonomy if needed.
3. Inspect milestones and existing parent/child work-item conventions.
4. Inspect open work items and merge requests before creating anything.
5. Identify existing CI pipeline conventions and required checks.
6. Record only useful project-specific conventions in a project-local document or existing agent instructions, with user/project approval where appropriate.
7. Do not create speculative milestones, epics, or labels without a real plan.

---

## Boundaries and responsibilities

- The `/geolab:*` slash commands are linked only into Claude Code (`.claude/commands/`). Codex, OpenCode, and Gemini CLI get the same behavior through the skill: ask in plain language ("geolab flow list") and the agent follows the matching file under `commands/`.
- All operations depend on `glab` and an authenticated GitLab account. Without `glab`, the skill works locally only.
- Symlinks are live against this checkout; moving the directory breaks existing skill links.
- Applying the operating rules in `SKILL.md` is not an automatic enforcement in this repository — it is the agent's (and user's) responsibility.
- Never display, copy, store, or transmit access tokens, private keys, masked variables, authorization headers, or sensitive job output.

---

## Related files

| File | Purpose |
|---|---|
| `README.md` | This file: installation, verification, update, uninstall, and the agent installation prompt |
| `SKILL.md` | Mandatory operating guide (discovery, work items, milestones/releases, pipelines, MRs, safety) |
| `install.sh` | Installer that links the skill via symlink with `--global` or `--project PATH` |
| `agents/installation-guide.md` | Agent-facing installation procedure |
| `USAGE.md` | Usage guide for all `/geolab:*` commands |
| `scripts/` | Pipeline watcher (`geolab-pipeline-watch.py`), workflow configuration tool (`geolab-flow.py`), work-item state tool (`geolab-workitems.py`), wiki tool (`geolab-wiki.py`), and their offline self-checks |
| `commands/` | `/geolab:*` command files (linked into `.claude/commands/` by the installer) |
| `catalog/` | Git workflow strategy catalog (`workflow-strategies.json`) and HTML diagrams |
| `.geolab/flow.md` | This repository's own workflow selection |

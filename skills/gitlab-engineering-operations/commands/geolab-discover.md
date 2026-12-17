---
name: geolab:discover
description: Discover repository, GitLab host, project, branch, and glab status before acting
---

# /geolab:discover — Repository & environment discovery

> **Load the skill first.** This file summarizes one operation. The rules, including automatic work-item management (section 3.9), live in the `gitlab-engineering-operations` skill. Before acting, load it (Claude Code: the Skill tool with `gitlab-engineering-operations`; any other agent: read `SKILL.md` in the skill directory) and read the project state with `python3 <skill-dir>/scripts/geolab-workitems.py status`.

Must be run before every action. Mandatory operating principle #1: **Discover before acting.**

## What it does

- `glab --version` and `glab auth status` — CLI version and authentication
- `git rev-parse --show-toplevel` — repository root directory
- `git remote -v` — remote server
- `git branch --show-current` — current branch
- `glab repo view` — project ID, description, default branch
- Lists open MRs and recent pipelines

## Usage

```
/geolab:discover
```

## Output

Records the following information in the working context:

- GitLab host and project path/ID
- Current branch and default branch
- Authenticated user (visible identity only, no credentials)
- Uncommitted changes in the working tree
- Open MRs and recent pipelines
- Existing labels, milestones, iterations, and work-item types

## Notes

- If `glab` is missing or unauthenticated, it states a clear reason and continues with local-only operations.
- `glab work-items` may be experimental; existing subcommands are discovered via `--help`, not assumed.

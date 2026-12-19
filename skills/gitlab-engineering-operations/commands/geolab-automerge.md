---
name: geolab:automerge
description: Turn automerge into the integration branch on or off, or show it
argument-hint: "[on|off] [reason]"
---

# /geolab:automerge — Automerge into the integration branch

> **Load the skill first.** This file summarizes one operation. The rules, including automatic work-item management (section 3.9), live in the `gitlab-engineering-operations` skill. Before acting, load it (Claude Code: the Skill tool with `gitlab-engineering-operations`; any other agent: read `SKILL.md` in the skill directory) and read the project state with `python3 <skill-dir>/scripts/geolab-workitems.py status`.

With no argument: run `python3 <skill-dir>/scripts/geolab-settings.py status` and report the release and automerge settings.

With `on` or `off`:

1. Run `python3 <skill-dir>/scripts/geolab-settings.py automerge on|off --reason "<reason>"`. It previews `.geolab/automerge.md`.
2. Show the preview and confirm the user means it, then run the same command with `--write`.

Automerge is **off** when the file is missing. While it is on, the agent merges the MRs it opens into the workflow's integration branch (the integration branch named in `.geolab/flow.md`, for example `dev`) without asking: with a pipeline it runs `glab mr merge <id> --auto-merge --yes` and watches the pipeline; without one it runs `glab mr merge <id> --auto-merge=false --yes` once the MR's own checks pass. It never merges into the default branch, a release or hotfix branch, or a production branch, and never bypasses a merge check or branch protection (SKILL.md section 12 "Automerge").

## Usage

```
/geolab:automerge
/geolab:automerge on no CI yet, merge phases into develop
/geolab:automerge off
```

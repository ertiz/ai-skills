---
name: geolab:workitems
description: Show work-item management status and reconcile this session's work against GitLab work items
---

# /geolab:workitems — Work-item management

The work-item rules live in section 3.9 of the `gitlab-engineering-operations` skill. Load that skill before doing anything here (Claude Code: the Skill tool with `gitlab-engineering-operations`; any other agent: read `SKILL.md` in the skill directory).

## Subcommands

| Command | Description |
|---|---|
| `/geolab:workitems` | Show whether management is on or off, then reconcile this session's work against GitLab |
| `/geolab:workitems:list [--filter=...]` | List work items, read-only |
| `/geolab:workitems:on` | Turn management on (the default) |
| `/geolab:workitems:off` | Turn management off for this project |

## Default

geolab is active in a project when `<project>/.geolab/` exists. In an active project work-item management is **on** unless `.geolab/workitems.md` says `manage: off`; a missing file means on.

## What the bare command does

1. Run `python3 <skill-dir>/scripts/geolab-workitems.py status` and report the result.
2. If management is on, reconcile: for the work done in this session (commits, MRs, pipelines, findings, deferred tasks, decisions left to the user), check that each has a work item and that each item's state matches reality. Apply section 3.9; search before creating. For merged MRs, apply its "Closing an item" rules: a `Closes #n` item whose MR merged into a non-default branch is still open in GitLab, and is either closed by hand or reported as pending.
3. If management is off, change nothing in GitLab; list what would have been filed.
4. End with the reconciliation line: opened, updated, closed, pending.

`<skill-dir>` is the directory that contains `SKILL.md`.

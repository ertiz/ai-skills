---
name: geolab:init
description: Initial project setup — analyze, propose description and label fixes, apply after approval, start the automated workflow
---

# /geolab:init — Initial project setup

> **Load the skill first.** This file summarizes one operation. The rules, including automatic work-item management (section 3.9), live in the `gitlab-engineering-operations` skill. Before acting, load it (Claude Code: the Skill tool with `gitlab-engineering-operations`; any other agent: read `SKILL.md` in the skill directory) and read the project state with `python3 <skill-dir>/scripts/geolab-workitems.py status`.

Analyzes the project, presents description and label suggestions; after approval applies repo fixes and starts the automated workflow.

## What it does

1. Runs `/geolab:discover` — repository, GitLab host, project, branch, and `glab` status.
2. Reads repository description, README, SKILL.md/agent instructions, CI configuration, and existing labels.
3. Compares existing labels against the recommended taxonomy and lists missing ones.
4. Presents a description/topics/label fix proposal and requests user approval. The proposal includes the preview from `python3 <skill-dir>/scripts/geolab-workitems.py on`: the `.geolab/workitems.md` state file and the instruction block it adds to `AGENTS.md` / `CLAUDE.md` / `GEMINI.md`.
5. In the same proposal, asks three setup questions:
   - **Workflow:** which strategy, if any (`/geolab:flow list`; none is a valid answer). The current one, if set, is the default.
   - **Releases:** if the chosen strategy has releases built in, release management is on and the user is told so; otherwise ask whether to turn it on.
   - **Automerge:** whether MRs into the integration branch should merge without review (off by default; never the default branch).
6. After approval: applies the approved repo fixes (description, topics, labels), runs `geolab-workitems.py on --write`, writes the chosen workflow (`geolab-flow.py set <id> --project --write`) and the release and automerge answers (`geolab-settings.py release|automerge on|off --write`), and starts the automated workflow — pipeline monitoring, MR creation, and work-item management (SKILL.md section 3.9) proceed without asking the user.

## Usage

```
/geolab:init
```

## Approval required

- Repository description, topics, or label changes
- Creating missing labels
- Writing `.geolab/flow.md`, `.geolab/release.md`, `.geolab/automerge.md`
- Writing `.geolab/workitems.md` and the work-item instruction block in `AGENTS.md` / `CLAUDE.md` / `GEMINI.md`

## Automated mode

After approval, `/geolab:pipeline`, `/geolab:mr`, and work-item management proceed without asking the user.

Work-item management is not a status flag that someone else advances. It is work the agent does at defined moments: search or create an item before starting, file every finding, deferred task, and open decision, update the linked item when an MR opens or merges, and end each round with the reconciliation line. The triggers, and what still needs approval, are in SKILL.md section 3.9.

The approval is stored in the repository, not in the conversation: `.geolab/` marks geolab as active, `.geolab/workitems.md` holds the on/off state, and the instruction block carries the rule into new sessions and other agents. The command writes these files and does not commit them; tell the user that committing them is what makes the setting last. Turn management off with `/geolab:workitems:off`.

## Notes

- Re-running is idempotent: existing labels, work items, and comments are not duplicated.
- If `glab` is missing or unauthenticated, it continues with local-only analysis and states the prerequisite.
- Destructive operations (deletion, force-push, tag/release creation, protected-branch push, production deploy) always require explicit user approval.

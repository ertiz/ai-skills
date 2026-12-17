---
name: geolab:mr
description: Manage merge requests and link them to work items
---

# /geolab:mr — Merge requests

> **Load the skill first.** This file summarizes one operation. The rules, including automatic work-item management (section 3.9), live in the `gitlab-engineering-operations` skill. Before acting, load it (Claude Code: the Skill tool with `gitlab-engineering-operations`; any other agent: read `SKILL.md` in the skill directory) and read the project state with `python3 <skill-dir>/scripts/geolab-workitems.py status`.

Creates, updates, and links merge requests to work items.

## What it does

- Checks whether an MR already exists for the branch
- Links the related issue/work item to the MR
- Adds what changed, why, test evidence, risks, and deployment notes to the MR description
- Assigns label, reviewer, and milestone according to project conventions
- Does not self-approve or self-merge (without explicit authority)
- Verifies required approvals and pipeline status before merge

## Usage

```
/geolab:mr
```

## Automated mode

In a project where geolab is active (`.geolab/` exists) and work-item management is on, the agent opens MRs and manages the linked work items without asking the user (SKILL.md section 3.9):

- Before opening: find the work item for the change, or create it; put `Closes #n` (or `Related to #n`) in the MR description.
- On open: comment the MR URL and move the item to in review (the project's status or label; no label means the comment is enough).
- On merge: tick the acceptance criteria the merge satisfies, then close what it completes following "Closing an item" in section 3.9. GitLab applies `Closes #n` only when the target is the default branch; for any other target (for example `dev`) the item's own closing rule and the `## Closing` section of `.geolab/workitems.md` decide whether you close it by hand. Comment on partly completed items with what remains.
- Review findings that are not fixed in this MR each become a work item.

## Approval required

- Merging to protected/default branches
- Self-approve or self-merge
- Skipping merge checks

<!-- geolab:workitems:start -->
## geolab work items

Work-item management: **on** (state: `.geolab/workitems.md`; change it with
`/geolab:workitems:on` and `/geolab:workitems:off`).

Agents working in this repository manage GitLab work items without being asked. Load the
`gitlab-engineering-operations` skill and follow its section 3.9. The short form:

- Before work: search open work items, reuse one or create one, link the MR with `Closes #n`.
- Every review or audit finding, deferred task, and decision left to the user becomes a work item.
- MR opened or merged: update the linked item; tick the acceptance-criteria boxes the merge
  satisfies, with evidence; comment on what remains.
- Closing: an item's own closing rule comes first. If it says the MR does not close it or the
  owner closes it, do not close: comment the evidence and report the item as pending.
- GitLab applies `Closes #n` only on a merge to the default branch. For any other target branch
  follow `## Closing` in `.geolab/workitems.md` (close by hand with evidence, or keep open until
  the release); if nothing says, ask.
- Never close an item with an unticked acceptance-criteria box unless that criterion was
  formally descoped.
- In review / blocked: use the project's status or label (`## Status mapping`); if there is
  none, comment instead of creating a label.
- Pipeline failure: new root cause, new item; known root cause, comment on the existing item.
- Plan documents: map each step to a work item.
- Subagents report findings; the parent agent files them.
- End each round of work with a reconciliation line: opened, updated, closed, pending.
- Version tag on the default branch, or a milestone you closed: unless `.geolab/wiki.md` says
  `manage: off`, draft the wiki update, open the preview, and ask before publishing
  (section 3.10, `scripts/geolab-wiki.py`).
- Without asking: create, comment, label, assign to yourself, link, set an existing milestone,
  change status, tick a met acceptance-criteria box, close what your own merged MR completes.
  Ask first: closing or reopening items someone else opened, deleting, any other edit of another
  author's description, creating or changing milestones, bulk edits.
- This repository's own label, type, milestone, and language conventions override the geolab taxonomy.
<!-- geolab:workitems:end -->

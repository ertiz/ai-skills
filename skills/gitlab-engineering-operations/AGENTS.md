<!-- geolab:workitems:start -->
## geolab work items

Work-item management: **on** (state: `.geolab/workitems.md`; change it with
`/geolab:workitems:on` and `/geolab:workitems:off`).

Agents working in this repository manage GitLab work items without being asked. Load the
`gitlab-engineering-operations` skill (also called geolab; its `SKILL.md` is installed under
`~/.agents/skills/`, `~/.claude/skills/`, or this project's `.agents/skills/`) and follow its work-item pipeline (WORK START, MR OPEN, MR MERGED, END).
A `/geolab:<name>` command is the file `commands/geolab-<name>.md` next to
`SKILL.md` (colons become dashes); agents without slash commands read and follow that file.
The short form:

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
- In progress: assign yourself and comment the branch. In review / blocked: use the project's
  status or label (`## Status mapping`); if there is none, comment instead of creating a label.
- Release: one approval, after the preview, for the merge to the default branch, the tag, the
  Release record, and the wiki, even when the user ran `/geolab:release`.
- Pipeline failure: new root cause, new item; known root cause, comment on the existing item.
- Labels: before the first create, read the project's labels. Give every item a type label (and
  area/priority when clear). No usable set: before the first item, propose a minimal one and wait;
  create the labels on approval, then the item with them; record the answer in `## Labels` of
  `.geolab/workitems.md`.
- Plan approved: say it will be built with milestones, one per phase, and ask whether to create
  every phase's work items now or each one as its step starts (PLAN OK). Plan documents: map
  each step to a work item.
- Subagents report findings; the parent agent files them.
- End each round of work with a reconciliation line: opened, updated, closed, pending.
- Release you prepare: unless `.geolab/wiki.md` says `manage: off`, draft the wiki pages on the
  release candidate before the merge to the default branch and the tag, preview them, and ask
  one approval for merge, tag, Release, and wiki; publish right after the tag (RELEASE pipeline event,
  `scripts/geolab-wiki.py`).
  Wiki off: ask at that point whether to create the pages. A version tag made elsewhere, or a
  milestone you closed: draft the wiki update, preview, ask before publishing.
- Releases and automerge: read `scripts/geolab-settings.py status` (skill directory). Release
  on: propose a release when a milestone's scope is merged. Automerge on: merge MRs into the
  integration branch yourself (`--auto-merge` with a pipeline, at once without one); never the
  default branch. After a flow change, act on `releases built in` (AUTOMERGE pipeline event).
- Without asking: create, comment, label, assign to yourself, link, set an existing milestone,
  change status, tick a met acceptance-criteria box, close what your own merged MR completes.
  Ask first: closing or reopening items someone else opened, deleting, any other edit of another
  author's description, creating or changing milestones, bulk edits.
- This repository's own label, type, milestone, and language conventions override the geolab taxonomy.
<!-- geolab:workitems:end -->

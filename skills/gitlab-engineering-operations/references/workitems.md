# Why: work items, labels, closing

Part of the gitlab-engineering-operations skill (pipeline events WORK START,
MR OPEN, MR MERGED, PIPE FAIL, END). The reasons behind the rules:

- **Work-item-first.** GitLab is the system of record; without a work item a
  change has no traceable owner, state, acceptance criteria, or evidence.
- **Labels before the first item.** A project without a taxonomy collects
  random, duplicate labels. The question is asked once per project and
  recorded in `.geolab/workitems.md ## Labels` (`labels: created` or
  `labels: declined`) so later sessions never repeat it. Speed or "no
  process" does not skip it: the label decision comes before the item.
- **Closing order.** An item's own closing rule wins — its author may require
  the product owner's sign-off. GitLab applies `Closes #n` only when an MR
  merges into the default branch, so merges into `dev` (or any other branch)
  need the project's `## Closing` decision or an explicit ask. An unticked
  acceptance box means the item is not done; it must be formally descoped
  before closing.
- **One release approval.** The merge, the tag, the Release record, and the
  wiki pages describe one delivery; they are approved together, after the
  preview. "Approve everything" said earlier is not that approval.

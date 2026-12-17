---
name: geolab:workitems:list
description: List GitLab work items, optionally filtered (bugs, deferred, mine, blocked, a label, a milestone, ...)
argument-hint: "[--filter=<name>[,<name>...]] [--search=<text>] [--limit=<n>]"
---

# /geolab:workitems:list — List work items

Read-only. Works whether work-item management is on or off, and never changes GitLab.

```
/geolab:workitems:list
/geolab:workitems:list --filter=bugs
/geolab:workitems:list --filter=bugs,mine
/geolab:workitems:list --filter=milestone=E4 --limit=50
/geolab:workitems:list --search="release script"
```

## Filters

Comma-separated filters are combined with AND. Default: open items, 30 per page.

| Filter | Meaning | `glab issue list` flags |
|---|---|---|
| `bugs` | Bugs | `--label type::bug` |
| `features` | Features | `--label type::feature` |
| `tasks` | Tasks | `--label type::task` |
| `security` | Security work | `--label type::security` |
| `pipeline` | Filed from pipeline failures | `--label source::pipeline` |
| `debt` | Technical debt | `--label source::technical-debt` |
| `deferred` | Deferred findings | the project's mapping; without one, `--label source::agent` |
| `blocked` | Blocked | `--label status::blocked` |
| `mine` | Assigned to the authenticated user | `--assignee @me` |
| `unassigned` | No assignee | `--assignee @none` |
| `open` | Open (default) | none |
| `closed` | Closed | `--closed` |
| `all` | Open and closed | `--all` |
| `label=<name>` | Any label | `--label <name>` |
| `milestone=<title>` | A milestone | `--milestone <title>` |

`--search=<text>` maps to `--search <text>`, `--limit=<n>` to `--per-page <n>`.

## How to run it

1. Resolve each filter name. The project's own conventions come first: read the `## Filter mapping` section of `.geolab/workitems.md` and the project instructions (`AGENTS.md` / `CLAUDE.md`). A project that labels bugs `hata` maps `bugs` to `--label hata`. Fall back to the table above only when the project defines nothing.
2. If a filter name is unknown, say so and show the table; do not guess.
3. Run one `glab issue list` with the resolved flags and `--output json`. Pass every value as its own argument; never build the command by pasting a filter value into a shell string.
4. Print a short table: ID, title, labels, milestone, assignee, state. Say which flags the filters resolved to and how many items matched. If the result fills the page, say there may be more and how to raise `--limit`.

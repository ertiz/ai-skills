---
name: geolab:labels
description: Inspect existing labels and propose missing taxonomy labels
---

# /geolab:labels — Label taxonomy

> **Load the skill first.** This file summarizes one operation. The rules, including automatic work-item management (section 3.9), live in the `gitlab-engineering-operations` skill. Before acting, load it (Claude Code: the Skill tool with `gitlab-engineering-operations`; any other agent: read `SKILL.md` in the skill directory) and read the project state with `python3 <skill-dir>/scripts/geolab-workitems.py status`.

Inspects project labels against the SKILL.md recommended taxonomy and creates missing ones.

## Recommended taxonomy

- `type::feature`, `type::bug`, `type::task`, `type::maintenance`, `type::documentation`, `type::security`
- `priority::critical`, `priority::high`, `priority::medium`, `priority::low`
- `area::backend`, `area::frontend`, `area::infra`, `area::ci`, `area::docs`, `area::security`
- `status::blocked`, `status::needs-review`, `status::needs-triage`
- `source::pipeline`, `source::agent`, `source::technical-debt`

## What it does

1. Reads existing labels via `glab label list`
2. Compares against the recommended taxonomy
3. Lists missing ones and requests user approval
4. Creates them via `glab label create` after approval

## Usage

```
/geolab:labels
```

## Notes

- Not all recommended labels are created automatically; only missing ones that provide real value are selected.
- Existing color conventions are preserved; typography and style remain consistent.

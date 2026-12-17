---
name: geolab:workitems:off
description: Turn automatic work-item management off for this project
argument-hint: "[reason]"
---

# /geolab:workitems:off — Turn work-item management off

1. Run `python3 <skill-dir>/scripts/geolab-workitems.py off` (add `--reason "<text>"` when the user gave one). It previews the state file and the instruction block it would replace.
2. Show the preview and ask the user to confirm.
3. After they confirm, repeat with `--write`.

While management is off, agents in this project:

- do not create, update, label, or close work items unless the user asks for it in the current task;
- may still read work items (`/geolab:workitems:list` keeps working);
- list in their final report what they would otherwise have filed, so nothing is lost when management is turned back on.

Nothing in GitLab is changed or deleted by turning management off. Turn it back on with `/geolab:workitems:on`.

`<skill-dir>` is the directory that contains `SKILL.md`.

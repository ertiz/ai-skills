---
name: geolab:wiki:off
description: Turn wiki management off for this project
argument-hint: "[reason]"
---

# /geolab:wiki:off — Turn wiki management off

1. Run `python3 <skill-dir>/scripts/geolab-wiki.py off` (add `--reason "<text>"` when the user gave one). It previews the state file `.geolab/wiki.md`.
2. Show the preview and ask the user to confirm.
3. After they confirm, repeat with `--write`.

While wiki management is off, agents in this project do not propose, draft, or publish wiki pages unless the user asks for it in the current task. `/geolab:wiki` still reports the state.

Nothing in the wiki is changed or deleted by turning management off, and the local clone in `.geolab/wiki/` is kept. Turn it back on with `/geolab:wiki:on`.

`<skill-dir>` is the directory that contains `SKILL.md`.

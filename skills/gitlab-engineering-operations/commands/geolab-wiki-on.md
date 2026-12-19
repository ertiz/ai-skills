---
name: geolab:wiki:on
description: Turn wiki management on for this project
---

# /geolab:wiki:on — Turn wiki management on

On is the default in any project where `.geolab/` exists, so this command is for turning it back on after `/geolab:wiki:off`, or for activating geolab's wiki rules in a project that never ran `/geolab:init`.

1. Run `python3 <skill-dir>/scripts/geolab-wiki.py on`. It previews the state file `.geolab/wiki.md`.
2. Show the preview and ask the user to confirm.
3. After they confirm, repeat with `--write`.

Turning it on writes nothing to the wiki. From then on agents draft the pages of every release they prepare before its merge and tag, offer pages for version tags they find without one, and propose an update after they close a milestone; they publish only after the user approves the preview (SKILL.md section 3.10). The proposal is carried into new sessions by the work-item instruction block; run `/geolab:workitems:on` if that block is missing or stale.

`<skill-dir>` is the directory that contains `SKILL.md`.

---
name: geolab:workitems:on
description: Turn automatic work-item management on for this project (the default)
---

# /geolab:workitems:on — Turn work-item management on

On is the default in any project where `.geolab/` exists, so this command is for turning it back on after `/geolab:workitems:off`, for refreshing the instruction block, or for activating geolab's work-item rules in a project that never ran `/geolab:init`.

1. Run `python3 <skill-dir>/scripts/geolab-workitems.py on`. It previews: the state file `.geolab/workitems.md` and the instruction block it would write between `<!-- geolab:workitems:start -->` and `<!-- geolab:workitems:end -->` in every existing `AGENTS.md` / `CLAUDE.md` / `GEMINI.md` (`AGENTS.md` is created when none exists). Text outside the markers is never touched.
2. Show the preview and ask the user to confirm. These are files in their repository.
3. After they confirm, repeat with `--write`.
4. Load the `gitlab-engineering-operations` skill and follow its section 3.9 from now on. Check the project's labels at once (section 3.9 "Labels"): if there is no usable set and `## Labels` records no decision, propose a minimal set and create it only after approval. Offer to run `/geolab:workitems` to reconcile the work already done in this session.

The command writes files only. It does not commit them; say so, and that committing them is what makes the setting reach other sessions and teammates.

`<skill-dir>` is the directory that contains `SKILL.md`.

---
name: geolab:wiki
description: Draft, preview, and publish the project's GitLab wiki pages (releases, changelog, project structure, team) after the user approves
---

# /geolab:wiki — Wiki documentation

The wiki rules live in section 3.10 of the `gitlab-engineering-operations` skill. Load that skill before doing anything here (Claude Code: the Skill tool with `gitlab-engineering-operations`; any other agent: read `SKILL.md` in the skill directory).

## Subcommands

| Command | Description |
|---|---|
| `/geolab:wiki` | Reports the wiki state, finds releases without a wiki page, drafts the update, and publishes it after approval |
| `/geolab:wiki:on` | Turns wiki management on for this project |
| `/geolab:wiki:off [reason]` | Turns wiki management off for this project |

Wiki management is **on** in a project where `<project>/.geolab/` exists unless `.geolab/wiki.md` says `manage: off`; a missing file means on. While it is on, agents also draft the pages of every release they prepare before its merge and tag, so the wiki is approved and published with the release (SKILL.md section 3.10, "Releases you make"), and propose an update after a version tag made elsewhere or after they close a milestone.

## What to do

1. Run `python3 <skill-dir>/scripts/geolab-wiki.py status` and report the result. Check that the project's wiki is enabled (`glab api projects/:id`, field `wiki_access_level`); if it is disabled, say so and stop.
2. Run `python3 <skill-dir>/scripts/geolab-wiki.py sync`. The first time it only previews the clone (`.geolab/wiki/`) and the ignore entries it would create: show that, and after the user confirms repeat with `--write`.
3. Compare the project's version tags with the `Releases/*` pages in the clone. Report which releases have no page. Draft the latest missing one; list older ones and ask which to backfill.
4. Write the pages under `.geolab/wiki/` following the layout and content rules in `references/wiki.md` (SKILL.md section 3.10).
5. Run `python3 <skill-dir>/scripts/geolab-wiki.py preview --open --title "<version>"`. The explorer opens in the browser; give its path as well.
6. Ask for approval: name the pages created, changed, and deleted, the wiki URL, and whether the project is public.
7. Edits requested: change the files and go back to step 5. Approved: run `python3 <skill-dir>/scripts/geolab-wiki.py publish -m "<message>"` (the first publish to an empty wiki also needs `--branch <name>`; confirm the name with the user).
8. Report the wiki URL and the commit.

Nothing reaches GitLab before step 7. `publish` refuses when the drafts changed after the preview, and never force-pushes. With management off, this command still reports the state and lists what it would draft; it drafts and publishes only when the user asks in the current task.

`<skill-dir>` is the directory that contains `SKILL.md`.

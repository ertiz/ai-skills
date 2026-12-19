---
name: geolab:update
description: Self-update the GitLab Engineering Operations skill from its GitLab repository and refresh all agent links
---

# /geolab:update — Skill self-update

Updates the skill checkout to the latest release and refreshes every agent link. Run these steps in the skill directory (`<skill-dir>`, the folder with `SKILL.md`):

1. **Check the checkout.** `git -C <skill-dir> status --porcelain --untracked-files=no`. Tracked changes: stop and report them; untracked files (`.DS_Store`, `.geolab-install`) do not block.
2. **Fetch.** `git -C <skill-dir> fetch --tags origin` (the checkout's own remote, SSH or HTTPS).
3. **Compare.** Latest version tag (`git describe --tags --abbrev=0 origin/main`) against the current one (`git describe --tags --abbrev=0 HEAD`). Same: say it is up to date and stop.
4. **Update.** On `main`: `git -C <skill-dir> merge --ff-only origin/main`. On another branch (a development checkout, for example `dev`): do not switch; report the new version and ask. Never check out a tag (detached HEAD) and never force anything.
5. **Relink.** Rerun the installer in the recorded mode: `.geolab-install` says `mode: global` → `bash <skill-dir>/install.sh --global`; `mode: project` with `project: <path>` → `--project <path>`. No record: ask which. The installer also drops links to commands that no longer exist.
6. **Refresh projects.** For each project the user works in with geolab, run `python3 <skill-dir>/scripts/geolab-workitems.py status --project-dir <project>`; when it reports the instruction block stale, offer `/geolab:workitems:on` there.
7. **Report** the old and new version, the release notes link (`glab release view <tag>`), and that agents may need a restart to reload the skill.

## Usage

```
/geolab:update
```

## Notes

- Touches only the skill checkout and the agent links; never project code.
- `glab` authentication is not required; `git fetch` access to the checkout's remote is enough.

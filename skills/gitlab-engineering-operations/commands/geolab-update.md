---
name: geolab:update
description: Self-update the GitLab Engineering Operations skill from its GitLab repository and refresh all agent links
---

# /geolab:update — Skill self-update

This command pulls the latest version from `git@gitlab.com:ertiz/gitlab-engineering-operations.git`, updates skill files, and re-creates skill connections for all connected agents.

## What it does

1. Fetches tags from the remote repository via `git fetch --tags`
2. Compares the latest tag against current `HEAD`
3. If a new version exists:
   - Updates the repository via `git pull` (or checkout to the relevant tag)
   - Refreshes skill connections via `install.sh --global` (or `--project`)
4. Reports changes made and new features

## Usage

```
/geolab:update
```

## Notes

- Updates **only the skill repository**; does not touch target project code
- `glab` authentication is not required — only `git@gitlab.com` SSH access is sufficient
- After update, agents may need to restart/reload to refresh their skill cache
- If there are uncommitted changes in the working tree, the update is aborted and the user is notified

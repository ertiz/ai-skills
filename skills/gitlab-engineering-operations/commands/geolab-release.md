---
name: geolab:release
description: Manage the release lifecycle — planned, included, verified, released, deployed; turn release management on or off
argument-hint: "[on|off] [reason]"
---

# /geolab:release — Release lifecycle

> **Load the skill first.** This file summarizes one operation. The rules, including automatic work-item management (section 3.9), live in the `gitlab-engineering-operations` skill. Before acting, load it (Claude Code: the Skill tool with `gitlab-engineering-operations`; any other agent: read `SKILL.md` in the skill directory) and read the project state with `python3 <skill-dir>/scripts/geolab-workitems.py status`.

Manages releases as planned, traceable deliveries. More than just a Git tag.

## On / off

Release management is a project setting (`.geolab/release.md`). With no file it follows the workflow: on when the active strategy has releases built in (`git-flow`, `oneflow`, `release-flow`, `scaled-trunk-based`), off otherwise.

- `/geolab:release on|off [reason]`: run `python3 <skill-dir>/scripts/geolab-settings.py release on|off --reason "<reason>"`, show the preview, then repeat with `--write`. The explicit setting beats the workflow default.
- `/geolab:release` with no argument while it is off: say so, and ask whether to turn it on or to cut this one release anyway.
- `python3 <skill-dir>/scripts/geolab-settings.py status` shows the setting and where it comes from.

## Release status sequence

- **Planned:** Intended for the target version, not yet accepted
- **Included:** Implementation merged or otherwise integrated
- **Verified:** Required tests and pipeline checks passed on the release commit
- **Released:** Git tag and GitLab Release record exist and point to the target commit
- **Deployed:** Deployment completed and verified (only if deployment is in scope)

These statuses are not interchangeable.

## What it does

- Inspects existing tags, latest GitLab Release, changelog, open MRs, and milestones
- Reuses or creates a release milestone for the target version
- Creates release preparation tasks: scope suitability, security review, release notes, migration notes, test quality, packaging, rollback plan
- Before creating a tag or Release, verifies target commit, integrated MRs, passed pipeline, and authorization
- Tag/Release creation requires explicit user approval
- Before the merge to the default branch and the tag: writes the release notes and, with wiki management on, drafts that version's wiki pages on the release candidate commit and opens the preview; wiki management off, asks whether to create them. One approval covers merge, tag, Release record, and wiki. Right after the tag, checks that the tagged tree is the previewed one and publishes the wiki (SKILL.md section 3.10, "Releases you make")

## Usage

```
/geolab:release
/geolab:release on
/geolab:release off we ship from main without versions
```

## Approval required

- Creating or moving a Git tag
- Creating a GitLab Release record
- Publishing wiki pages
- Production deployment

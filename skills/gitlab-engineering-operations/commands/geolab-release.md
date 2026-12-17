---
name: geolab:release
description: Manage the release lifecycle — planned, included, verified, released, deployed
---

# /geolab:release — Release lifecycle

> **Load the skill first.** This file summarizes one operation. The rules, including automatic work-item management (section 3.9), live in the `gitlab-engineering-operations` skill. Before acting, load it (Claude Code: the Skill tool with `gitlab-engineering-operations`; any other agent: read `SKILL.md` in the skill directory) and read the project state with `python3 <skill-dir>/scripts/geolab-workitems.py status`.

Manages releases as planned, traceable deliveries. More than just a Git tag.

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
- After the tag exists, proposes the wiki update for that version and publishes it after approval (`/geolab:wiki`, SKILL.md section 3.10), unless wiki management is off

## Usage

```
/geolab:release
```

## Approval required

- Creating or moving a Git tag
- Creating a GitLab Release record
- Publishing wiki pages
- Production deployment

# Release planning and notes

Part of the gitlab-engineering-operations skill (SKILL.md section 3.7). Read this when you plan
a release or write its notes.

## Release planning

When a version is proposed, scheduled, or requested:
1. Determine the project's versioning convention (SemVer, date-based, calendar,
   or repository-specific). Do not impose SemVer if the project uses another
   scheme.
2. Inspect current tags, latest GitLab Release, changelog, open MRs, milestones,
   and outstanding work items.
3. Reuse or create (after approval, section 3.9) a release milestone for the
   target version when appropriate.
4. Create/reuse a parent release-planning work item for substantial releases.
5. Create actionable release-preparation tasks where applicable:
   - scope and compatibility review;
   - dependency/security review;
   - changelog/release notes;
   - migration and upgrade notes;
   - documentation updates;
   - test/quality gates;
   - packaging/build checks;
   - deployment/rollback plan, if deployment is in scope;
   - post-release verification.
6. Link the release item, milestone, included work items, and relevant MRs.
7. Record the planned version and scope. Mark estimates/dates as tentative when
   they have not been approved.

A release plan must distinguish:
- **Planned:** intended for the target version, not yet accepted.
- **Included:** implementation merged or otherwise integrated.
- **Verified:** required tests and pipeline checks passed on the release commit.
- **Released:** Git tag and GitLab Release record exist and point to the intended
  commit, when the project uses GitLab Releases.
- **Deployed:** deployment completed and verified, only if deployment is part
  of the requested workflow.

Never treat these states as interchangeable.

## Release scope control

When a work item is added to or removed from a planned release:
- Update its milestone/target-version association.
- Record the reason for material scope changes.
- Check dependent items and parent Epic.
- Update the release planning item and milestone summary.
- Do not silently move work between releases to make a milestone look complete.

At release freeze/candidate time, produce a scope list grouped by:
- Features.
- Bug fixes.
- Maintenance/security.
- Breaking changes/migrations.
- Deferred items and known issues.

## Release notes and changelog quality

Generate release notes from verified merged work, not from planned or unmerged
items. Group changes by user-visible impact. Include breaking changes,
migrations, security notes, and known limitations where relevant. Link issue
and MR references when available. Do not claim a feature shipped merely because
its issue is closed; confirm it is included in the release commit.

The wiki's release pages and changelog are derived from these notes
(section 3.10); the wiki is never the place where notes are authored.


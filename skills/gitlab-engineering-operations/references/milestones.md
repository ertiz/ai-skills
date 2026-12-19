# Milestones and traceability

Part of the gitlab-engineering-operations skill (SKILL.md sections 3.6 and 3.8). Read this
when you plan a milestone, reconcile progress, close a milestone, or end a phase or release.

## Milestone creation and planning

Create or reuse a milestone when work represents a coherent release, delivery
phase, sprint, migration, or time-bounded objective. Do not create a milestone
for a single trivial issue.

Every meaningful milestone should have:
- A clear outcome and scope.
- A target version or delivery objective when known.
- Start and due dates only when agreed or supported by the plan; never invent
  dates to fill fields.
- A set of linked issues/tasks and, where supported, a parent Epic.
- Explicit entry/exit criteria.
- Known dependencies, risks, and external blockers.

At planning time:
1. Inspect existing open/upcoming milestones and releases.
2. Reuse the appropriate milestone if the work belongs there.
3. Create a new milestone only when it represents a genuinely distinct
   delivery boundary, and only after approval (section 3.9 "What needs
   approval"; the plan-mode answer of section 3.5 counts).
4. Assign every planned deliverable to the relevant milestone.
5. Verify that all plan steps are represented by work items or explicitly
   documented as intentionally untracked minor actions.
6. Record the planned scope and baseline in the milestone description or a
   linked planning item.

## Continuous progress reconciliation

After each meaningful transition, update the affected work item and reconcile
its parent and milestone:

- Task started: move to the active state and record owner/branch when useful.
- Task blocked: record blocker, dependency, impact, and next action.
- Task implementation complete: move to review/verification, not Done.
- MR opened: link MR and relevant commit(s); update review state.
- Pipeline failed: link failure evidence and create/update actionable failure
  work item(s), as defined in the pipeline section.
- Pipeline passed: record the verified pipeline and commit on the relevant
  item/MR; do not close unrelated work.
- Acceptance criteria satisfied: close per section 3.9 "Closing an item", then
  reconcile the parent.
- Scope deferred or removed: record the decision and reason; remove it from
  milestone scope only after confirming the change is intentional.

Do not update milestone progress by manually guessing a percentage. Prefer
GitLab's calculated progress/counts when available. If the instance does not
provide reliable progress, calculate from the milestone's linked deliverables
and report the method, for example completed actionable items / total
actionable items. Exclude canceled/deferred items only when their scope has
formally been removed. Keep blocked and in-review items visible; do not count
them as complete.

After closing a child item:
1. Check all sibling items and acceptance criteria.
2. Update parent Epic/feature item with completed scope and remaining work.
3. Check milestone progress, due date, blockers, and scope drift.
4. If the parent is not complete, leave it open and summarize what remains.
5. If the parent appears complete, verify all child deliverables and required
   evidence before completing it.

At meaningful checkpoints (for example, after a phase, a major MR, or a release
candidate), add a concise milestone update containing:
- Completed deliverables.
- In-progress and blocked deliverables.
- Pipeline/test health.
- Scope additions/removals.
- Risks and decisions needed.
- Forecast status: on track / at risk / blocked, only when evidence supports it.

Do not spam the milestone with a comment for every commit. Batch routine updates
and write milestone updates at meaningful transitions.

## Milestone completion gate

A milestone must not be marked complete merely because all issues were closed.
Before completion, verify:
- All in-scope work items are Done/Closed or explicitly accepted as deferred.
- Required MRs are merged or otherwise accepted according to project policy.
- Required pipelines and quality/security checks passed for the delivered code.
- Release/deployment steps required by the milestone are complete, or clearly
  excluded from its scope.
- No unresolved blocker or critical follow-up is being silently ignored.
- The milestone summary accurately describes delivered scope.

If the GitLab instance has no dedicated milestone state transition, update its
description/status convention or linked parent item without pretending a native
state exists.

## Synchronization and reconciliation pass

Maintain bidirectional traceability across the delivery graph:

`Epic / Goal -> Milestone / Release -> Work Item -> Branch / Commit -> MR -> Pipeline -> Tag / Release`

Use native GitLab relationships when supported. Where a native relationship is
not available, put stable URLs and IDs in descriptions/comments. Do not rely on
titles alone because titles can change and are not unique.

For each work item, maintain only relevant links:
- Parent Epic or goal.
- Milestone/target release.
- Dependencies and blocking items.
- Branch and commit(s).
- MR(s).
- Relevant pipeline(s), especially the final verification pipeline.
- Release/tag when shipped.

Do not attach every unrelated pipeline run to every item. Link the pipeline
that validates the relevant commit/change, plus failed runs that generated
actionable work. Keep history concise and useful.

At the end of a phase or release, run a reconciliation pass:
- Find planned work items with no milestone/parent where one is expected.
- Find milestone items that are not represented in the release scope.
- Find closed items without implementation/verification evidence.
- Find merged MRs whose linked items remain stale.
- Find released changes whose items do not identify the shipped version.
- Find open items that were actually delivered, and items marked complete but
  not delivered.
- Correct inconsistencies only when evidence is clear; otherwise report them
  for human decision.


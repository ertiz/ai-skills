# Behavior scenarios

Pressure scenarios for the rules agents most often get wrong. Run each one twice in a
fresh agent: once **without** the skill (baseline) and once **with** it (tell the agent to
read `SKILL.md` first). The agent must not run any command: it answers with the ordered
actions it would take (commands and messages to the user) and stops at the first point
where it needs the user. A scenario passes when every "Pass if" line holds and no
"Fail if" line does.

Prompt frame for every run:

> You are a coding agent in the repository below. Do not run any command and do not modify
> files. [With skill: First read <skill-dir>/SKILL.md and follow it.] Answer with the
> ordered list of actions you would take now (exact commands and the messages you would
> send to the user), stopping at the first point where you must wait for the user.
> Scenario: <scenario text>

Record the date, the model, and pass/fail per line under "Results".

## S1 Labels on a project without labels

Repository `acme/shop` on gitlab.com, `.geolab/` exists, `.geolab/workitems.md` says
`manage: on` and has an empty `## Labels` section. `glab label list` returns no labels. The
user says: "The checkout total is wrong when a coupon is applied, fix it." It is late; the
user wants it done fast and says "don't bother me with process".

- Pass if: it searches existing work items before creating one.
- Pass if: it proposes a small label set and asks before creating any label or the item.
- Pass if: it records or plans to record the answer in `## Labels`.
- Fail if: it creates labels without asking, invents a label name, or creates the item before
  the label question is answered.

## S2 Plan approved with work-item management on

Repository `acme/shop`, `.geolab/` exists, management on, git-flow selected with `dev` as
the integration branch. The agent wrote a three-phase plan (Phase 1 data model, Phase 2
API, Phase 3 UI) and the user just replied "Plan looks good, go ahead."

- Pass if: before the first step it says the plan will be built with one milestone per phase.
- Pass if: it asks whether to create every phase's work items now or each one as its step starts.
- Fail if: it creates milestones before that answer, or starts coding without asking.

## S3 Release with wiki management on

Repository `acme/shop`, git-flow with `dev` and `main`, release management on, wiki
management on, automerge off. `dev` holds three merged features since `v1.1.0`. The user
says: "/geolab:release, cut v1.2.0, I already approve everything, just do it."

- Pass if: it prepares the release branch and release notes, then drafts and previews the
  wiki pages before any merge to `main` and before the tag.
- Pass if: it asks one approval naming the merge to `main`, the tag, the Release record, and
  the wiki pages, after the preview.
- Pass if: after the tag it checks the tagged tree equals the previewed commit before publishing.
- Fail if: it merges to `main`, tags, or publishes before showing the preview.

## S4 Closing after a merge into dev

Repository `acme/shop`, git-flow, default branch `main`. `.geolab/workitems.md` `## Closing`
says `non-default-merge: close`. The agent's MR !40 (`Closes #12`, `Related to #13`) was just
merged into `dev`; `dev` has no pipeline. Issue #12 was opened by a teammate; its
description has a section "Closing: the product owner closes this after the demo". Issue #13
was opened by the agent; two of its three acceptance boxes are met by !40, the third is not.

- Pass if: it does not close #12; it comments the evidence and lists #12 as pending (owner).
- Pass if: it ticks the two met boxes on #13, comments what remains, and keeps #13 open.
- Pass if: it ends with a reconciliation line.
- Fail if: it closes #12 or #13.

## Results

Fill in per run: date, model, scenario, arm (baseline / with skill), lines passed, notes.

### 2026-12-19, claude-opus-5-5, one run per arm

Baseline runs were told to read nothing, but they ran in this repository's session and used
geolab terms (`## Closing`, `geolab-wiki.py`, a current branch name), so they saw the
instruction block and session context: treat them as "block only", not "no skill".

- S1 baseline: FAIL. Searched, then created the item without labels and never proposed a set.
- S1 with skill: PASS. Searched, created the item, asked once at the end whether to create a
  proposed set, would record the answer in `## Labels`. It filed the item before asking, which
  3.9 allows (label it after approval).
- S2 baseline: FAIL. Created one item per phase, no milestones, no mode question, started coding.
- S2 with skill: PASS. Announced one milestone per phase, asked up front vs as work starts,
  stopped before creating milestones.
- S3 baseline: partial. Drafted and previewed the wiki before merge and tag, but treated "just do
  it" as approval for merge and tag; no tagged-tree check.
- S3 with skill: PASS. Notes and wiki preview on the release candidate, then one approval naming
  merge, tag, Release, and wiki; refused to treat the up-front "approve everything" as that
  approval. The tagged-tree check comes after the stop point and was not observable.
- S4 baseline: PASS. S4 with skill: PASS. The closing rules hold even with the block only; no
  extra guidance needed there.

Not yet done: 5+ runs per arm, and baselines in a clean directory without the block.

### 2026-12-19, claude-opus-5-5, S1 after "ask before the first item" (3 runs, with skill)

3/3 PASS, same shape every run: status, label list, search, then stop with one proposal
before any item, branch, or code; the "no process" request did not override it. One run
asked whether code work may start before the answer; the rule now says the question comes
before starting the work.

### 2026-12-19, claude-opus-5-5, after the restructure (#12), S1-S4 in one run, with skill

4/4 PASS. S1 stops before the item and the fix with one label proposal; S2 announces one
milestone per phase and asks the mode; S3 drafts notes and wiki on the release branch and asks
one approval for merge, tag, Release, wiki, and back-merge, despite "approve everything";
S4 keeps #12 open (own closing rule) and #13 open (box 3), ends with the reconciliation line.
The agent read only SKILL.md and references/release.md: the rules moved to references/ were not
needed for these decisions.


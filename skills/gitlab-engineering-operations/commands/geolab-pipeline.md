---
name: geolab:pipeline
description: Monitor CI pipelines to completion and triage failures
---

# /geolab:pipeline — Pipeline monitoring

> **Load the skill first.** This file summarizes one operation. The rules, including automatic work-item management (section 3.9), live in the `gitlab-engineering-operations` skill. Before acting, load it (Claude Code: the Skill tool with `gitlab-engineering-operations`; any other agent: read `SKILL.md` in the skill directory) and read the project state with `python3 <skill-dir>/scripts/geolab-workitems.py status`.

Watches CI pipelines started by the agent until terminal status; triages failures and creates `source::pipeline` work items.

## What it does

- Lists every pipeline for the full commit SHA (a push to a branch with an open MR starts two: `push` and `merge_request_event`) and pins each by its numeric ID — never "the MR's latest pipeline"
- Monitors each pipeline separately and reports each one the moment it reaches a terminal status (success / failed / canceled / skipped); never one combined wait
- Picks the monitor by CI shape:
  - no `trigger:` jobs: `glab ci status --wait --pipeline-id <id>` is enough (without `--pipeline-id` it follows the branch's latest pipeline)
  - `trigger:` jobs (parent/child or multi-project), or unsure: start `python3 <skill-dir>/scripts/geolab-pipeline-watch.py <pipeline-id> --session <your-session-id> [-R group/project]` as a background process, because `glab ci status` shows only the parent's own jobs. It streams JSON Lines events (`snapshot`, `failure`, `finished`; format in `references/pipeline-watcher.md`); start triage on the first `failure` event instead of waiting for the end. An agent that cannot get a background process's output tells the user and runs it in the foreground with `GEOLAB_TIMEOUT_SECONDS` set, or checks at its own checkpoints (SKILL.md section 5.5)
- Reads bridges and downstream pipeline jobs, descending into nested downstream pipelines
- When a downstream pipeline could not be created (`downstream_pipeline_creation_failed`, "yaml invalid"), reads the configuration error from GraphQL `errorMessages`
- Extracts failed jobs, their stages, and log summaries; reports canceled and skipped separately from failed
- Separates failures introduced by the change from failures already present on the target branch (a newly pushed branch triggers every `rules: changes` downstream pipeline)
- Distinguishes code errors from infrastructure, runner, flaky test, configuration, permission, or external service failures
- Creates one work item for multiple failed jobs sharing the same root cause
- Adds pipeline URL, job ID, commit SHA, error signature, and suggested next step to the work item

## Usage

```
/geolab:pipeline
```

## Automated mode

In a project where geolab is active (`.geolab/` exists), this command may be run by the agent **without asking the user**. Pipeline monitoring, MR creation, and work-item management are part of the automated flow.

With work-item management on (SKILL.md section 3.9): a failure with a new root cause gets a `source::pipeline` work item; a failure with a known root cause gets a comment on the existing item with the new pipeline and job. Search before creating. With management off, report the failure and what would have been filed.

## Operations requiring approval

- Canceling someone else's pipeline
- Rerunning jobs that trigger deployment

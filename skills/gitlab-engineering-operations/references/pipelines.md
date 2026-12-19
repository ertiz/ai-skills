# Pipelines: downstream and pre-existing failures

Part of the gitlab-engineering-operations skill (SKILL.md sections 5.1 and 5.3). Read this when a
pipeline has `trigger:` jobs or when you triage a failure.

## Downstream (parent/child) pipelines

A job with `trigger:` is a *bridge*. Its real jobs run in a downstream
pipeline (child or multi-project) that has its own ID. `glab ci status` and
the parent's `/jobs` endpoint show only the parent's own jobs, so a parent can
end `failed` while every job it lists is green. Always read the bridges:

```bash
glab api "projects/<project-id>/pipelines/<id>/bridges"        # name, status, failure_reason, downstream_pipeline.id
glab api --paginate "projects/<project-id>/pipelines/<child-id>/jobs?per_page=100"
```

Downstream pipelines can nest; descend until a pipeline has no bridges.

If a bridge has `failure_reason: downstream_pipeline_creation_failed`, the
downstream CI configuration is invalid (the UI shows "yaml invalid") and the
downstream pipeline has no jobs. The reason is available only through GraphQL:

```bash
glab api graphql -f query='{project(fullPath:"<group/project>"){pipeline(id:"gid://gitlab/Ci::Pipeline/<child-id>"){errorMessages{nodes{content}}}}}'
```

## Introduced versus pre-existing failures

Before attributing a failure to the change, check whether the same job is
already failing on the target branch: run the watcher on the target branch's
most recent finished pipeline and compare failed job names and error
signatures.

```bash
glab api "projects/<project-id>/pipelines?ref=<target-branch>&per_page=5"
```

This matters most on a newly pushed branch. GitLab has no previous commit to
compare for `rules: changes`, so it treats every path as changed and triggers
every downstream pipeline, including ones for directories the branch never
touched. A failure there that also fails on the target branch is
pre-existing: report it as such, do not fix it inside the current change
unless asked, and record it as its own `source::pipeline` item if none exists.
Canceled and skipped are not failures; report them separately.


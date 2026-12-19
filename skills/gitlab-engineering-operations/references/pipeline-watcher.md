# Pipeline watcher event format

Part of the gitlab-engineering-operations skill (SKILL.md section 5.5). Read this when you parse the
watcher's output or need its exit codes.

Output is JSON Lines on stdout: one event per line, flushed immediately.
Warnings go to stderr. Every event has these fields:

| Field | Meaning |
|---|---|
| `schema` | `geolab.pipeline-watch/1` |
| `session` | value of `--session`, or `null` |
| `event` | `snapshot`, `failure`, or `finished` |
| `ts` | UTC time, ISO 8601 |
| `root_pipeline_id` | the pipeline ID given on the command line |

`snapshot` is sent at start and again whenever any status in the tree
changes. `pipeline` is the full current tree; nothing is incremental:

```json
{"event": "snapshot", "pipeline": {
  "id": 101, "project_id": 7, "status": "running", "source": "push",
  "ref": "feature/x", "sha": "<full-sha>", "url": "https://...",
  "jobs": [{"id": 9001, "name": "docs", "stage": "test", "status": "success",
            "failure_reason": null, "allow_failure": false, "url": "https://..."}],
  "bridges": [{"name": "core", "stage": "test", "status": "running",
               "failure_reason": null, "allow_failure": false,
               "downstream": {"id": 102, "status": "running", "jobs": [], "bridges": []}}]}}
```

`downstream` is a pipeline object of the same shape (it nests), `null` when
no downstream pipeline exists yet, or `{"id", "project_id", "unreadable":
true}` when the token cannot read a multi-project downstream. A bridge whose
downstream pipeline could not be created has `config_errors: [..]` instead.

`failure` is sent once per failure, as soon as it is seen, without waiting
for the pipeline to finish:

```json
{"event": "failure", "kind": "job", "pipeline_id": 102, "project_id": 7,
 "pipeline_path": [101, 102], "pipeline_url": "https://...",
 "job": {"id": 9002, "name": "go:test: [apps/agent]", "stage": "test",
         "status": "failed", "failure_reason": "script_failure",
         "allow_failure": false, "url": "https://..."},
 "error": "script_failure", "log_tail": ["FAIL ...", "ERROR: Job failed: exit code 1"]}
{"event": "failure", "kind": "downstream_creation", "pipeline_id": 101,
 "pipeline_path": [101], "bridge": "site", "allow_failure": false,
 "error": "lint job: chosen stage lint does not exist; ..."}
```

`pipeline_path` runs from the root pipeline to the pipeline that owns the
failure. `log_tail` is the last 10 non-empty log lines, each cut to 200
characters.

`finished` is always the last line:

```json
{"event": "finished", "result": "failed", "exit_code": 1, "status": "failed"}
```

| `result` | `exit_code` | Meaning |
|---|---|---|
| `success` | 0 | root and all downstream pipelines succeeded |
| `failed` | 1 | a pipeline failed or a downstream pipeline could not be created |
| `not_run` | 2 | canceled, skipped, or waiting on a manual job; `status` says which |
| `timeout` | 3 | not finished within `GEOLAB_TIMEOUT_SECONDS` (default 6 hours) |
| `error` | 4 | bad arguments, or `glab` could not read the pipeline; see `error` |

Limits: a job that fails, is retried, and fails again produces a second
`failure` event (new job ID). The poll interval is 30 seconds
(`GEOLAB_POLL_SECONDS`), so very short-lived states can be missed between
snapshots. An unreadable multi-project downstream is not counted as failed.

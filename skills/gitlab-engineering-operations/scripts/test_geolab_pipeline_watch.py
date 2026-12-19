#!/usr/bin/env python3
"""Offline self-check for geolab-pipeline-watch.py. Puts a fake `glab` on PATH that
serves canned JSON; never touches the network. Run: python3 scripts/test_geolab_pipeline_watch.py
"""
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
P = "projects/7"


def pipe(pid, status):
    return {"id": pid, "status": status, "source": "push", "ref": "feat", "sha": "abc",
            "web_url": f"https://gl.example/g/p/-/pipelines/{pid}"}


def job(jid, name, status, reason=None):
    return {"id": jid, "name": name, "status": status, "stage": "test", "failure_reason": reason}


def bridge(name, status, child=None, reason=None):
    return {"name": name, "status": status, "failure_reason": reason,
            "downstream_pipeline": {"id": child, "project_id": 7} if child else None}


BASE = {
    "repo view": {"id": 7, "web_url": "https://gl.example/g/p"},
    P: {"path_with_namespace": "g/p"},
}
def seq(*values):
    """Route that serves successive values on successive calls (last one repeats)."""
    return {"__seq__": list(values)}


def fails(events):
    return [e for e in events if e["event"] == "failure"]


SCENARIOS = {
    # name: (routes, expected exit code, check(events) -> truthy)
    "success": ({f"{P}/pipelines/1": pipe(1, "success"),
                 f"{P}/pipelines/1/jobs": [job(10, "docs", "success")],
                 f"{P}/pipelines/1/bridges": []},
                0, lambda ev: [e["event"] for e in ev] == ["snapshot", "finished"]
                and ev[0]["pipeline"]["jobs"][0]["status"] == "success"
                and ev[-1]["result"] == "success" and ev[0]["session"] == "sess-1"),
    # parent shows only a green job; the real failure is two levels down, on page 2
    "nested child job failed": ({
        f"{P}/pipelines/1": pipe(1, "failed"),
        f"{P}/pipelines/1/jobs": [job(10, "docs", "success")],
        f"{P}/pipelines/1/bridges": [bridge("core", "failed", 2, "downstream_pipeline_failed")],
        f"{P}/pipelines/2": pipe(2, "failed"),
        f"{P}/pipelines/2/jobs": [job(20, "lint", "success")],
        f"{P}/pipelines/2/bridges": [bridge("agent", "failed", 3)],
        f"{P}/pipelines/3": pipe(3, "failed"),
        f"{P}/pipelines/3/jobs": [[job(30, "build", "success")],
                                  [job(31, "go:test: [apps/agent]", "failed", "script_failure")]],
        f"{P}/pipelines/3/bridges": [],
        f"{P}/jobs/31/trace": "\x1b[0Ksection_start:1700000000:step_script\r\x1b[0Kok pkg/a\n\n"
                           "\x1b[31mFAIL apps/agent TestX\x1b[0m\nKeyError: 'section_id'\n"},
        1, lambda ev: len(fails(ev)) == 1 and fails(ev)[0]["pipeline_path"] == [1, 2, 3]
        and fails(ev)[0]["job"]["name"] == "go:test: [apps/agent]"
        and fails(ev)[0]["error"] == "script_failure"
        and fails(ev)[0]["log_tail"] == ["ok pkg/a", "FAIL apps/agent TestX", "KeyError: 'section_id'"]
        and ev[0]["pipeline"]["bridges"][0]["downstream"]["bridges"][0]["downstream"]["id"] == 3),
    # the failure must be pushed while the pipeline is still running, and only once
    "failure pushed before the end": ({
        f"{P}/pipelines/1": seq(pipe(1, "running"), pipe(1, "running"), pipe(1, "failed")),
        f"{P}/pipelines/1/jobs": seq(
            [job(11, "a", "running"), job(12, "b", "running")],
            [job(11, "a", "failed", "script_failure"), job(12, "b", "running")],
            [job(11, "a", "failed", "script_failure"), job(12, "b", "success")]),
        f"{P}/pipelines/1/bridges": [],
        f"{P}/jobs/11/trace": "boom\n"},
        1, lambda ev: [e["event"] for e in ev] == ["snapshot", "snapshot", "failure", "snapshot", "finished"]
        and fails(ev)[0]["job"]["id"] == 11),
    "child not created": ({
        f"{P}/pipelines/1": pipe(1, "failed"),
        f"{P}/pipelines/1/jobs": [],
        f"{P}/pipelines/1/bridges": [bridge("site", "failed", 4, "downstream_pipeline_creation_failed")],
        "graphql": {"data": {"project": {"pipeline": {"errorMessages": {"nodes": [
            {"content": "lint job: chosen stage lint does not exist"}]}}}}}},
        1, lambda ev: fails(ev)[0]["kind"] == "downstream_creation" and fails(ev)[0]["bridge"] == "site"
        and fails(ev)[0]["error"] == "lint job: chosen stage lint does not exist"),
    "canceled is not failed": ({
        f"{P}/pipelines/1": pipe(1, "canceled"),
        f"{P}/pipelines/1/jobs": [job(12, "build", "canceled")],
        f"{P}/pipelines/1/bridges": []},
        2, lambda ev: not fails(ev) and ev[-1]["result"] == "not_run" and ev[-1]["status"] == "canceled"),
    "timeout": ({f"{P}/pipelines/1": pipe(1, "running"),
                 f"{P}/pipelines/1/jobs": [job(13, "slow", "running")],
                 f"{P}/pipelines/1/bridges": []},
                3, lambda ev: ev[-1]["result"] == "timeout"),
    "unknown pipeline": ({}, 4, lambda ev: ev[-1]["result"] == "error"),
}

FAKE_GLAB = r'''#!/usr/bin/env python3
import json, os, sys
routes = json.load(open(os.environ["FAKE_GLAB_ROUTES"]))
a = sys.argv[1:]
if a[:2] == ["repo", "view"]:
    key = "repo view"
else:
    assert a[0] == "api" and a[1:3] == ["--hostname", "gl.example"], a
    key = [x for x in a[3:] if not x.startswith("-")][0].split("?")[0]
if key not in routes:
    sys.stderr.write("404 " + key + "\n"); sys.exit(1)
v = routes[key]
if isinstance(v, dict) and "__seq__" in v:
    counter = os.environ["FAKE_GLAB_ROUTES"] + "." + key.replace("/", "_")
    n = int(open(counter).read()) if os.path.exists(counter) else 0
    open(counter, "w").write(str(n + 1))
    v = v["__seq__"][min(n, len(v["__seq__"]) - 1)]
if key.endswith("/trace"):
    sys.stdout.write(v)
elif isinstance(v, list) and v and isinstance(v[0], list):  # pages
    assert "--paginate" in a, "multi-page endpoint read without --paginate"
    sys.stdout.write("".join(json.dumps(page) for page in v))
else:
    sys.stdout.write(json.dumps(v))
'''


def main():
    failures = 0
    with tempfile.TemporaryDirectory() as tmp:
        fake = os.path.join(tmp, "glab")
        with open(fake, "w") as f:
            f.write(FAKE_GLAB)
        os.chmod(fake, 0o755)
        env = dict(os.environ, PATH=tmp + os.pathsep + os.environ["PATH"],
                   GEOLAB_POLL_SECONDS="0.01",
                   GEOLAB_TIMEOUT_SECONDS="3")
        for i, (name, (routes, code, check)) in enumerate(SCENARIOS.items()):
            env["FAKE_GLAB_ROUTES"] = routes_file = os.path.join(tmp, f"routes{i}.json")
            with open(routes_file, "w") as f:
                json.dump({**BASE, **routes}, f)
            r = subprocess.run([sys.executable, os.path.join(HERE, "geolab-pipeline-watch.py"),
                                "1", "--session", "sess-1"], capture_output=True, text=True, env=env)
            try:
                events = [json.loads(l) for l in r.stdout.splitlines()]
                ok = r.returncode == code and bool(check(events)) and events[-1]["exit_code"] == code
            except (ValueError, KeyError, IndexError, TypeError) as e:
                ok = False
                print(f"  {type(e).__name__}: {e}")
            failures += not ok
            print(f"{'ok  ' if ok else 'FAIL'} {name}")
            if not ok:
                print(f"  exit {r.returncode} (want {code})\n{r.stdout}{r.stderr}")
        bad = dict(env, GEOLAB_POLL_SECONDS="soon")
        r = subprocess.run([sys.executable, os.path.join(HERE, "geolab-pipeline-watch.py")],
                           capture_output=True, text=True, env=bad)
        ok = r.returncode == 4 and "Traceback" not in r.stderr and "not a number" in r.stderr
        failures += not ok
        print(f"{'ok  ' if ok else 'FAIL'} a bad GEOLAB_POLL_SECONDS is a warning, not a traceback")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())

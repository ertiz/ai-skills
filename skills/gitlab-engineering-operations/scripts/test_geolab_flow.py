#!/usr/bin/env python3
"""Offline self-check for geolab-flow.py. Works only inside temporary directories;
never reads or writes the real ~/.config. Run: python3 scripts/test_geolab_flow.py
"""
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
IDS = ["git-flow", "github-flow", "gitlab-flow", "trunk-based", "feature-branch", "forking",
       "oneflow", "release-flow", "environment-branching", "scaled-trunk-based"]
results = []


def check(name, cond, detail=""):
    results.append(bool(cond))
    print(f"{'ok  ' if cond else 'FAIL'} {name}" + ("" if cond else f"\n  {detail}"))


def main():
    with tempfile.TemporaryDirectory() as tmp:
        proj, cfg = os.path.join(tmp, "proj"), os.path.join(tmp, "cfg")
        os.makedirs(proj)
        env = dict(os.environ, XDG_CONFIG_HOME=cfg, HOME=tmp)  # HOME: keep legacy lookup in tmp
        gfile = os.path.join(cfg, "geolab", "flow.md")
        pfile = os.path.join(proj, ".geolab", "flow.md")

        def run(*args):
            r = subprocess.run([sys.executable, os.path.join(HERE, "geolab-flow.py"), *args],
                               capture_output=True, text=True, env=env)
            return r.returncode, r.stdout, r.stderr

        P = ("--project-dir", proj)

        c, out, _ = run("validate-catalog")
        check("catalog is valid", c == 0, out)
        c, out, _ = run("list")
        check("list shows exactly the 10 ids in order", [l.split()[0] for l in out.splitlines()] == IDS, out)
        for sid in IDS:
            c, out, _ = run("show", sid)
            path = out.strip().splitlines()[-1].split(": ", 1)[-1] if out.strip() else ""
            check(f"show {sid} points at an existing diagram", c == 0 and os.path.isfile(path), path)
        check("show rejects an unknown id", run("show", "nope")[0] == 1)
        opened = os.path.join(tmp, "opened")
        fake = os.path.join(tmp, "fake-browser")
        open(fake, "w").write(f'#!/bin/sh\necho "$1" > "{opened}"\n')
        os.chmod(fake, 0o755)
        env["BROWSER"] = fake + " %s"
        c, out, _ = run("show", "forking", "--open")
        url = open(opened).read().strip() if os.path.exists(opened) else ""
        check("show --open hands the diagram to the browser",
              c == 0 and url.startswith("file://") and url.endswith("/catalog/diagrams/forking-workflow.html"), url)
        os.remove(opened) if os.path.exists(opened) else None
        run("show", "forking")
        check("show without --open opens nothing", not os.path.exists(opened))
        del env["BROWSER"]

        c, out, _ = run("status", *P)
        check("fresh state has no active workflow", c == 0 and "active: none" in out, out)

        c, out, err = run("set", "git-flow", "--global")
        check("set without --write only previews",
              c == 0 and "id: git-flow" in out and "PREVIEW ONLY" in err and not os.path.exists(gfile))
        check("set needs a scope", run("set", "git-flow")[0] == 2)
        check("set rejects an unknown id", run("set", "nope", "--global", "--write")[0] == 1
              and not os.path.exists(gfile))

        c, out, _ = run("set", "git-flow", "--global", "--write")
        check("set --global --write creates the global file", c == 0 and os.path.isfile(gfile), out)
        text = open(gfile).read() if os.path.isfile(gfile) else ""
        check("generated file has frontmatter and required sections",
              all(k in text for k in ("id: git-flow", "scope: global", "catalog_version: 1.0.0",
                                      "## Working principles", "## Flow", "## Boundaries")))
        c, out, _ = run("status", *P)
        check("global applies when no project config", "active: git-flow" in out, out)

        run("set", "gitlab-flow", "--project", *P, "--write")
        c, out, _ = run("status", *P)
        check("project config overrides global",
              os.path.isfile(pfile) and "active: gitlab-flow" in out and "global: git-flow" in out, out)
        check("setting the project did not touch the global file", open(gfile).read() == text)

        c, _, err = run("set", "trunk-based", "--project", *P, "--write")
        check("existing config is not replaced without --force",
              c == 1 and "id: gitlab-flow" in open(pfile).read(), err)
        c, _, _ = run("set", "trunk-based", "--project", *P, "--write", "--force")
        check("--force replaces it", c == 0 and "id: trunk-based" in open(pfile).read())

        c, _, err = run("unset", "--project", *P)
        check("unset without --write only previews", c == 0 and os.path.isfile(pfile) and "PREVIEW" in err)
        run("unset", "--project", *P, "--write")
        run("unset", "--global", "--write")
        c, out, _ = run("status", *P)
        check("unset --write removes both; nothing active again",
              not os.path.exists(pfile) and not os.path.exists(gfile) and "active: none" in out, out)

        legacy = os.path.join(proj, ".claude", "flow", "geolab-project.md")
        os.makedirs(os.path.dirname(legacy))
        open(legacy, "w").write("`git-flow`\n")
        c, out, _ = run("status", *P)
        check("legacy file is reported but not active", "legacy file found" in out and "active: none" in out, out)
    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())

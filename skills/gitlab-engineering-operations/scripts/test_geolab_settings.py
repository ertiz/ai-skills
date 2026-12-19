#!/usr/bin/env python3
"""Offline self-check for geolab-settings.py. Works only inside temporary directories;
never reads the real ~/.config. Run: python3 scripts/test_geolab_settings.py
"""
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
results = []


def check(name, cond, detail=""):
    results.append(bool(cond))
    print(f"{'ok  ' if cond else 'FAIL'} {name}" + ("" if cond else f"\n  {detail}"))


def main():
    with tempfile.TemporaryDirectory() as tmp:
        env = dict(os.environ, XDG_CONFIG_HOME=os.path.join(tmp, "cfg"))
        proj = os.path.join(tmp, "proj")
        os.makedirs(proj)

        def run(script, *args):
            r = subprocess.run([sys.executable, os.path.join(HERE, script), *args, "--project-dir", proj],
                               capture_output=True, text=True, env=env)
            return r.returncode, r.stdout + r.stderr

        def status():
            return run("geolab-settings.py", "status")[1]

        out = status()
        check("no flow: release off, automerge off", "release: off" in out and "automerge: off" in out, out)
        check("no .geolab/: work items and wiki shown as off",
              "workitems: off (no .geolab/)" in out and "wiki: off (no .geolab/)" in out, out)

        run("geolab-flow.py", "set", "github-flow", "--project", "--write")
        check("flow without releases keeps release off", "release: off" in status(), status())

        code, out = run("geolab-flow.py", "set", "git-flow", "--project", "--write", "--force")
        check("flow set reports releases built in", code == 0 and "releases built in: yes" in out, out)
        check("flow with releases turns release on", "release: on (default, flow git-flow" in status(), status())

        code, out = run("geolab-settings.py", "release", "off")
        check("on/off previews without --write",
              code == 0 and "PREVIEW ONLY" in out and not os.path.exists(os.path.join(proj, ".geolab", "release.md")), out)

        run("geolab-settings.py", "release", "off", "--write")
        check("explicit release off beats the flow default", "release: off (.geolab/release.md)" in status(), status())

        run("geolab-settings.py", "automerge", "on", "--write", "--reason", "no CI")
        out = status()
        check("automerge on is recorded", "automerge: on (.geolab/automerge.md)" in out, out)
        run("geolab-settings.py", "automerge", "off", "--write", "--reason", "flaky\nmanage: on")
        check("a reason with a newline cannot rewrite the setting",
              "automerge: off (.geolab/automerge.md)" in status(), status())

        code, _ = run("geolab-settings.py", "automerge", "maybe")
        check("bad value is a usage error", code == 2)

        apath = os.path.join(proj, ".geolab", "automerge.md")
        with open(apath, "a", encoding="utf-8") as f:
            f.write("\nnote: keep me\n")
        r = subprocess.run([sys.executable, os.path.join(HERE, "geolab-settings.py"), "automerge", "on",
                            "--write", f"--project-dir={proj}"], capture_output=True, text=True, env=env)
        check("--project-dir=DIR is accepted", r.returncode == 0, r.stdout + r.stderr)
        check("a toggle keeps notes in the setting file", "note: keep me" in open(apath).read(), open(apath).read())

        r = subprocess.run([sys.executable, os.path.join(HERE, "geolab-settings.py"), "status",
                            "--project-dir", os.path.join(tmp, "typo")], capture_output=True, text=True, env=env)
        check("a missing --project-dir is refused, nothing created",
              r.returncode == 1 and not os.path.exists(os.path.join(tmp, "typo")), r.stdout + r.stderr)

        with open(os.path.join(proj, ".geolab", "flow.md"), "w", encoding="utf-8") as f:
            f.write("# notes\nid: not-a-strategy\n")
        check("id outside the frontmatter is not taken as the workflow",
              "not-a-strategy" not in status() and "flow: custom" in status(), status())

    print(f"\n{sum(results)}/{len(results)} checks passed")
    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Offline self-check for install.sh. Copies the checkout and uses a throwaway HOME, so the
real installation and this checkout are never touched. Run: python3 scripts/test_install.py
"""
import glob
import os
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
results = []


def check(name, cond, detail=""):
    results.append(bool(cond))
    print(f"{'ok  ' if cond else 'FAIL'} {name}" + ("" if cond else f"\n  {detail}"))


def main():
    with tempfile.TemporaryDirectory() as tmp:
        tmp = os.path.realpath(tmp)
        src, home = os.path.join(tmp, "src"), os.path.join(tmp, "home")
        os.makedirs(home)
        os.makedirs(src)
        for name in ("SKILL.md", "install.sh"):
            shutil.copy(os.path.join(ROOT, name), src)
        for name in ("commands", "scripts", "catalog"):
            shutil.copytree(os.path.join(ROOT, name), os.path.join(src, name))
        env = dict(os.environ, HOME=home, XDG_CONFIG_HOME=os.path.join(home, ".config"))

        def install(*args):
            r = subprocess.run(["bash", os.path.join(src, "install.sh"), *args],
                               capture_output=True, text=True, env=env, stdin=subprocess.DEVNULL)
            return r.returncode, r.stdout + r.stderr

        cmds = os.path.join(home, ".claude", "commands")
        n = len(glob.glob(os.path.join(src, "commands", "*.md")))
        code, out = install("--global")
        check("global install links the skill and every command",
              code == 0 and os.path.islink(os.path.join(home, ".claude", "skills", "gitlab-engineering-operations"))
              and len(glob.glob(os.path.join(cmds, "geolab*.md"))) == n, out)
        rec = os.path.join(src, ".geolab-install")
        check("the install mode is recorded", os.path.exists(rec) and "mode: global" in open(rec).read())

        os.symlink(os.path.join(src, "commands", "geolab-gone.md"), os.path.join(cmds, "geolab-gone.md"))
        os.symlink("/elsewhere/geolab-mine.md", os.path.join(cmds, "geolab-mine.md"))
        code, out = install("--global")
        check("a link to a removed command is dropped", not os.path.lexists(os.path.join(cmds, "geolab-gone.md")), out)
        check("a link that points elsewhere is kept", os.path.lexists(os.path.join(cmds, "geolab-mine.md")), out)

        with open(os.path.join(cmds, "notes.md"), "w") as f:
            f.write("mine")
        code, out = install("--uninstall")
        check("uninstall removes the skill and command links",
              code == 0 and not os.path.lexists(os.path.join(home, ".claude", "skills", "gitlab-engineering-operations"))
              and not [p for p in glob.glob(os.path.join(cmds, "geolab*.md")) if "mine" not in p], out)
        check("uninstall leaves other files and foreign links alone",
              os.path.exists(os.path.join(cmds, "notes.md")) and os.path.lexists(os.path.join(cmds, "geolab-mine.md")), out)

    print(f"\n{sum(results)}/{len(results)} checks passed")
    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())

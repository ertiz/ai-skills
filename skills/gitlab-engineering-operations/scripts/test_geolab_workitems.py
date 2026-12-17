#!/usr/bin/env python3
"""Offline self-check for geolab-workitems.py. Works only inside a temporary directory.
Run: python3 scripts/test_geolab_workitems.py
"""
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
START, END = "<!-- geolab:workitems:start -->", "<!-- geolab:workitems:end -->"
results = []


def check(name, cond, detail=""):
    results.append(bool(cond))
    print(f"{'ok  ' if cond else 'FAIL'} {name}" + ("" if cond else f"\n  {detail}"))


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def main():
    with tempfile.TemporaryDirectory() as proj:
        state = os.path.join(proj, ".geolab", "workitems.md")
        agents, claude = os.path.join(proj, "AGENTS.md"), os.path.join(proj, "CLAUDE.md")

        def run(*args):
            r = subprocess.run([sys.executable, os.path.join(HERE, "geolab-workitems.py"), *args,
                                "--project-dir", proj], capture_output=True, text=True)
            return r.returncode, r.stdout, r.stderr

        c, out, _ = run("status")
        check("status without .geolab/ reports not active", c == 0 and "not active" in out, out)

        os.makedirs(os.path.join(proj, ".geolab"))
        c, out, _ = run("status")
        check("active project without a state file is on by default",
              "manage work items: on (default" in out, out)
        check("status reports the missing instruction block", "AGENTS.md missing" in out, out)

        c, _, err = run("off")
        check("off without --write only previews",
              c == 0 and "PREVIEW ONLY" in err and not os.path.exists(state), err)

        with open(agents, "w", encoding="utf-8") as f:
            f.write("# Project rules\n\nKeep this line.\n")
        with open(claude, "w", encoding="utf-8") as f:
            f.write("")
        c, out, _ = run("off", "--write", "--reason", "client  repo,\nno issues")
        check("off --write writes the state file", c == 0 and "manage: off" in read(state), out)
        check("reason is stored on one line", "reason: client repo, no issues\n" in read(state), read(state))
        check("off block lands in every existing instruction file",
              all("management: **off**" in read(p) for p in (agents, claude)), read(agents))
        check("text outside the markers is kept",
              read(agents).startswith("# Project rules\n\nKeep this line.\n\n" + START), read(agents))
        c, out, _ = run("status")
        check("status reports off, its reason, and a current block",
              "manage work items: off" in out and "client repo" in out and "AGENTS.md current" in out, out)

        with open(state, "a", encoding="utf-8") as f:
            f.write("bugs: label=hata\n")
        run("on", "--write")
        run("on", "--write")
        text = read(agents)
        check("on twice leaves exactly one block", text.count(START) == 1 and text.count(END) == 1, text)
        check("on replaces the off block", "management: **on**" in text and "**off**" not in text, text)
        check("on block carries the wiki trigger", "geolab-wiki.py" in text and "section 3.10" in text, text)
        check("on drops the reason and keeps the filter mapping",
              "manage: on" in read(state) and "reason:" not in read(state)
              and "bugs: label=hata" in read(state), read(state))

        check("on block states the closing rules",
              all(w in text for w in ("default branch", "own closing rule", "unticked", "Status mapping")), text)
        check("a new state file offers the status mapping and closing sections",
              "## Status mapping" in read(state) and "## Closing" in read(state), read(state))
        with open(state, "a", encoding="utf-8") as f:
            f.write("non-default-merge: close\n")
        run("off", "--write")
        run("on", "--write")
        check("the closing preference survives off and on",
              "non-default-merge: close\n" in read(state), read(state))

        # A block written before the closing rules existed must be reported, not trusted.
        old = text.split("- MR opened or merged:")[0] + "- MR opened or merged: update the linked item; " \
            "close what the merge completes, comment on the rest.\n" + END + "\n"
        with open(agents, "w", encoding="utf-8") as f:
            f.write(old)
        c, out, _ = run("status")
        check("status reports a block from the previous version as stale", "AGENTS.md stale" in out, out)

        with open(agents, "w", encoding="utf-8") as f:
            f.write(text.replace("Before work:", "Before any work:"))
        c, out, _ = run("status")
        check("status reports an edited block as stale", "AGENTS.md stale" in out, out)

        check("unknown subcommand is a usage error", run("list")[0] == 2)

    print(f"\n{sum(results)}/{len(results)} checks passed")
    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())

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
        check("the block tells other agents where the skill and commands are",
              "~/.agents/skills/" in read(agents) and "commands/geolab-<name>.md" in read(agents), read(agents))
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
        check("on block drafts the wiki before the release merge and tag",
              "before the merge to the default branch and the tag" in text, text)
        check("on drops the reason and keeps the filter mapping",
              "manage: on" in read(state) and "reason:" not in read(state)
              and "bugs: label=hata" in read(state), read(state))

        check("on block states the closing rules",
              all(w in text for w in ("default branch", "own closing rule", "unticked", "Status mapping")), text)
        check("a new state file offers the status mapping and closing sections",
              "## Status mapping" in read(state) and "## Closing" in read(state), read(state))
        check("on block states the label and plan-milestone rules",
              all(w in text for w in ("type label", "## Labels", "one per phase", "as its step starts")), text)
        check("a new state file offers the labels section", "## Labels" in read(state), read(state))
        with open(state, "a", encoding="utf-8") as f:
            f.write("non-default-merge: close\n")
        run("off", "--write")
        run("on", "--write")
        check("the closing preference survives off and on",
              "non-default-merge: close\n" in read(state), read(state))
        run("off", "--write")
        check("off block offers milestone tracking after plan approval",
              "approves a plan" in read(os.path.join(os.path.dirname(state), "..", "AGENTS.md")),
              read(os.path.join(os.path.dirname(state), "..", "AGENTS.md")))
        run("on", "--write")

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

        # A lost end marker must not let the next run swallow the user's text after it.
        broken = START + "\nold block\n\n# Build rules\nKEEP ME\n"
        with open(agents, "w", encoding="utf-8") as f:
            f.write(broken)
        c, _, err = run("on", "--write")
        check("a lone start marker is refused and the file is left alone",
              c != 0 and "markers" in err and read(agents) == broken, err + read(agents))
        with open(agents, "w", encoding="utf-8") as f:
            f.write(text + "\n" + text)
        c, _, err = run("off", "--write")
        check("a duplicated block is refused", c != 0 and "markers" in err, err)
        with open(agents, "w", encoding="utf-8") as f:
            f.write(text)

        # A BOM must not hide the state or let `on` wipe the user's sections.
        run("off", "--write")
        with open(state, "a", encoding="utf-8") as f:
            f.write("non-default-merge: keep-open\n")
        with open(state, "rb") as f:
            raw = f.read()
        with open(state, "wb") as f:
            f.write(b"\xef\xbb\xbf" + raw)
        c, out, _ = run("status")
        check("a BOM state file is still read", "manage work items: off" in out, out)
        run("on", "--write")
        check("on keeps the user's sections of a BOM state file",
              "non-default-merge: keep-open" in read(state) and "manage: on" in read(state), read(state))

    # A project with only CLAUDE.md still gets AGENTS.md, which Codex and Cursor read.
    with tempfile.TemporaryDirectory() as proj:
        with open(os.path.join(proj, "CLAUDE.md"), "w", encoding="utf-8") as f:
            f.write("# rules\n")
        os.makedirs(os.path.join(proj, ".geolab"))
        subprocess.run([sys.executable, os.path.join(HERE, "geolab-workitems.py"), "on", "--write",
                        "--project-dir", proj], capture_output=True, text=True)
        check("AGENTS.md is written even when only CLAUDE.md exists",
              all(START in (read(os.path.join(proj, f)) or "") for f in ("AGENTS.md", "CLAUDE.md")))

    # Run from inside the wiki clone: files must land in the project, not the clone.
    with tempfile.TemporaryDirectory() as proj:
        proj = os.path.realpath(proj)
        clone = os.path.join(proj, ".geolab", "wiki")
        os.makedirs(clone)
        subprocess.run(["git", "init", "-q"], cwd=proj, check=True)
        subprocess.run(["git", "init", "-q"], cwd=clone, check=True)
        r = subprocess.run([sys.executable, os.path.join(HERE, "geolab-workitems.py"), "on", "--write"],
                           cwd=clone, capture_output=True, text=True)
        check("run inside the wiki clone writes to the project",
              r.returncode == 0 and os.path.exists(os.path.join(proj, "AGENTS.md"))
              and not os.path.exists(os.path.join(clone, "AGENTS.md")), r.stdout + r.stderr)

    print(f"\n{sum(results)}/{len(results)} checks passed")
    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())

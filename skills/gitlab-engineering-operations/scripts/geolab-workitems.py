#!/usr/bin/env python3
"""Deterministic file operations behind /geolab:workitems. Reads and writes the project's
work-item management state and the instruction block agents read at session start.
Never touches git history or GitLab.

Usage:
  geolab-workitems.py status [--project-dir DIR]
  geolab-workitems.py on     [--project-dir DIR] [--write]
  geolab-workitems.py off    [--project-dir DIR] [--write] [--reason TEXT]

`on` and `off` only preview unless --write is given.

geolab is active in a project when <project-dir>/.geolab/ exists. In an active project
work-item management is ON unless .geolab/workitems.md says `manage: off`; a missing
file means on. `on`/`off` create .geolab/ and therefore activate geolab.

Files (project-dir defaults to the git top level):
  <project-dir>/.geolab/workitems.md              state, plus optional filter mapping,
                                                  status mapping, and closing preference
  <project-dir>/AGENTS.md, CLAUDE.md, GEMINI.md   instruction block between the markers;
                                                  every file that exists is updated,
                                                  AGENTS.md is created when none exists

Exit: 0 ok | 1 refused | 2 usage.
"""
import datetime
import os
import re
import subprocess
import sys

START, END = "<!-- geolab:workitems:start -->", "<!-- geolab:workitems:end -->"
BLOCK_RE = re.compile(re.escape(START) + r".*?" + re.escape(END), re.S)
INSTRUCTION_FILES = ("AGENTS.md", "CLAUDE.md", "GEMINI.md")

BLOCK_ON = f"""{START}
## geolab work items

Work-item management: **on** (state: `.geolab/workitems.md`; change it with
`/geolab:workitems:on` and `/geolab:workitems:off`).

Agents working in this repository manage GitLab work items without being asked. Load the
`gitlab-engineering-operations` skill and follow its section 3.9. The short form:

- Before work: search open work items, reuse one or create one, link the MR with `Closes #n`.
- Every review or audit finding, deferred task, and decision left to the user becomes a work item.
- MR opened or merged: update the linked item; tick the acceptance-criteria boxes the merge
  satisfies, with evidence; comment on what remains.
- Closing: an item's own closing rule comes first. If it says the MR does not close it or the
  owner closes it, do not close: comment the evidence and report the item as pending.
- GitLab applies `Closes #n` only on a merge to the default branch. For any other target branch
  follow `## Closing` in `.geolab/workitems.md` (close by hand with evidence, or keep open until
  the release); if nothing says, ask.
- Never close an item with an unticked acceptance-criteria box unless that criterion was
  formally descoped.
- In review / blocked: use the project's status or label (`## Status mapping`); if there is
  none, comment instead of creating a label.
- Pipeline failure: new root cause, new item; known root cause, comment on the existing item.
- Plan documents: map each step to a work item.
- Subagents report findings; the parent agent files them.
- End each round of work with a reconciliation line: opened, updated, closed, pending.
- Version tag on the default branch, or a milestone you closed: unless `.geolab/wiki.md` says
  `manage: off`, draft the wiki update, open the preview, and ask before publishing
  (section 3.10, `scripts/geolab-wiki.py`).
- Without asking: create, comment, label, assign to yourself, link, set an existing milestone,
  change status, tick a met acceptance-criteria box, close what your own merged MR completes.
  Ask first: closing or reopening items someone else opened, deleting, any other edit of another
  author's description, creating or changing milestones, bulk edits.
- This repository's own label, type, milestone, and language conventions override the geolab taxonomy.
{END}"""

BLOCK_OFF = f"""{START}
## geolab work items

Work-item management: **off** (state: `.geolab/workitems.md`; change it with
`/geolab:workitems:on` and `/geolab:workitems:off`).

Agents working in this repository do not create, update, or close GitLab work items unless
the user asks for it in the current task. They may read work items, and they list in their
final report what they would otherwise have filed.
{END}"""

STATE_TEMPLATE = """---
manage: {mode}
updated: {date}
{reason}---

# geolab work-item management

`manage: on` (or no file at all): agents manage work items without asking, following
section 3.9 of the gitlab-engineering-operations skill. `manage: off`: they only read.
Change it with `/geolab:workitems:on` and `/geolab:workitems:off`.

## Filter mapping

<!-- Optional. Map `/geolab:workitems:list --filter=` names onto this project's own labels
when it does not use the geolab taxonomy, one per line, for example:
bugs: label=hata
deferred: label=ertelenen-bulgu
-->

## Status mapping

<!-- Optional. Labels this project uses for work-item states, one per line, for example:
in-review: label=incelemede
blocked: label=engelli
Without a mapping or a matching label, agents comment instead of creating a label.
-->

## Closing

<!-- Optional. GitLab applies `Closes #n` only when an MR merges into the default branch.
Say what a merge into any other branch (for example `dev`) means for the linked item:
non-default-merge: close       (the merge completes it; the agent closes it by hand with evidence)
non-default-merge: keep-open   (it stays open until the release reaches the default branch)
An item's own closing rule always comes first.
-->
"""


class Refused(Exception):
    pass


def project_dir(opt):
    if opt:
        return os.path.abspath(opt)
    r = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True)
    if r.returncode != 0:
        raise Refused("not inside a git repository; pass --project-dir DIR")
    return r.stdout.strip()


def read(path):
    try:
        with open(path, encoding="utf-8") as f:
            return f.read()
    except OSError:
        return None


def frontmatter(text):
    """Key/value pairs of the leading `---` block; {} when there is none."""
    out = {}
    lines = (text or "").splitlines()
    if lines[:1] != ["---"]:
        return out
    for line in lines[1:]:
        if line == "---":
            break
        key, sep, value = line.partition(":")
        if sep:
            out[key.strip()] = value.strip()
    return out


def state(pdir):
    """(mode, source, reason). Anything other than an explicit `off` is on."""
    fm = frontmatter(read(os.path.join(pdir, ".geolab", "workitems.md")))
    if not fm:
        return "on", "default, no .geolab/workitems.md", ""
    mode = "off" if fm.get("manage", "").lower() == "off" else "on"
    return mode, ".geolab/workitems.md", fm.get("reason", "")


def new_state(old, mode, reason):
    """State file text: only the frontmatter is rewritten, so the filter mapping survives."""
    reason_line = f"reason: {' '.join(reason.split())}\n" if reason and mode == "off" else ""
    head = STATE_TEMPLATE.format(mode=mode, date=datetime.date.today().isoformat(), reason=reason_line)
    if old and old.startswith("---\n") and "\n---\n" in old[4:]:
        return head.split("\n---\n", 1)[0] + "\n---\n" + old[4:].split("\n---\n", 1)[1]
    return head


def with_block(text, block):
    """Instruction file text with exactly one block; text outside the markers is untouched."""
    if text is None:
        return block + "\n"
    if BLOCK_RE.search(text):
        return BLOCK_RE.sub(lambda _: block, text, count=1)
    return text.rstrip("\n") + ("\n\n" if text.strip() else "") + block + "\n"


def instruction_files(pdir):
    found = [f for f in INSTRUCTION_FILES if os.path.exists(os.path.join(pdir, f))]
    return found or ["AGENTS.md"]


def cmd_status(a):
    pdir = project_dir(a["project_dir"])
    if not os.path.isdir(os.path.join(pdir, ".geolab")):
        print(f"geolab: not active in {pdir} (no .geolab/; run /geolab:init or /geolab:workitems:on)")
        print("manage work items: n/a")
        return
    mode, source, reason = state(pdir)
    print(f"geolab: active in {pdir}")
    print(f"manage work items: {mode} ({source})" + (f" reason: {reason}" if reason else ""))
    want = BLOCK_ON if mode == "on" else BLOCK_OFF
    for name in instruction_files(pdir):
        text = read(os.path.join(pdir, name))
        found = BLOCK_RE.search(text or "")
        block = "current" if found and found.group(0) == want else "stale" if found else "missing"
        print(f"instruction block: {name} {block}")


def cmd_switch(a):
    pdir = project_dir(a["project_dir"])
    mode = a["cmd"]
    spath = os.path.join(pdir, ".geolab", "workitems.md")
    writes = [(spath, new_state(read(spath), mode, a["reason"]))]
    for name in instruction_files(pdir):
        path = os.path.join(pdir, name)
        writes.append((path, with_block(read(path), BLOCK_ON if mode == "on" else BLOCK_OFF)))
    if not a["write"]:
        print(f"PREVIEW ONLY. Would set work-item management {mode} and write:", file=sys.stderr)
        for path, _ in writes:
            print(f"  {path}" + ("" if os.path.exists(path) else " (new)"), file=sys.stderr)
        print(f"\nInstruction block:\n{BLOCK_ON if mode == 'on' else BLOCK_OFF}\n", file=sys.stderr)
        print("Nothing written. After the user confirms, repeat with --write.", file=sys.stderr)
        return
    os.makedirs(os.path.dirname(spath), exist_ok=True)
    for path, text in writes:
        # Re-read: two names may be one file (CLAUDE.md symlinked to AGENTS.md).
        if path != spath:
            text = with_block(read(path), BLOCK_ON if mode == "on" else BLOCK_OFF)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
        print(f"wrote {path}")
    print(f"work-item management: {mode}")


def main(argv):
    a = {"project_dir": None, "write": False, "reason": ""}
    rest, it = [], iter(argv)
    for x in it:
        if x in ("--project-dir", "--reason"):
            value = next(it, None)
            if value is None:
                rest.append(None)
            a[x[2:].replace("-", "_")] = value
        elif x.startswith("--reason="):
            a["reason"] = x.split("=", 1)[1]
        elif x == "--write":
            a["write"] = True
        else:
            rest.append(x)
    if len(rest) != 1 or rest[0] not in ("status", "on", "off"):
        print(__doc__, file=sys.stderr)
        return 2
    a["cmd"] = rest[0]
    try:
        (cmd_status if a["cmd"] == "status" else cmd_switch)(a)
    except Refused as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

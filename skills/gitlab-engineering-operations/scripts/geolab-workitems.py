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
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from geolab_common import Refused, frontmatter, manage, one_line, project_dir, read, split_flags, with_body  # noqa: E402

START, END = "<!-- geolab:workitems:start -->", "<!-- geolab:workitems:end -->"
BLOCK_RE = re.compile(re.escape(START) + r".*?" + re.escape(END), re.S)
INSTRUCTION_FILES = ("AGENTS.md", "CLAUDE.md", "GEMINI.md")

BLOCK_ON = f"""{START}
## geolab work items

Work-item management: **on** (state: `.geolab/workitems.md`; change it with
`/geolab:workitems:on` and `/geolab:workitems:off`).

Agents working in this repository manage GitLab work items without being asked. Load the
`gitlab-engineering-operations` skill (also called geolab; its `SKILL.md` is installed under
`~/.agents/skills/`, `~/.claude/skills/`, or this project's `.agents/skills/`) and follow its
section 3.9. A `/geolab:<name>` command is the file `commands/geolab-<name>.md` next to
`SKILL.md` (colons become dashes); agents without slash commands read and follow that file.
The short form:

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
- In progress: assign yourself and comment the branch. In review / blocked: use the project's
  status or label (`## Status mapping`); if there is none, comment instead of creating a label.
- Release: one approval, after the preview, for the merge to the default branch, the tag, the
  Release record, and the wiki, even when the user ran `/geolab:release`.
- Pipeline failure: new root cause, new item; known root cause, comment on the existing item.
- Labels: before the first create, read the project's labels. Give every item a type label (and
  area/priority when clear). No usable set: before the first item, propose a minimal one and wait;
  create the labels on approval, then the item with them; record the answer in `## Labels` of
  `.geolab/workitems.md`.
- Plan approved: say it will be built with milestones, one per phase, and ask whether to create
  every phase's work items now or each one as its step starts (section 3.5). Plan documents: map
  each step to a work item.
- Subagents report findings; the parent agent files them.
- End each round of work with a reconciliation line: opened, updated, closed, pending.
- Release you prepare: unless `.geolab/wiki.md` says `manage: off`, draft the wiki pages on the
  release candidate before the merge to the default branch and the tag, preview them, and ask
  one approval for merge, tag, Release, and wiki; publish right after the tag (section 3.10,
  `scripts/geolab-wiki.py`).
  Wiki off: ask at that point whether to create the pages. A version tag made elsewhere, or a
  milestone you closed: draft the wiki update, preview, ask before publishing.
- Releases and automerge: read `scripts/geolab-settings.py status` (skill directory). Release
  on: propose a release when a milestone's scope is merged. Automerge on: merge MRs into the
  integration branch yourself (`--auto-merge` with a pipeline, at once without one); never the
  default branch. After a flow change, act on `releases built in` (section 12).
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

The rules are in the `gitlab-engineering-operations` skill (geolab; `SKILL.md` under
`~/.agents/skills/`, `~/.claude/skills/`, or `.agents/skills/`); `/geolab:<name>` is the file
`commands/geolab-<name>.md` there.

Agents working in this repository do not create, update, or close GitLab work items unless
the user asks for it in the current task. They may read work items, and they list in their
final report what they would otherwise have filed.

When the user approves a plan, ask whether to turn work items on (`/geolab:workitems:on`) and
track its phases as milestones; if yes, follow section 3.5 of the `gitlab-engineering-operations`
skill (work items for every phase now, or as each step starts).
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
in-progress: label=devam-ediyor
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

## Labels

<!-- Written by the agent when the project had no usable label set and it proposed one:
labels: created    (the user approved; agents label every item they create)
labels: declined   (agents create items without labels and do not ask again)
-->
"""


def state(pdir):
    """(mode, source, reason). Anything other than an explicit `off` is on."""
    fm = frontmatter(read(os.path.join(pdir, ".geolab", "workitems.md")))
    if not fm:
        return "on", "default, no .geolab/workitems.md", ""
    return manage(fm) or "on", ".geolab/workitems.md", fm.get("reason", "")


def new_state(old, mode, reason):
    """State file text: only the frontmatter is rewritten, so the filter mapping survives."""
    reason_line = f"reason: {one_line(reason)}\n" if one_line(reason) and mode == "off" else ""
    return with_body(old, STATE_TEMPLATE.format(mode=mode, date=datetime.date.today().isoformat(),
                                                reason=reason_line))


def with_block(text, block):
    """Instruction file text with exactly one block; text outside the markers is untouched."""
    if text is None:
        return block + "\n"
    starts, ends = text.count(START), text.count(END)
    if (starts, ends) not in ((0, 0), (1, 1)) or (starts and text.index(START) > text.index(END)):
        # A lone or repeated marker would make the replacement swallow the user's text.
        raise Refused(f"the instruction file has {starts} start and {ends} end markers; "
                      "fix them by hand (exactly one of each, start first), then run again")
    if BLOCK_RE.search(text):
        return BLOCK_RE.sub(lambda _: block, text, count=1)
    return text.rstrip("\n") + ("\n\n" if text.strip() else "") + block + "\n"


def instruction_files(pdir):
    """AGENTS.md always (Codex, Cursor, and most agents read it), plus CLAUDE.md / GEMINI.md
    when the project has them."""
    return ["AGENTS.md"] + [f for f in INSTRUCTION_FILES[1:] if os.path.exists(os.path.join(pdir, f))]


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
    flags, rest = split_flags(argv, ("--project-dir", "--reason"), ("--write",))
    a = {"project_dir": flags.get("--project-dir"), "write": flags.get("--write", False),
         "reason": flags.get("--reason") or ""}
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

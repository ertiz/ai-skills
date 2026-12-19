#!/usr/bin/env python3
"""Project settings behind /geolab:release on|off and /geolab:automerge on|off.

Usage:
  geolab-settings.py status                      [--project-dir DIR]
  geolab-settings.py release|automerge on|off    [--project-dir DIR] [--write] [--reason TEXT]

`on` and `off` only preview unless --write is given.

State files (project-dir defaults to the git top level):
  <project-dir>/.geolab/release.md     release management; with no file it follows the active
                                       workflow: on when the flow has releases built in
                                       (catalog field `releases`), otherwise off
  <project-dir>/.geolab/automerge.md   automerge into the integration branch; off with no file

Exit: 0 ok | 1 refused | 2 usage.
"""
import datetime
import importlib.util
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from geolab_common import Refused, frontmatter, manage, one_line, project_dir, read, split_flags, with_body  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("geolab_flow", os.path.join(HERE, "geolab-flow.py"))
flow = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(flow)

SETTINGS = ("release", "automerge")
STATE_TEMPLATE = """---
manage: {mode}
updated: {date}
{reason}---

# geolab {name}

{text}
"""
TEXT = {
    "release": "Release management for this project (section 3.7 of the gitlab-engineering-operations\n"
               "skill). Change it with `/geolab:release on` and `/geolab:release off`.",
    "automerge": "Automerge of MRs into the integration branch (section 12 of the\n"
                 "gitlab-engineering-operations skill). Change it with `/geolab:automerge on` and\n"
                 "`/geolab:automerge off`.",
}


def active_flow(pdir):
    """(strategy id or None, releases built in: True/False/None when unknown)."""
    for scope in ("project", "global"):
        sid = flow.read_id(flow.config_path(scope, pdir))
        if sid:
            s = next((x for x in flow.load_catalog()["strategies"] if x["id"] == sid), None)
            return sid, (s["releases"] if s else None)
    return None, None


def state(pdir, name):
    """(mode, source)."""
    path = os.path.join(pdir, ".geolab", f"{name}.md")
    mode = manage(frontmatter(read(path)))
    if mode:
        return mode, f".geolab/{name}.md"
    if name == "automerge":
        return "off", "default"
    sid, releases = active_flow(pdir)
    if releases is None:
        why = f"flow {sid} is custom; decide from its text" if sid else "no workflow selected"
        return "off", f"default, {why}"
    return ("on" if releases else "off"), f"default, flow {sid} {'has' if releases else 'has no'} releases built in"


def cmd_status(pdir):
    # Work items and wiki are owned by their own scripts; shown here so one call shows everything.
    active = os.path.isdir(os.path.join(pdir, ".geolab"))
    for name in ("workitems", "wiki"):
        if not active:
            print(f"{name}: off (no .geolab/)")
            continue
        mode = manage(frontmatter(read(os.path.join(pdir, ".geolab", f"{name}.md"))))
        print(f"{name}: {mode or 'on'} ({f'.geolab/{name}.md' if mode else 'default'})")
    for name in SETTINGS:
        mode, source = state(pdir, name)
        print(f"{name}: {mode} ({source})")
    sid, releases = active_flow(pdir)
    print(f"flow: {sid or 'none'}" + ("" if releases is None else f" (releases built in: {'yes' if releases else 'no'})"))


def cmd_set(pdir, name, mode, write, reason):
    path = os.path.join(pdir, ".geolab", f"{name}.md")
    body = with_body(read(path), STATE_TEMPLATE.format(
        mode=mode, date=datetime.date.today().isoformat(), name=name, text=TEXT[name],
        reason=f"reason: {one_line(reason)}\n" if one_line(reason) else ""))
    if not write:
        print(body)
        print(f"PREVIEW ONLY. Would write {path}", file=sys.stderr)
        return
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(body)
    print(f"wrote {path}\n{name}: {mode}")


def main(argv):
    flags, rest = split_flags(argv, ("--project-dir", "--reason"), ("--write",))
    if None in rest:
        return usage()
    opts = {"--project-dir": flags.get("--project-dir"), "--reason": flags.get("--reason") or ""}
    write = flags.get("--write", False)
    try:
        pdir = project_dir(opts["--project-dir"])
        if rest == ["status"]:
            cmd_status(pdir)
        elif len(rest) == 2 and rest[0] in SETTINGS and rest[1] in ("on", "off"):
            cmd_set(pdir, rest[0], rest[1], write, opts["--reason"])
        else:
            return usage()
    except (OSError, ValueError, KeyError) as e:
        print(f"error: cannot read the workflow catalog: {e}", file=sys.stderr)
        return 1
    except Refused as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    return 0


def usage():
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

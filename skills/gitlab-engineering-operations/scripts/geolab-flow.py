#!/usr/bin/env python3
"""Deterministic file operations behind /geolab:flow. Reads the strategy catalog and
reads/writes the Markdown workflow configuration. Never touches git or GitLab.

Usage:
  geolab-flow.py list
  geolab-flow.py show <strategy-id> [--open]     (--open also opens the HTML diagram in the browser)
  geolab-flow.py status            [--project-dir DIR]
  geolab-flow.py set <strategy-id> --global | --project [--project-dir DIR] [--write] [--force]
  geolab-flow.py unset             --global | --project [--project-dir DIR] [--write]
  geolab-flow.py validate-catalog

`set` and `unset` only preview unless --write is given. `set` refuses to replace an
existing configuration unless --force is also given. Ask the user before either flag.

Paths (agent-neutral):
  project  <project-dir>/.geolab/flow.md          (project-dir defaults to the git top level)
  global   ${XDG_CONFIG_HOME:-~/.config}/geolab/flow.md

Exit: 0 ok | 1 refused or invalid | 2 usage.
"""
import json
import os
import subprocess
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from geolab_common import Refused, frontmatter, project_dir, read  # noqa: E402

SKILL_DIR = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
CATALOG = os.path.join(SKILL_DIR, "catalog", "workflow-strategies.json")
EXPECTED_IDS = ["git-flow", "github-flow", "gitlab-flow", "trunk-based", "feature-branch",
                "forking", "oneflow", "release-flow", "environment-branching",
                "scaled-trunk-based"]
FIELDS = ["id", "name", "category", "maturity", "description", "advantages", "disadvantages",
          "working_principles", "linear_flow", "best_for", "watch_out", "diagram_file"]
# Pre-0.2.0 locations; reported by `status`, never written.
LEGACY = {"project": ".claude/flow/geolab-project.md", "global": "~/.claude/flow/geolab-global.md"}


def load_catalog():
    with open(CATALOG, encoding="utf-8") as f:
        return json.load(f)


def catalog_problems(cat):
    problems = []
    if cat.get("schema_version") != "1.0.0":
        problems.append(f"schema_version is {cat.get('schema_version')!r}, expected '1.0.0'")
    ids = [s.get("id") for s in cat.get("strategies", [])]
    if ids != EXPECTED_IDS:
        problems.append(f"strategy ids are {ids}, expected {EXPECTED_IDS}")
    for s in cat.get("strategies", []):
        if not isinstance(s.get("releases"), bool):
            problems.append(f"{s.get('id')}: `releases` must be true or false")
        missing = [k for k in FIELDS if not s.get(k)]
        if missing:
            problems.append(f"{s.get('id')}: missing {missing}")
        elif not os.path.isfile(diagram(s)):
            problems.append(f"{s['id']}: diagram not found: {diagram(s)}")
    return problems


def diagram(s):
    return os.path.join(SKILL_DIR, "catalog", s["diagram_file"])


def strategy(cat, sid):
    for s in cat["strategies"]:
        if s["id"] == sid:
            return s
    raise Refused(f"unknown strategy '{sid}'. Valid: {', '.join(x['id'] for x in cat['strategies'])}")


def config_path(scope, pdir=None):
    if scope == "project":
        return os.path.join(project_dir(pdir), ".geolab", "flow.md")
    base = os.environ.get("XDG_CONFIG_HOME") or os.path.expanduser("~/.config")
    return os.path.join(base, "geolab", "flow.md")


def bullets(items):
    return "\n".join(f"- {i}" for i in items)


def render(cat, s, scope, pdir):
    where = (f"Project-local configuration for `{os.path.basename(pdir)}`. It overrides the global "
             "geolab workflow selection for this repository only."
             if scope == "project" else
             "Global default for this user. A project-local `.geolab/flow.md` overrides it.")
    steps = "\n".join(f"{n}. {step}" for n, step in enumerate(s["linear_flow"], 1))
    return f"""---
id: {s['id']}
name: {s['name']}
category: {s['category']}
scope: {scope}
source: catalog
catalog_version: {cat['schema_version']}
---

# {s['name']} — geolab workflow configuration

{s['description']}

## Working principles

{bullets(s['working_principles'])}

## Flow

{steps}

## Watch out

{bullets(s['watch_out'])}

## Repository adaptation

<!-- Record how this repository maps onto the strategy: real branch names, protected
branches, merge method, release and tag conventions. The catalog is advisory; what is
written here and the repository's own rules win. -->

## Scope

{where}

## Boundaries

Selecting this workflow never renames or deletes branches, rewrites history, force-pushes,
changes branch protections, or deploys. Each of those needs explicit user authorization.

Diagram: `catalog/{s['diagram_file']}` in the skill directory.
"""


def read_id(path):
    """Strategy id of a config file: frontmatter `id:`, else first `code` word (hand-written files)."""
    text = read(path)
    if text is None:
        return None
    fm = frontmatter(text)
    if fm.get("id"):
        return fm["id"]
    for sid in EXPECTED_IDS:
        if f"`{sid}`" in text:
            return sid
    return "custom"


def cmd_list(cat, _):
    for s in cat["strategies"]:
        print(f"{s['id']:<24}{s['name']:<28}{s['category']}")


def cmd_show(cat, a):
    s = strategy(cat, a["arg"])
    print(f"{s['id']} — {s['name']} ({s['category']}, {s['maturity']})\n\n{s['description']}\n")
    for title, key in (("Working principles", "working_principles"), ("Flow", "linear_flow"),
                       ("Advantages", "advantages"), ("Disadvantages", "disadvantages"),
                       ("Best for", "best_for"), ("Watch out", "watch_out")):
        print(f"{title}:\n{bullets(s[key])}\n")
    path = diagram(s)
    print(f"Diagram (open in a browser): {path}")
    if a["open"]:
        import webbrowser
        from pathlib import Path
        if not webbrowser.open(Path(path).as_uri()):  # headless/SSH: the path above is the fallback
            print("could not open a browser; open the diagram path manually", file=sys.stderr)


def cmd_status(cat, a):
    try:
        pdir = project_dir(a["project_dir"])
    except Refused:
        pdir = None
    found = []
    for scope in ("project", "global"):
        if scope == "project" and not pdir:
            print("project: (not in a git repository)")
            continue
        path = config_path(scope, pdir)
        sid = read_id(path)
        found.append(sid)
        print(f"{scope}: {sid or '(none)'}  {path}")
        legacy = (os.path.join(pdir, LEGACY[scope]) if scope == "project"
                  else os.path.expanduser(LEGACY[scope]))
        if not sid and os.path.isfile(legacy):
            print(f"  legacy file found, not active: {legacy} (offer to move it to {path})")
    active = next((s for s in found if s), None)
    print(f"active: {active or 'none — no workflow selected; follow repository conventions and ask'}")


def cmd_set(cat, a):
    s = strategy(cat, a["arg"])
    pdir = project_dir(a["project_dir"]) if a["scope"] == "project" else None
    path = config_path(a["scope"], pdir)
    body = render(cat, s, a["scope"], pdir)
    exists = os.path.exists(path)
    if not a["write"]:
        print(body)
        print(f"PREVIEW ONLY. Would {'REPLACE' if exists else 'create'} {path}", file=sys.stderr)
        return
    if exists and not a["force"]:
        raise Refused(f"{path} already exists ({read_id(path)}). Confirm with the user, then add --force.")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(body)
    print(f"wrote {path} ({s['id']}, {a['scope']})")
    # The agent acts on this line: section 12 "Releases and the workflow".
    print(f"releases built in: {'yes' if s['releases'] else 'no'}")


def cmd_unset(cat, a):
    path = config_path(a["scope"], a["project_dir"])
    if not os.path.exists(path):
        print(f"nothing to remove: {path}")
    elif not a["write"]:
        print(f"PREVIEW ONLY. Would remove {path} ({read_id(path)})", file=sys.stderr)
    else:
        os.remove(path)
        print(f"removed {path}")


def cmd_validate(cat, _):
    problems = catalog_problems(cat)
    for p in problems:
        print(f"INVALID: {p}")
    if problems:
        raise Refused("catalog is invalid")
    print(f"catalog ok: schema {cat['schema_version']}, {len(cat['strategies'])} strategies, all diagrams present")


COMMANDS = {"list": (cmd_list, 0, False), "show": (cmd_show, 1, False),
            "status": (cmd_status, 0, False), "set": (cmd_set, 1, True),
            "unset": (cmd_unset, 0, True), "validate-catalog": (cmd_validate, 0, False)}


def main(argv):
    a = {"scope": None, "project_dir": None, "write": False, "force": False, "open": False, "arg": None}
    rest, it = [], iter(argv)
    for x in it:
        if x in ("--global", "--project"):
            if a["scope"]:
                rest.append(None)  # both scopes given -> usage error below
            a["scope"] = x[2:]
        elif x == "--project-dir" or x.startswith("--project-dir="):
            a["project_dir"] = x.split("=", 1)[1] if "=" in x else next(it, None)
            if a["project_dir"] is None:
                rest.append(None)
        elif x in ("--write", "--force", "--open"):
            a[x[2:]] = True
        else:
            rest.append(x)
    if not rest or rest[0] not in COMMANDS:
        print(__doc__, file=sys.stderr)
        return 2
    fn, nargs, needs_scope = COMMANDS[rest[0]]
    if None in rest or len(rest) != 1 + nargs or (needs_scope and not a["scope"]):
        print(__doc__, file=sys.stderr)
        return 2
    a["arg"] = rest[1] if nargs else None
    try:
        fn(load_catalog(), a)
    except Refused as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    except (OSError, ValueError, KeyError) as e:
        print(f"error: cannot read catalog {CATALOG}: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

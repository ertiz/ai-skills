#!/usr/bin/env python3
"""Deterministic operations behind /geolab:wiki. Keeps a local clone of the project's wiki
repository, shows drafted pages in a local HTML explorer, and publishes them as one commit.
It never writes page content: the agent does, by editing files in the clone.

Usage:
  geolab-wiki.py status  [--project-dir DIR]
  geolab-wiki.py on|off  [--project-dir DIR] [--write] [--reason TEXT]
  geolab-wiki.py sync    [--project-dir DIR] [--remote URL] [--write]
  geolab-wiki.py preview [--project-dir DIR] [--title TEXT] [--open] [--no-render]
  geolab-wiki.py publish [--project-dir DIR] -m MESSAGE [--branch NAME]

`on` and `off` only preview unless --write is given. `sync` clones the wiki repository or
updates the clone, keeping drafts; it needs --write only the first time, when it creates
the clone and the ignore entries. The wiki remote is the project's `origin` with `.wiki.git`
unless --remote is given. `preview` writes a self-contained explorer of the drafts (GitLab's
own rendering through `glab api markdown`, Markdown source when that fails or with
--no-render) and records what was shown. `publish` commits every draft as one commit and
pushes it; it refuses when the drafts differ from what the last preview showed, and never
force-pushes. The first publish to an empty wiki needs --branch.

geolab is active in a project when <project-dir>/.geolab/ exists. In an active project wiki
management is ON unless .geolab/wiki.md says `manage: off`; a missing file means on.

Files (project-dir defaults to the git top level):
  <project-dir>/.geolab/wiki.md              state
  <project-dir>/.geolab/wiki/                clone of <project>.wiki.git; drafts are its
                                             uncommitted changes
  <project-dir>/.geolab/wiki-preview.html    the explorer
  <project-dir>/.geolab/.gitignore           keeps the clone and the preview out of the
                                             project repository

Exit: 0 ok | 1 refused | 2 usage.
"""
import datetime
import hashlib
import html
import json
import os
import re
import subprocess
import sys
import webbrowser
from pathlib import Path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from geolab_common import Refused, frontmatter, manage, one_line, project_dir, read, split_flags, with_body  # noqa: E402

IGNORE_LINES = ("wiki/", "wiki-preview.html")

STATE_TEMPLATE = """---
manage: {mode}
updated: {date}
{reason}---

# geolab wiki

State of wiki management for this project. Change it with `/geolab:wiki:on` and
`/geolab:wiki:off`; the rules are in section 3.10 of the gitlab-engineering-operations skill.
"""


def git(cwd, *args):
    # LC_ALL=C: decisions use exit codes and porcelain output, never translated messages.
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True,
                          errors="replace", env=dict(os.environ, LC_ALL="C"))


def wiki_dir(pdir):
    return os.path.join(pdir, ".geolab", "wiki")


def state(pdir):
    """(mode, source, reason). Anything other than an explicit `off` is on."""
    fm = frontmatter(read(os.path.join(pdir, ".geolab", "wiki.md")))
    if not fm:
        return "on", "default, no .geolab/wiki.md", ""
    return manage(fm) or "on", ".geolab/wiki.md", fm.get("reason", "")


def cmd_status(a):
    pdir = project_dir(a["project_dir"])
    if not os.path.isdir(os.path.join(pdir, ".geolab")):
        print(f"geolab: not active in {pdir} (no .geolab/; run /geolab:init or /geolab:wiki:on)")
        print("manage wiki: n/a")
        return
    mode, source, reason = state(pdir)
    print(f"geolab: active in {pdir}")
    print(f"manage wiki: {mode} ({source})" + (f" reason: {reason}" if reason else ""))
    wdir = wiki_dir(pdir)
    if not has_clone(wdir):
        print("clone: missing (run sync)")
        return
    branch = git(wdir, "symbolic-ref", "--short", "HEAD").stdout.strip()
    print(f"clone: {wdir} (branch {branch})")
    r = git(wdir, "ls-remote", "--heads", "origin")
    if r.returncode != 0:
        print("remote: unreachable")
    elif not r.stdout.strip():
        print("remote: empty (the first publish creates the wiki)")
    else:
        heads = dict(reversed(line.split("\t")) for line in r.stdout.splitlines())
        local = git(wdir, "rev-parse", "-q", "--verify", f"refs/remotes/origin/{branch}").stdout.strip()
        same = heads.get(f"refs/heads/{branch}") == local
        print("remote: up to date" if same else "remote: moved (run sync)")
    for kind, path in changes(wdir):
        print(f"draft: {kind} {path}")


def has_clone(wdir):
    # A broken .git here makes git fall through to the project repository; require our own top level.
    if not os.path.isdir(os.path.join(wdir, ".git")):
        return False
    top = git(wdir, "rev-parse", "--show-toplevel")
    return top.returncode == 0 and os.path.realpath(top.stdout.strip()) == os.path.realpath(wdir)


def require_reviewable(wdir):
    if not has_clone(wdir):
        raise Refused("no wiki clone; run sync first")
    if git(wdir, "ls-files", "-u").stdout.strip():
        raise Refused(f"unresolved sync conflict in {wdir}; resolve the conflict markers there first "
                      "(your drafts are in the files or in `git stash list`)")
    ensure_exclude(wdir)


def wiki_remote(pdir, override):
    if override:
        return override
    if has_clone(wiki_dir(pdir)):
        return git(wiki_dir(pdir), "remote", "get-url", "origin").stdout.strip()
    r = git(pdir, "remote", "get-url", "origin") if os.path.isdir(pdir) else None
    if r is None or r.returncode != 0 or not r.stdout.strip():
        raise Refused("the project has no `origin` remote; pass --remote URL of the wiki repository")
    url = r.stdout.strip().rstrip("/")
    return (url[:-4] if url.endswith(".git") else url) + ".wiki.git"


def redact(url):
    """URL safe to print: credentials in it are masked."""
    return re.sub(r"(://)[^/@]+@", r"\1***@", url)


# Editor and OS litter never belongs in the wiki; `add -A` would publish it.
EXCLUDE_LINES = [".DS_Store", "Thumbs.db", "*.swp", "*~", ".#*"]


def ensure_exclude(wdir):
    path = os.path.join(wdir, ".git", "info", "exclude")
    have = (read(path) or "").splitlines()
    missing = [line for line in EXCLUDE_LINES if line not in have]
    if missing:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write("\n".join(have + missing) + "\n")


def changes(wdir):
    """Drafts: [(kind, path)] with kind new|changed|deleted, sorted by path."""
    out = git(wdir, "status", "--porcelain=v1", "-uall", "-z", "--no-renames").stdout
    found = []
    for entry in filter(None, out.split("\0")):
        xy, path = entry[:2], entry[3:]
        # D first: `AD` (staged new, then removed) is gone from disk.
        kind = "deleted" if "D" in xy else "new" if xy == "??" or "A" in xy else "changed"
        found.append((kind, path))
    return sorted(found, key=lambda c: c[1])


def remote_has_refs(wdir):
    r = git(wdir, "ls-remote", "--heads", "origin")
    if r.returncode != 0:
        raise Refused(f"cannot reach the wiki remote: {redact(r.stderr.strip())}")
    return bool(r.stdout.strip())


def cmd_sync(a):
    pdir = project_dir(a["project_dir"])
    wdir, remote = wiki_dir(pdir), wiki_remote(pdir, a["remote"])
    ipath = os.path.join(pdir, ".geolab", ".gitignore")
    have = (read(ipath) or "").splitlines()
    missing = [line for line in IGNORE_LINES if line not in have]
    if (missing or not has_clone(wdir)) and not a["write"]:
        print("PREVIEW ONLY. Would:", file=sys.stderr)
        if not has_clone(wdir):
            print(f"  clone {redact(remote)}\n     to {wdir}", file=sys.stderr)
        if missing:
            print(f"  add to {ipath}: {', '.join(missing)}", file=sys.stderr)
        print("Nothing written. After the user confirms, repeat with --write.", file=sys.stderr)
        return
    if missing:
        os.makedirs(os.path.dirname(ipath), exist_ok=True)
        with open(ipath, "w", encoding="utf-8") as f:
            f.write("\n".join(have + missing) + "\n")
        print(f"wrote {ipath}")
    if not has_clone(wdir):
        r = git(pdir, "clone", "-q", "--", remote, wdir)
        if r.returncode != 0:
            raise Refused(f"cannot clone {redact(remote)}: {redact(r.stderr.strip())}")
        print(f"cloned {redact(remote)} to {wdir}")
    elif remote_has_refs(wdir):
        r = git(wdir, "pull", "-q", "--rebase", "--autostash")
        # A failed autostash re-apply exits 0; unmerged entries are the reliable signal.
        if r.returncode != 0 or git(wdir, "ls-files", "-u").stdout.strip():
            what = "sync conflict" if git(wdir, "ls-files", "-u").stdout.strip() else "sync failed"
            raise Refused(f"{what}; resolve in {wdir} (your drafts are in the files or in "
                          f"`git stash list` there)\n{r.stderr.strip()}")
        print(f"updated {wdir}")
    for kind, path in changes(wdir):
        print(f"draft: {kind} {path}")


def cmd_switch(a):
    pdir = project_dir(a["project_dir"])
    mode = a["cmd"]
    spath = os.path.join(pdir, ".geolab", "wiki.md")
    reason = f"reason: {one_line(a['reason'])}\n" if one_line(a["reason"]) and mode == "off" else ""
    text = with_body(read(spath), STATE_TEMPLATE.format(mode=mode, date=datetime.date.today().isoformat(),
                                                         reason=reason))
    if not a["write"]:
        print(f"PREVIEW ONLY. Would set wiki management {mode} and write:", file=sys.stderr)
        print(f"  {spath}" + ("" if os.path.exists(spath) else " (new)"), file=sys.stderr)
        print("Nothing written. After the user confirms, repeat with --write.", file=sys.stderr)
        return
    os.makedirs(os.path.dirname(spath), exist_ok=True)
    with open(spath, "w", encoding="utf-8") as f:
        f.write(text)
    print(f"wrote {spath}\nwiki management: {mode}")


def fingerprint(wdir):
    """Hash of the drafts as they are now; publish refuses when it differs from the preview's."""
    h = hashlib.sha256()
    for kind, path in changes(wdir):
        h.update(f"{kind}\0{path}\0".encode())
        if kind != "deleted":
            try:
                with open(os.path.join(wdir, path), "rb") as f:
                    h.update(f.read())
            except OSError:
                h.update(b"\1unreadable")
        h.update(b"\0")
    return h.hexdigest()


def glab_json(pdir, args, body=None):
    """Parsed JSON of a `glab api` call, or None on any failure."""
    try:
        r = subprocess.run(["glab", "api", *args], cwd=pdir, input=body, capture_output=True,
                           text=True, timeout=60)
        return json.loads(r.stdout) if r.returncode == 0 else None
    except (OSError, ValueError, subprocess.TimeoutExpired):
        return None


def render(pdir, project, text):
    """GitLab's own HTML for the Markdown, or None (the explorer then shows the source)."""
    body = json.dumps({"text": text, "gfm": True, "project": project})
    out = glab_json(pdir, ["-X", "POST", "markdown", "--input", "-",
                           "-H", "Content-Type: application/json"], body)
    return out.get("html") if isinstance(out, dict) else None


def page_diff(wdir, kind, path, source):
    if kind == "new":
        return "".join(f"+{line}\n" for line in source.splitlines())
    return git(wdir, "diff", "--no-color", "HEAD", "--", path).stdout


def cmd_preview(a):
    pdir = project_dir(a["project_dir"])
    wdir = wiki_dir(pdir)
    require_reviewable(wdir)
    found = changes(wdir)
    if not found:
        print("nothing to preview")
        return
    kinds = dict((path, kind) for kind, path in found)
    tracked = [p for p in git(wdir, "ls-files", "-z").stdout.split("\0") if p]
    project = None
    if not a["no_render"]:
        project = (glab_json(pdir, ["projects/:id"]) or {}).get("path_with_namespace")
    pages = []
    for path in sorted(set(tracked) | set(kinds)):
        if not path.endswith(".md"):
            continue
        kind = kinds.get(path, "same")
        page = {"title": path[:-3], "kind": kind, "source": None, "html": None, "diff": ""}
        if kind in ("new", "changed"):
            with open(os.path.join(wdir, path), encoding="utf-8", errors="replace") as f:
                page["source"] = f.read()
            if project:
                page["html"] = render(pdir, project, page["source"])
        if kind != "same":
            page["diff"] = page_diff(wdir, kind, path, page["source"] or "")
        pages.append(page)
    pages.sort(key=lambda p: p["kind"] == "same")  # stable: drafts first, each group by path
    others = [{"path": path, "kind": kind} for kind, path in found if not path.endswith(".md")]
    counts = " · ".join(f"{sum(k == kind for k, _ in found)} {kind}" for kind in ("new", "changed", "deleted"))
    title = a["title"] or "Wiki draft"
    # `<` escaped so page text can never close the data element.
    data = json.dumps({"pages": pages, "others": others}).replace("<", "\\u003c")
    out = os.path.join(pdir, ".geolab", "wiki-preview.html")
    with open(out, "w", encoding="utf-8") as f:
        f.write(EXPLORER.replace("__TITLE__", html.escape(title)).replace("__COUNTS__", counts)
                .replace("__DATA__", data))
    with open(os.path.join(wdir, ".git", "geolab-preview"), "w", encoding="utf-8") as f:
        f.write(fingerprint(wdir) + "\n")
    print(out)
    print(f"{counts}; review, then publish")
    if not a["no_render"] and any(p["source"] is not None and p["html"] is None for p in pages):
        print("note: GitLab rendering unavailable for some pages; they show Markdown source",
              file=sys.stderr)
    if a["open"] and not webbrowser.open(Path(out).as_uri()):  # headless/SSH: the path above is the fallback
        print("could not open a browser; open the path manually", file=sys.stderr)


def cmd_publish(a):
    pdir = project_dir(a["project_dir"])
    wdir = wiki_dir(pdir)
    require_reviewable(wdir)
    found = changes(wdir)
    if not found:
        raise Refused("nothing to publish")
    fpath = os.path.join(wdir, ".git", "geolab-preview")
    if (read(fpath) or "").strip() != fingerprint(wdir):
        raise Refused("drafts changed since the last preview; run preview again")
    branch = git(wdir, "symbolic-ref", "--short", "HEAD").stdout.strip()
    if not branch:
        raise Refused(f"the wiki clone in {wdir} is in detached HEAD; check out its branch "
                      "(git -C <clone> checkout <branch>), your drafts stay as they are")
    if not remote_has_refs(wdir):
        # An empty wiki advertises no branch; a wrong guess publishes pages GitLab never shows.
        if not a["branch"]:
            raise Refused(f"first publish to an empty wiki: pass --branch NAME (local branch is {branch})")
        if (git(wdir, "check-ref-format", "--branch", a["branch"]).returncode != 0
                or git(wdir, "symbolic-ref", "HEAD", f"refs/heads/{a['branch']}").returncode != 0):
            raise Refused(f"not a valid branch name: {a['branch']}")
    elif a["branch"] and a["branch"] != branch:
        raise Refused(f"the wiki clone is on branch {branch}, not {a['branch']}")
    old = git(wdir, "rev-parse", "-q", "--verify", "HEAD").stdout.strip()
    if remote_has_refs(wdir):
        # Only the previewed drafts may go out: no local commits, and never a second branch.
        git(wdir, "fetch", "-q", "origin")
        upstream = git(wdir, "rev-parse", "-q", "--verify", f"refs/remotes/origin/{branch}").stdout.strip()
        if not upstream:
            raise Refused(f"the wiki has no branch {branch}; the clone predates the wiki's first page. "
                          f"Move your drafts aside, delete {wdir}, run sync, and put them back")
        if old != upstream:
            raise Refused("the clone has commits the wiki lacks, or is behind it; run sync "
                          "(to undo a publish use `git revert --no-commit`, then preview and publish)")

    def undo():  # back to "drafts are uncommitted changes"; the working tree is never touched
        if old:
            git(wdir, "reset", "-q", "--mixed", old)
        else:
            git(wdir, "update-ref", "-d", "HEAD")
            git(wdir, "read-tree", "--empty")

    git(wdir, "add", "-A")
    r = git(wdir, "commit", "-q", "-m", a["m"])
    if r.returncode != 0:
        undo()
        raise Refused(f"git commit failed: {(r.stderr or r.stdout).strip()}")
    r = git(wdir, "push", "-q", "-u", "origin", "HEAD")
    if r.returncode != 0:
        undo()
        raise Refused(f"push rejected; run sync, preview again, then publish\n{r.stderr.strip()}")
    os.remove(fpath)
    head = git(wdir, "rev-parse", "--short", "HEAD").stdout.strip()
    print(f"published {len(found)} files in commit {head}: " + ", ".join(f"{k} {p}" for k, p in found))


EXPLORER = """<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>__TITLE__ · wiki draft</title>
<style>
:root { color-scheme: light dark; --line: #8884; --muted: #777; }
* { box-sizing: border-box; }
body { margin: 0; font: 15px/1.55 system-ui, sans-serif; display: grid; height: 100vh;
  grid-template: auto 1fr / minmax(220px, 300px) 1fr; }
header { grid-column: 1 / -1; padding: 10px 16px; border-bottom: 1px solid var(--line);
  display: flex; gap: 16px; align-items: baseline; flex-wrap: wrap; }
header h1 { font-size: 17px; margin: 0; }
header span, .note, nav h2 { color: var(--muted); }
nav { overflow: auto; border-right: 1px solid var(--line); padding: 8px; }
nav h2 { font-size: 12px; text-transform: uppercase; margin: 14px 8px 4px; }
nav button { display: flex; justify-content: space-between; gap: 8px; width: 100%; padding: 6px 8px;
  border: 0; border-radius: 6px; background: none; color: inherit; font: inherit; text-align: left;
  cursor: pointer; overflow-wrap: anywhere; }
nav button:hover, nav button[aria-current=true] { background: #8882; }
nav li { list-style: none; padding: 4px 8px; display: flex; justify-content: space-between; gap: 8px;
  overflow-wrap: anywhere; }
nav ul { margin: 0; padding: 0; }
.badge { font-size: 12px; white-space: nowrap; }
.new { color: #1a7f37; } .changed { color: #9a6700; } .deleted { color: #cf222e; } .same { color: var(--muted); }
main { overflow: auto; padding: 16px 28px 48px; min-width: 0; }
main h2 { margin: 0 0 8px; font-size: 20px; overflow-wrap: anywhere; }
.tabs button { font: inherit; padding: 4px 12px; border: 1px solid var(--line); background: none;
  color: inherit; border-radius: 6px; cursor: pointer; }
.tabs button[aria-pressed=true] { background: #8883; font-weight: 600; }
#view { margin-top: 16px; max-width: 900px; }
#view img { max-width: 100%; } #view table { border-collapse: collapse; }
#view td, #view th { border: 1px solid var(--line); padding: 4px 10px; }
pre { white-space: pre-wrap; overflow-wrap: anywhere; font: 13px/1.5 ui-monospace, monospace; margin: 0; }
#view pre, #view code { background: #8881; border-radius: 4px; } #view pre { padding: 10px; }
.diff span { display: block; padding: 0 6px; }
.diff .a { background: #2da44e33; } .diff .d { background: #cf222e33; } .diff .h { color: var(--muted); }
@media (max-width: 700px) { body { grid-template: auto auto 1fr / 1fr; height: auto; }
  nav { border-right: 0; border-bottom: 1px solid var(--line); max-height: 40vh; } }
</style>
<header><h1>__TITLE__</h1><span>__COUNTS__</span>
<span>Local preview of wiki drafts. Nothing here is published until you approve it in the chat.</span></header>
<nav aria-label="Wiki pages"><div id="pages"></div><h2 id="oh" hidden>Other files</h2><ul id="others"></ul></nav>
<main><h2 id="name"></h2>
<div class="tabs"><button id="tp" type="button">Preview</button> <button id="td" type="button">Diff</button></div>
<div id="view"></div></main>
<script id="data" type="application/json">__DATA__</script>
<script>
const D = JSON.parse(document.getElementById('data').textContent), $ = id => document.getElementById(id);
let cur = 0, view = 'p';
const el = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls;
  if (text != null) e.textContent = text; return e; };
function show() {
  const p = D.pages[cur], v = $('view');
  [...$('pages').children].forEach((b, i) => b.setAttribute('aria-current', i === cur));
  $('name').textContent = p.title;
  $('tp').setAttribute('aria-pressed', view === 'p'); $('td').setAttribute('aria-pressed', view === 'd');
  v.replaceChildren();
  if (p.kind === 'same') return v.append(el('p', 'note', 'Unchanged since last publish.'));
  if (view === 'd' || p.kind === 'deleted') {
    if (p.kind === 'deleted') v.append(el('p', 'note', 'This page will be deleted.'));
    const pre = el('pre', 'diff');
    for (const line of p.diff.replace(/\\n$/, '').split('\\n'))
      pre.append(el('span', /^(\\+\\+\\+|---|diff |index |@@)/.test(line) ? 'h' : line[0] === '+' ? 'a' : line[0] === '-' ? 'd' : '', line || ' '));
    return v.append(pre);
  }
  if (p.html != null) { v.innerHTML = p.html; return; }  // GitLab's sanitized rendering
  v.append(el('p', 'note', 'Rendered preview unavailable; showing Markdown source.'), el('pre', '', p.source));
}
D.pages.forEach((p, i) => { const b = el('button'); b.type = 'button';
  b.append(el('span', '', p.title), el('span', 'badge ' + p.kind, p.kind));
  b.onclick = () => { cur = i; show(); }; $('pages').append(b); });
D.others.forEach(o => { const li = el('li'); li.append(el('span', '', o.path), el('span', 'badge ' + o.kind, o.kind));
  $('others').append(li); });
$('oh').hidden = !D.others.length;
$('tp').onclick = () => { view = 'p'; show(); }; $('td').onclick = () => { view = 'd'; show(); };
show();
</script>
</html>
"""


COMMANDS = {"status": cmd_status, "on": cmd_switch, "off": cmd_switch, "sync": cmd_sync,
            "preview": cmd_preview, "publish": cmd_publish}
VALUE_FLAGS = ("--project-dir", "--reason", "--remote", "--title", "--branch", "-m")
BOOL_FLAGS = ("--write", "--open", "--no-render")


def main(argv):
    flags, rest = split_flags(argv, VALUE_FLAGS, BOOL_FLAGS)
    a = {"project_dir": None, "reason": "", "remote": None, "title": "", "branch": "", "m": "",
         "write": False, "open": False, "no_render": False}
    a.update({k.lstrip("-").replace("-", "_"): v for k, v in flags.items()})
    if len(rest) != 1 or rest[0] not in COMMANDS or (rest[0] == "publish" and not a["m"]):
        print(__doc__, file=sys.stderr)
        return 2
    a["cmd"] = rest[0]
    try:
        COMMANDS[a["cmd"]](a)
    except Refused as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

#!/usr/bin/env python3
"""Offline self-check for geolab-wiki.py. Works only inside a temporary directory; the wiki
remote is a local bare repository and rendering is --no-render.
Run: python3 scripts/test_geolab_wiki.py
"""
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ENV = dict(os.environ, LC_ALL="C", GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@example.invalid",
           GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@example.invalid",
           GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
results = []


def check(name, cond, detail=""):
    results.append(bool(cond))
    print(f"{'ok  ' if cond else 'FAIL'} {name}" + ("" if cond else f"\n  {detail}"))


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def write(root, name, text):
    path = os.path.join(root, name)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def git(cwd, *args):
    r = subprocess.run(["git", *args], cwd=cwd, env=ENV, capture_output=True, text=True)
    assert r.returncode == 0, f"git {args}: {r.stderr}"
    return r.stdout


def run_in(proj, *args):
    r = subprocess.run([sys.executable, os.path.join(HERE, "geolab-wiki.py"), *args,
                        "--project-dir", proj], capture_output=True, text=True, env=ENV)
    return r.returncode, r.stdout, r.stderr


def project(tmp, name):
    proj = os.path.join(tmp, name)
    os.makedirs(os.path.join(proj, ".geolab"))
    return proj


def bare(tmp, name, branch="trunk"):
    path = os.path.join(tmp, name)
    git(tmp, "init", "-q", "--bare", "-b", branch, path)
    return path


def seed(tmp, bare_path, files, message="seed"):
    """Commit files to the bare repository from a throwaway clone."""
    with tempfile.TemporaryDirectory(dir=tmp) as work:
        git(work, "clone", "-q", bare_path, "c")
        c = os.path.join(work, "c")
        for name, text in files.items():
            if isinstance(text, bytes):
                with open(os.path.join(c, name), "wb") as f:
                    f.write(text)
            else:
                write(c, name, text)
        git(c, "add", "-A")
        git(c, "commit", "-q", "-m", message)
        git(c, "push", "-q", "origin", "HEAD")


def rev_count(bare_path, branch):
    return int(git(bare_path, "rev-list", "--count", branch))


def show(bare_path, branch, name):
    return git(bare_path, "show", f"{branch}:{name}")


def test_state(tmp):
    proj = os.path.join(tmp, "state")
    os.makedirs(proj)
    state = os.path.join(proj, ".geolab", "wiki.md")

    def run(*args):
        return run_in(proj, *args)

    c, out, _ = run("status")
    check("status without .geolab/ reports not active", c == 0 and "not active" in out, out)
    os.makedirs(os.path.join(proj, ".geolab"))
    c, out, _ = run("status")
    check("active project without a state file is on", "manage wiki: on (default" in out, out)
    check("status reports the missing clone", "clone: missing" in out, out)
    c, _, err = run("off")
    check("off without --write only previews",
          c == 0 and "PREVIEW ONLY" in err and not os.path.exists(state), err)
    c, out, _ = run("off", "--write", "--reason", "client  wiki,\nhands off")
    check("off --write writes the state",
          "manage: off" in read(state) and "reason: client wiki, hands off\n" in read(state), read(state))
    check("status reports off and the reason",
          "manage wiki: off" in run("status")[1] and "hands off" in run("status")[1])
    with open(state, "a", encoding="utf-8") as f:
        f.write("\nteam note: keep me\n")
    run("on", "--write")
    check("on --write turns it back on", "manage: on" in read(state), read(state))
    check("a toggle keeps the user's notes in the state file", "team note: keep me" in read(state), read(state))
    with open(state, "w", encoding="utf-8") as f:
        f.write("---\nmanage: off  # paused\n---\n")
    check("a comment after the value is ignored", "manage wiki: off" in run("status")[1], run("status")[1])
    check("unknown subcommand is a usage error", run("list")[0] == 2)


def test_sync(tmp):
    empty = bare(tmp, "empty.git")
    proj = project(tmp, "p1")
    wdir, ignore = os.path.join(proj, ".geolab", "wiki"), os.path.join(proj, ".geolab", ".gitignore")

    def run(*args):
        return run_in(proj, *args)

    c, _, err = run("sync", "--remote", empty)
    check("sync without --write previews", c == 0 and "PREVIEW ONLY" in err and not os.path.isdir(wdir), err)
    c, out, err = run("sync", "--remote", empty, "--write")
    check("sync clones an empty wiki", c == 0 and os.path.isdir(os.path.join(wdir, ".git")), out + err)
    check("ignore entries written", read(ignore).splitlines() == ["wiki/", "wiki-preview.html"], read(ignore))
    st = run("status")[1]
    check("status shows the empty remote and its branch", "remote: empty" in st and "branch trunk" in st, st)
    write(wdir, "Home.md", "# Home\n")
    check("status lists a new draft", "draft: new Home.md" in run("status")[1], run("status")[1])

    moved = bare(tmp, "moved.git")
    seed(tmp, moved, {"Home.md": "# Home\n"})
    proj2 = project(tmp, "p2")
    wdir2, ignore2 = os.path.join(proj2, ".geolab", "wiki"), os.path.join(proj2, ".geolab", ".gitignore")
    write(proj2, ".geolab/.gitignore", "cache/\n")
    run_in(proj2, "sync", "--remote", moved, "--write")
    check("existing ignore lines are kept",
          read(ignore2).splitlines() == ["cache/", "wiki/", "wiki-preview.html"], read(ignore2))
    check("status says up to date after a clone", "remote: up to date" in run_in(proj2, "status")[1])
    write(wdir2, "Draft.md", "mine\n")
    seed(tmp, moved, {"Theirs.md": "theirs\n"})
    check("status notices the remote moved", "remote: moved" in run_in(proj2, "status")[1], run_in(proj2, "status")[1])
    c, out, err = run_in(proj2, "sync")
    check("sync keeps a draft when the remote moved",
          c == 0 and read(os.path.join(wdir2, "Draft.md")) == "mine\n"
          and os.path.exists(os.path.join(wdir2, "Theirs.md")), out + err)

    proj3 = project(tmp, "p3")
    wdir3 = os.path.join(proj3, ".geolab", "wiki")
    run_in(proj3, "sync", "--remote", moved, "--write")
    write(wdir3, "Home.md", "# Home\n\nmine\n")
    seed(tmp, moved, {"Home.md": "# Home\n\ntheirs\n"})
    c, _, err = run_in(proj3, "sync")
    check("sync conflict is refused, draft text still on disk",
          c == 1 and "conflict" in err and "mine" in read(os.path.join(wdir3, "Home.md")), err)

    norepo = project(tmp, "norepo")
    c, _, err = run_in(norepo, "sync", "--write")
    check("no origin and no --remote is refused", c == 1 and "--remote" in err, err)

    derived = project(tmp, "derived")
    git(derived, "init", "-q")
    git(derived, "remote", "add", "origin", os.path.join(tmp, "moved.git"))
    c, _, err = run_in(derived, "sync")
    check("wiki remote is derived from origin", os.path.join(tmp, "moved.wiki.git") in err, err)


def test_preview(tmp):
    fresh = project(tmp, "fresh")
    c, _, err = run_in(fresh, "preview", "--no-render")
    check("preview before sync is refused", c == 1 and "run sync first" in err, err)

    remote = bare(tmp, "pv.git")
    seed(tmp, remote, {"Home.md": "# Home\n", "Old.md": "old\n", "Same.md": "same\n", "logo.png": b"\x89PNG\x00\x01"})
    proj = project(tmp, "pv")
    wdir, preview = os.path.join(proj, ".geolab", "wiki"), os.path.join(proj, ".geolab", "wiki-preview.html")

    def run(*args):
        return run_in(proj, *args)

    run("sync", "--remote", remote, "--write")
    c, out, _ = run("preview", "--no-render")
    check("nothing to preview on a clean clone",
          c == 0 and "nothing to preview" in out and not os.path.exists(preview), out)

    write(wdir, "Home.md", "# Home\n\nnew line\n")
    write(wdir, "Releases/v1.2.0.md", "# v1.2.0\n")
    write(wdir, "Proje Yap\u0131s\u0131.md", "</script><b>x</b>\n")
    os.remove(os.path.join(wdir, "Old.md"))
    with open(os.path.join(wdir, "logo.png"), "wb") as f:
        f.write(b"\x89PNG\x00\x02\xff")
    c, out, err = run("preview", "--no-render", "--title", "v1.2.0")
    check("preview writes the explorer and prints its path", c == 0 and preview in out, out + err)
    html_text = read(preview) if os.path.exists(preview) else ""
    check("badges: new, changed, deleted",
          all(x in html_text for x in ("Releases/v1.2.0", "Proje Yap", "Old"))
          and html_text.count('"kind": "new"') == 2 and '"kind": "changed"' in html_text
          and '"kind": "deleted"' in html_text, "")
    check("unchanged page is listed as same", '"title": "Same", "kind": "same"' in html_text)
    check("non-page file listed, not a page", "logo.png" in html_text and '"title": "logo' not in html_text)
    check("page text cannot break out of the data element",
          "</script><b>x" not in html_text and "\\u003c/script>\\u003cb>x" in html_text)
    check("diff of a changed page is embedded", "+new line" in html_text and "-old" in html_text)
    check("no external assets", "http://" not in html_text and "https://" not in html_text)
    fp = os.path.join(wdir, ".git", "geolab-preview")
    check("fingerprint recorded", os.path.exists(fp) and len(read(fp).strip()) == 64)
    check("title and counts in the header",
          "v1.2.0" in html_text and "2 new" in html_text and "1 deleted" in html_text)
    check("preview leaves the drafts uncommitted and unstaged",
          git(wdir, "status", "--porcelain").count("\n") == 5 and git(wdir, "diff", "--cached", "--name-only") == "")


def test_publish(tmp):
    fresh = project(tmp, "pubfresh")
    c, _, err = run_in(fresh, "publish", "-m", "x")
    check("publish before sync is refused", c == 1 and "run sync first" in err, err)

    empty = bare(tmp, "pub.git")
    proj = project(tmp, "pub")
    wdir = os.path.join(proj, ".geolab", "wiki")

    def run(*args):
        return run_in(proj, *args)

    run("sync", "--remote", empty, "--write")
    check("publish without -m is a usage error", run("publish")[0] == 2)
    c, _, err = run("publish", "-m", "x")
    check("publish with no drafts is refused", c == 1 and "nothing to publish" in err, err)
    write(wdir, "Home.md", "# Home\n")
    write(wdir, ".DS_Store", "junk")
    c, _, err = run("publish", "-m", "first", "--branch", "trunk")
    check("publish without a preview is refused", c == 1 and "preview" in err, err)
    run("preview", "--no-render")
    c, _, err = run("publish", "-m", "first")
    check("first publish to an empty wiki needs --branch", c == 1 and "--branch" in err and "trunk" in err, err)
    c, out, err = run("publish", "-m", "first", "--branch", "trunk")
    check("first publish pushes one commit",
          c == 0 and rev_count(empty, "trunk") == 1 and "new Home.md" in out, out + err)
    check("OS litter is not published",
          ".DS_Store" not in git(empty, "ls-tree", "--name-only", "trunk"), git(empty, "ls-tree", "-r", "trunk"))
    st = run("status")[1]
    check("no drafts left after publish", "draft:" not in st and "remote: up to date" in st, st)

    write(wdir, "Home.md", "# Home\n\nv2\n")
    write(wdir, "Team.md", "t\n")
    run("preview", "--no-render")
    write(wdir, "Home.md", "# Home\n\nsneaky\n")
    c, _, err = run("publish", "-m", "second")
    check("edit after preview blocks publish",
          c == 1 and "preview again" in err and rev_count(empty, "trunk") == 1, err)
    run("preview", "--no-render")
    c, out, err = run("publish", "-m", "second")
    check("several pages go out as one commit", c == 0 and rev_count(empty, "trunk") == 2, out + err)
    check("commit message is the one given", git(empty, "log", "-1", "--format=%s", "trunk").strip() == "second")

    os.remove(os.path.join(wdir, "Team.md"))
    run("preview", "--no-render")
    c, out, err = run("publish", "-m", "drop team")
    check("a deletion is named in the publish summary", c == 0 and "deleted Team.md" in out, out + err)

    write(wdir, "Home.md", "# Home\n\nv3\n")
    run("preview", "--no-render")
    seed(tmp, empty, {"Other.md": "o\n"})
    before = rev_count(empty, "trunk")
    c, _, err = run("publish", "-m", "third")
    check("rejected push is refused", c == 1 and "run sync" in err, err)
    st = run("status")[1]
    check("after a rejected push the draft is a draft again",
          "draft: changed Home.md" in st and "v3" in read(os.path.join(wdir, "Home.md")), st)
    check("remote untouched by the rejected push",
          rev_count(empty, "trunk") == before and "v3" not in show(empty, "trunk", "Home.md"))
    run("sync")
    run("preview", "--no-render")
    c, out, err = run("publish", "-m", "third")
    check("sync, preview, publish recovers from a rejected push",
          c == 0 and "v3" in show(empty, "trunk", "Home.md") and "o" in show(empty, "trunk", "Other.md"), out + err)

    # First publish rejected: nothing committed locally, draft intact.
    raced = bare(tmp, "raced.git")
    proj2 = project(tmp, "raced")
    wdir2 = os.path.join(proj2, ".geolab", "wiki")
    run_in(proj2, "sync", "--remote", raced, "--write")
    write(wdir2, "Home.md", "mine\n")
    run_in(proj2, "preview", "--no-render")
    seed(tmp, raced, {"Home.md": "theirs\n"})
    c, _, err = run_in(proj2, "publish", "-m", "first", "--branch", "trunk")
    check("a first publish that loses a race keeps the draft and leaves the remote alone",
          c == 1 and read(os.path.join(wdir2, "Home.md")) == "mine\n"
          and show(raced, "trunk", "Home.md") == "theirs\n", err)


def test_review_fixes(tmp):
    # A broken .geolab/wiki/.git must never make git fall through to the project repository.
    proj = project(tmp, "broken")
    git(proj, "init", "-q", "-b", "main")
    write(proj, "code.py", "x = 1\n")
    os.makedirs(os.path.join(proj, ".geolab", "wiki", ".git"))
    c, _, err = run_in(proj, "preview", "--no-render")
    check("a broken clone is not mistaken for the project repository",
          c == 1 and "run sync first" in err, err)
    check("status reports a broken clone as missing", "clone: missing" in run_in(proj, "status")[1])

    # Commits already in the clone were never previewed: publish must not push them.
    remote = bare(tmp, "ahead.git")
    seed(tmp, remote, {"Home.md": "# Home\n"})
    proj = project(tmp, "ahead")
    wdir = os.path.join(proj, ".geolab", "wiki")
    run_in(proj, "sync", "--remote", remote, "--write")
    write(wdir, "Unseen.md", "u\n")
    git(wdir, "add", "-A")
    git(wdir, "commit", "-q", "-m", "by hand")
    write(wdir, "Seen.md", "s\n")
    run_in(proj, "preview", "--no-render")
    c, _, err = run_in(proj, "publish", "-m", "x")
    check("publish refuses when the clone has commits the remote lacks",
          c == 1 and "commits" in err and rev_count(remote, "trunk") == 1, err)

    # Conflict markers after a refused sync must not be previewed or published.
    remote = bare(tmp, "marks.git")
    seed(tmp, remote, {"Home.md": "# Home\n"})
    proj = project(tmp, "marks")
    wdir = os.path.join(proj, ".geolab", "wiki")
    run_in(proj, "sync", "--remote", remote, "--write")
    write(wdir, "Home.md", "# Home\n\nmine\n")
    seed(tmp, remote, {"Home.md": "# Home\n\ntheirs\n"})
    run_in(proj, "sync")
    c, _, err = run_in(proj, "preview", "--no-render")
    check("preview refuses unresolved conflicts", c == 1 and "conflict" in err, err)
    c, _, err = run_in(proj, "publish", "-m", "x")
    check("publish refuses unresolved conflicts",
          c == 1 and "conflict" in err and "<<<<" not in show(remote, "trunk", "Home.md"), err)

    # Cloned while empty, then the wiki got its first page on another branch.
    remote = bare(tmp, "stray.git")
    proj = project(tmp, "stray")
    wdir = os.path.join(proj, ".geolab", "wiki")
    run_in(proj, "sync", "--remote", remote, "--write")
    other = os.path.join(tmp, "stray-seed")
    git(tmp, "clone", "-q", remote, other)
    git(other, "checkout", "-q", "-b", "other")
    write(other, "Home.md", "theirs\n")
    git(other, "add", "-A")
    git(other, "commit", "-q", "-m", "ui")
    git(other, "push", "-q", "origin", "other")
    write(wdir, "Mine.md", "m\n")
    run_in(proj, "preview", "--no-render")
    c, _, err = run_in(proj, "publish", "-m", "x", "--branch", "trunk")
    check("publish never creates a second branch beside the wiki's own",
          c == 1 and "refs/heads/trunk" not in git(remote, "for-each-ref"), err)

    remote = bare(tmp, "badbranch.git")
    proj = project(tmp, "badbranch")
    wdir = os.path.join(proj, ".geolab", "wiki")
    run_in(proj, "sync", "--remote", remote, "--write")
    write(wdir, "Home.md", "h\n")
    run_in(proj, "preview", "--no-render")
    c, _, err = run_in(proj, "publish", "-m", "x", "--branch", "bad name")
    check("an invalid --branch is refused, nothing pushed",
          c == 1 and "branch" in err and git(remote, "for-each-ref") == "", err)

    remote = bare(tmp, "uni.git")
    proj = project(tmp, "uni")
    wdir = os.path.join(proj, ".geolab", "wiki")
    run_in(proj, "sync", "--remote", remote, "--write")
    write(wdir, "Proje Yap\u0131s\u0131.md", "y\n")
    run_in(proj, "preview", "--no-render")
    c, out, err = run_in(proj, "publish", "-m", "x", "--branch", "trunk")
    check("a page with spaces and non-ASCII letters is published intact",
          c == 0 and show(remote, "trunk", "Proje Yap\u0131s\u0131.md") == "y\n", out + err)


def test_robustness(tmp):
    """Odd clone states must give a clear refusal or a preview, never a traceback."""
    origin = os.path.join(tmp, "rob.wiki.git")
    git(tmp, "init", "-q", "--bare", origin)
    git(origin, "symbolic-ref", "HEAD", "refs/heads/main")
    seed = os.path.join(tmp, "rob-seed")
    git(tmp, "clone", "-q", origin, seed)
    write(seed, "Home.md", "# Home\n")
    git(seed, "add", "-A")
    git(seed, "-c", "user.name=t", "-c", "user.email=t@e", "commit", "-qm", "seed")
    git(seed, "push", "-q", "origin", "HEAD:main")
    proj = project(tmp, "rob")
    run_in(proj, "sync", "--remote", origin, "--write")
    wdir = os.path.join(proj, ".geolab", "wiki")
    with open(os.path.join(wdir, "Home.md"), "wb") as f:
        f.write(b"# Home\ncaf\xe9\n")  # Latin-1 byte
    write(wdir, "Gone.md", "x")
    git(wdir, "add", "Gone.md")
    os.remove(os.path.join(wdir, "Gone.md"))  # status AD
    c, out, err = run_in(proj, "preview", "--no-render")
    check("preview survives a non-UTF-8 page and an AD entry", c == 0 and "Traceback" not in err, out + err)
    git(wdir, "checkout", "-q", "--detach")
    c, _, err = run_in(proj, "publish", "-m", "x")
    check("publish in detached HEAD refuses without advising to delete the clone",
          c != 0 and "detached HEAD" in err and "delete" not in err, err)


def test_remote_url(tmp):
    proj = project(tmp, "url")
    git(proj, "init", "-q")
    git(proj, "remote", "add", "origin", "https://oauth2:SECRET@gitlab.example/g/p.git/")
    c, _, err = run_in(proj, "sync")
    check("wiki remote drops a trailing slash before .git", "g/p.wiki.git" in err and "p.git.wiki" not in err, err)
    check("credentials in the remote are not printed", "SECRET" not in err and "***@" in err, err)


def main():
    with tempfile.TemporaryDirectory() as tmp:
        tmp = os.path.realpath(tmp)
        test_state(tmp)
        test_sync(tmp)
        test_preview(tmp)
        test_publish(tmp)
        test_review_fixes(tmp)
        test_remote_url(tmp)
        test_robustness(tmp)
    print(f"\n{sum(results)}/{len(results)} checks passed")
    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())

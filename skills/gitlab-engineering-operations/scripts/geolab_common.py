"""Helpers shared by the geolab-*.py scripts: project resolution, state-file parsing, and flag
splitting. Standard library only; imported from the scripts directory.
"""
import os
import subprocess


class Refused(Exception):
    pass


def project_dir(opt):
    """The project root: --project-dir when given (must exist), else the git top level. Run from
    inside the wiki clone (.geolab/wiki), the project is two levels up, not the clone."""
    if opt is not None:
        if not opt or not os.path.isdir(opt):
            raise Refused(f"--project-dir {opt!r} is not a directory")
        return os.path.abspath(opt)
    r = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True)
    if r.returncode != 0:
        raise Refused("not inside a git repository; pass --project-dir DIR")
    top = os.path.normpath(r.stdout.strip())
    if top.endswith(os.path.join(".geolab", "wiki")):
        return os.path.dirname(os.path.dirname(top))
    return top


def read(path):
    """File text, or None when unreadable. utf-8-sig: a BOM must not hide the frontmatter."""
    try:
        with open(path, encoding="utf-8-sig", errors="replace") as f:
            return f.read()
    except OSError:
        return None


def frontmatter(text):
    """Key/value pairs of the leading `---` block; {} when there is none. `# ...` is a comment."""
    out = {}
    lines = (text or "").splitlines()
    if lines[:1] != ["---"]:
        return out
    for line in lines[1:]:
        if line == "---":
            break
        key, sep, value = line.partition(":")
        if sep:
            out[key.strip()] = value.split(" #", 1)[0].strip()
    return out


def manage(fm):
    """`on`, `off`, or None when the state file does not say."""
    value = fm.get("manage", "").lower()
    return value if value in ("on", "off") else None


def with_body(old, head):
    """`head` (a full state file) with the body of `old` kept, so user sections survive a toggle."""
    if old and old.startswith("---\n") and "\n---\n" in old[4:]:
        return head.split("\n---\n", 1)[0] + "\n---\n" + old[4:].split("\n---\n", 1)[1]
    return head


def one_line(text):
    return " ".join((text or "").split())


def split_flags(argv, value_flags, bool_flags):
    """(flags, positional). Accepts `--flag value` and `--flag=value`; a value flag with no
    value yields None in the positional list, so the caller reports a usage error."""
    flags, rest, it = {}, [], iter(argv)
    for x in it:
        name, eq, inline = x.partition("=")
        if name in value_flags:
            value = inline if eq else next(it, None)
            if value is None:
                rest.append(None)
            flags[name] = value
        elif x in bool_flags:
            flags[x] = True
        else:
            rest.append(x)
    return flags, rest

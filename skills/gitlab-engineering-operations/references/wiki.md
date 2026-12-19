# Wiki pages and publishing

Part of the gitlab-engineering-operations skill (SKILL.md section 3.10). Read this before
writing wiki pages or publishing them.

## Wiki layout

| Page | Content | Lifetime |
|---|---|---|
| `Home` | Project summary, latest release, index of pages | Rewritten each release |
| `Releases/vX.Y.Z` | What that release delivered, and its contributors | Written once; later changed only when the user asks for a correction |
| `Changelog` | All releases, newest first | Regenerated |
| `Project-Structure` | The project's layout as of the release commit | Rewritten when it changed |
| `Team` | Everyone who contributed, cumulative | Regenerated |
| `_sidebar` | Navigation | Regenerated |

A page is the file `<title>.md` in the wiki clone at `.geolab/wiki/`; a `/` in
the title is a directory. These six are the managed set. Pages outside it are
never edited or deleted unless the user asks. If a human-written `Home` already
exists, add to it instead of replacing it.

## Content rules

- **Sources, in this order:** the GitLab Release record's notes, the
  repository's `CHANGELOG.md`, the merged MRs and closed work items of the
  release milestone, and last the commits between the previous version tag and
  this one. Use whatever exists; a project with only tags and commits gets pages
  built from the commits. The wiki is derived: never write release content
  there that is not in a source, and never let the wiki become the place where
  the changelog is authored.
- **Only what shipped.** A feature is in a release page only if its change is in
  the release commit (section 3.7, "Release notes and changelog quality").
  Link MR and work-item references when there are any.
- **Project structure** is read from the repository at the release commit, not
  from memory.
- **Contributors** come from MR authors and reviewers and from commit authors
  of that release. Write display name and `@username`; a commit author with no
  matching GitLab user is listed by name alone. Never write an email address.
  Leave out bots and service accounts.
- **Language:** the wiki's existing language, otherwise the project's
  documentation language.
- No secrets, tokens, internal hostnames, or customer names (section 8).

## Draft, preview, approve, publish

```
1. geolab-wiki.py status           stop here when off or when the wiki is disabled
2. geolab-wiki.py sync [--write]   the first time it previews the clone it would create
                                   and the ignore entries: show that and get confirmation
3. write or edit the page files under .geolab/wiki/
4. geolab-wiki.py preview --open --title "<version or milestone>"
5. ask for approval
6. edits requested -> step 3; approved -> geolab-wiki.py publish -m "<message>"
7. report the wiki URL and the commit
```

The approval question names the pages created, changed, and deleted, the target
wiki URL, and whether the project is public (a public project's wiki, including
the `Team` page, is readable by anyone). Approval covers what the preview
showed: `publish` refuses when the drafts changed afterwards, so run `preview`
again after any edit. One approval is one publish; it does not carry to the
next release.

The first publish to an empty wiki needs `--branch NAME`: confirm the name with
the user (normally the project's default branch) instead of guessing. If
`publish` reports a rejected push, run `sync`, then `preview`, and ask again.
A `sync` conflict is shown to the user and resolved in `.geolab/wiki/`; never
discard drafts and never force-push the wiki. Corrections after publishing are
a new commit; to undo, run `git revert --no-commit <sha>` in the clone, then
`preview` and `publish` as usual.

If GitLab rendering is unavailable the explorer shows Markdown source; that is
still a valid review. Links between wiki pages are not clickable in the
explorer; check them in GitLab after the publish.


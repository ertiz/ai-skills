# ai-skills

Agent Skills by ertiz, published for [skills.sh](https://skills.sh) and any agent that reads `SKILL.md`.

This repository is a **distribution mirror**. Every skill is developed in its own GitLab repository and copied here by automation. Do not edit anything under `skills/` here: the next sync overwrites it. Send changes to the skill's GitLab repository.

## Install

```bash
npx skills add ertiz/ai-skills                                          # choose from the catalog
npx skills add ertiz/ai-skills --skill gitlab-engineering-operations    # one skill
npx skills add ertiz/ai-skills --list                                   # list without installing
```

## Catalog

| Skill | Category | What it does | Source |
|---|---|---|---|
| [gitlab-engineering-operations](skills/gitlab-engineering-operations) | Development & Engineering | GitLab operations for coding agents through the `glab` CLI: work items, milestones, merge requests, CI/CD pipeline monitoring, failure triage, Git workflow strategies. | [GitLab](https://gitlab.com/ertiz/gitlab-engineering-operations) |

## How it works

```text
GitLab repo per skill (source of truth)
        │  scripts/sync-skills.sh, driven by skills-registry.json
        ▼
skills/<id>/SKILL.md + assets (this repository)
        │  npx skills add ertiz/ai-skills
        ▼
skills.sh / the user's agent
```

- `skills-registry.json` is the only configuration. Sync and validation both read it.
- `scripts/sync-skills.sh [id ...]` clones each enabled skill's GitLab repository at the configured branch, validates its `SKILL.md`, and mirrors the skill directory into `skills/<id>` (files removed upstream are removed here). A skill that fails is reported and its current copy is left untouched; the script exits non-zero.
- `scripts/validate-skills.sh` checks the registry, every enabled skill's `SKILL.md` (`name` equal to the id, `description` present and at most 1024 characters), that nothing unpublishable is inside `skills/`, and that `skills/` contains no directory the registry does not describe.
- `scripts/test.sh` self-checks the validators.
- `.github/workflows/sync-skills.yml` runs all three daily, on manual dispatch, on `repository_dispatch` (`sync-skills`), and when the registry or scripts change, then commits any difference.

Never copied from a source repository: `.git`, `.gitlab`, `.github`, `.gitlab-ci.yml`, `.env`, `.env.*`, `.netrc`, `.npmrc`, `*.pem`, `*.key`, `.DS_Store`, `__pycache__`, `*.pyc`, `node_modules`, `.venv`, `.claude`, `.idea`, `.vscode`, plus each entry's own `exclude` list.

Requirements: `bash`, `git`, `jq`, `rsync`.

## Add a skill

1. Create the skill in its own GitLab repository. Its `SKILL.md` frontmatter `name` must equal the id you register here.
2. Add an entry to `skills-registry.json`:

   ```json
   {
     "id": "my-skill",
     "name": "My Skill",
     "description": "One sentence for the catalog.",
     "source": "https://gitlab.com/ertiz/my-skill.git",
     "branch": "main",
     "source_path": ".",
     "destination": "skills/my-skill",
     "category": "Development & Engineering",
     "enabled": true,
     "exclude": []
   }
   ```

   | Field | Meaning |
   |---|---|
   | `id` | Unique; lowercase letters, digits, hyphens. Equals the `SKILL.md` `name`. |
   | `name`, `description`, `category` | Catalog text. `category` is optional. |
   | `source`, `branch` | HTTPS clone URL of the GitLab repository (no credentials in the URL) and the branch or tag to publish. |
   | `source_path` | Directory containing `SKILL.md`, relative to the repository root. `"."` when the skill is the repository root. |
   | `destination` | Always `skills/<id>`. |
   | `enabled` | `false` stops syncing and validating the skill; its existing copy stays until you delete it. |
   | `exclude` | Optional rsync exclude patterns for repository files that are not part of the skill. |

3. Run `scripts/sync-skills.sh my-skill && scripts/validate-skills.sh`.
4. Add a row to the catalog table above, commit, and push.

## Remove a skill

Delete its registry entry and its `skills/<id>` directory in the same commit.

## License

[MIT](LICENSE)

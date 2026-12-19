# Agent installation guide

When a user supplies a local path to this repository and asks to install the
skill:

1. Treat the supplied path as the source repository. Do not assume it is the
   target application repository.
2. Read `README.md`, `SKILL.md`, and `install.sh` before executing anything.
3. Confirm whether the user requested global or project-local installation.
   If unspecified, use global installation.
4. Run the repository's installer:
   - Global: `bash "/path/to/skill-repository/install.sh" --global`
   - Project-local: `bash "/path/to/skill-repository/install.sh" --project "/path/to/project"`
5. Do not manually copy or rewrite `SKILL.md` if the installer succeeds.
6. Verify each expected symlink with `ls -la` and confirm its target is the
   supplied skill repository. For Claude Code, also check the command links:
   `ls ~/.claude/commands/geolab*.md` (or the project's `.claude/commands/`)
   lists one file per file in `commands/`.
7. If a destination is a real file/directory, do not overwrite it. Report the
   conflict and ask whether the user wants to back it up or merge it.
8. Do not install or reconfigure `glab`, change authentication, create tokens,
   or modify GitLab projects unless separately requested.
9. Report installed locations, skipped/conflicting locations, and whether the
   agent must be restarted to discover the skill.

The skill's operational rules apply to GitLab-backed coding work. Do not claim
that installing the skill starts a persistent background monitor; monitoring
requires an agent/runtime process to be launched for a specific pipeline.

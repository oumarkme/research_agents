---
name: git-versioning
description: 'Use when committing, tagging, versioning, or writing docs, changelogs, or pull requests for a software project: every fix +0.0.1, every new function +0.1.0, major only on request, a bump check before each commit, commits without asking, never pushes unasked, no mention of Claude. Not for code style (coding-style).'
---

# Git versioning and clean commits

## Version rule

Every commit that changes the project changes the version; there is no exception for small changes.

* Format `vx.x.x` (major.minor.patch). A new project starts at v0.1.0.
* **Fix: always patch +0.0.1.** A bug fix, a wrong result or doc corrected, a test or CI repair, or any other change that adds no new function.
* **New function: always minor +0.1.0**, patch reset to 0. A new feature, skill, script, option, or behavior.
* **Major +1.0.0 only when the user asks for it in their own words.**
* One fix or one function per commit when you can. If a commit must hold several, bump once per item in order (two new functions: +0.2.0) and list each in the changelog.
* The only commit without a bump repairs the previous commit before it is pushed (a file left out, a typo in it): use `git commit --amend` and `--kind none`.
* Apply the bump yourself in the same commit as the edit, without asking. Keep one source of truth for the version (package file, `VERSION`, or plugin manifest) and match it in the README and changelog. Tag a release (`vx.x.x`) only when the user asks.
* Before each commit, stage everything, then run `python ${CLAUDE_SKILL_DIR}/scripts/check_bump.py --kind fix|feature|major|none` in the repository (add `--file PATH` when it lists several version files). Fix every FAIL before committing.

## When to commit and push

* **Commit on your own judgment, without asking.** Commit when a unit of work is finished and checked: one fix or one function done, its version bumped, and its tests or checks run and read. Do not ask "should I commit?"; say in the report what you committed (hash, subject, version).
* Do not commit half-done work, failing tests you introduced, secrets, large data, or files you did not mean to change. If the user's own `CLAUDE.md` says to ask before committing, follow it instead.
* **Never push on your own.** Push, force-push, open a pull request, or push tags only when the user says so in this conversation. Report how many local commits are waiting when work ends.

## Project defaults

Every project gets an MIT `LICENSE`, a README for strangers (`project-readme`), a `.gitignore`, and one version file: `references/project-defaults.md`.

## Commits, docs, and pull requests

Nothing that reaches GitHub names Claude, Anthropic, or AI assistance. The commit author and committer stay the user's own git identity.

* Commit messages: imperative subject under about 72 characters, then a body that says why. No `Co-Authored-By` trailer for Claude or Anthropic, no "Generated with" line, no session link, no robot emoji.
* The same rule covers pull requests, changelogs, release notes, README, comments, docstrings, and branch and file names; git-ignored scratch notes are exempt.
* A functional reference the project needs (an API it calls) is not attribution.
* Before each commit, run `git diff --cached | grep -inE "claude|anthropic|co-authored"` and fix hits. Never rewrite pushed history unless the user asks.

## Enforced by the plugin hook

The plugin's `git_guard` hook checks every `git commit` and `git push` Claude runs, even when this skill is not loaded. It blocks a commit whose version is not exactly one step above the last commit, is not staged, is missing from a tracked README or changelog, or whose message names Claude. A major bump, `git push`, and `gh pr create` ask the user. Repositories without a version file are left alone. When it blocks, fix the cause; never work around it (for example with `--no-verify`, another shell, or editing history).

Claude Code adds attribution to commits and pull requests by default; tell the user once how to turn it off: `references/attribution.md`.

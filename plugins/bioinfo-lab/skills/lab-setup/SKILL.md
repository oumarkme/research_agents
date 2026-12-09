---
name: lab-setup
description: 'Use when the user asks to set up, audit, or optimize their Claude Code setup: CLAUDE.md and settings.json at global, project, or local scope. Not for README files (project-readme).'
disable-model-invocation: true
---

# Lab setup: CLAUDE.md and settings.json

Helps the user get a correct, compact setup at the right scope. CLAUDE.md guides the model; `settings.json` is what Claude Code enforces (permissions, hooks, environment, attribution). Read and write local files only; fetch nothing except the current Claude Code memory and settings documentation when the references may be stale. Details: `${CLAUDE_SKILL_DIR}/references/scopes.md` (CLAUDE.md), `${CLAUDE_SKILL_DIR}/references/settings.md` (settings.json), `${CLAUDE_SKILL_DIR}/references/topics.md` (what to add).

1. **Target and scope.** Ask what to check (CLAUDE.md, settings.json, or both) and at which scope: **global** (`~/.claude/`), **project** (`./CLAUDE.md`, `.claude/settings.json`, shared through git), **local** (`./CLAUDE.local.md`, `.claude/settings.local.json`, personal). Managed settings set by an administrator are read, never edited.
2. **Read, do not edit yet.** Read every file at each chosen scope and the other scopes that apply. Report how they combine: CLAUDE.md files are concatenated (closer to the working directory is read last); settings follow a precedence order and merge lists (`settings.md`).
3. **Audit.** Report findings ranked blocker, major, minor.
   * CLAUDE.md: over the documented line target; contradictions within or across scopes; vague rules that cannot be checked; duplicates across scopes; rules in the wrong scope; content better as a path-scoped rule, a skill, or a hook; stale facts; secrets.
   * settings.json: the checklist in `settings.md` (invalid JSON, secrets, unsafe permissions, keys that have no effect at that scope, deprecated keys, conflicts across scopes, broken hook commands).
   * Across both: a CLAUDE.md rule that must always hold belongs in a hook or permission rule; a settings entry that only states a preference belongs in CLAUDE.md.
4. **Missing file.** For a missing project CLAUDE.md, draft one from a read-only look at the project (README, build and test files), or suggest `/init`. Ask at most four questions. Offer the optional topics in `topics.md`; prescribe none.
5. **Propose a minimal diff** that keeps the user's wording, stays under the line target for CLAUDE.md, and keeps each settings file valid JSON. Say for each change what it does and which scope it lands in.
6. **Write only after explicit approval.** Copy each file to `<file>.bak-<date>` first and show the diff. After writing a settings file, parse it (`python -m json.tool <file>`) and restore the backup if it fails. Add local files to `.gitignore` only with approval.
7. **Confirm.** CLAUDE.md: `/memory` lists what loaded. settings.json: `/status` shows the setting sources, and `claude doctor` in a terminal lists rejected entries. Some changes need a new session.

Safety limits, whatever the request: never set `bypassPermissions`, `disableAllHooks`, or a broad allow such as `Bash(*)`; never remove a deny rule, a sandbox setting, or a hook the user did not name; never put a secret in a settings file (point to `apiKeyHelper` or the environment instead). If the user asks for one of these, explain the risk and let them make that edit themselves.

# settings.json scopes and audit

Checked against the Claude Code settings, permissions, and hooks documentation on 2026-12-09. Keys and modes change between releases: when a finding depends on one, check the current settings reference first. The JSON schema `https://json.schemastore.org/claude-code-settings.json` can lag behind new releases.

## Files and precedence

| Scope | File | Shared with |
|---|---|---|
| Managed | set by an administrator | everyone on the machine; read only |
| User (global) | `~/.claude/settings.json` | only you, all projects |
| Project | `.claude/settings.json` | the team, through git |
| Local | `.claude/settings.local.json` | only you, this project |

* Precedence, highest first: managed, command-line arguments, local, project, user. Environment variables are not a level in this order.
* Lists such as `permissions.allow` merge across scopes instead of replacing each other; a few model keys are exceptions (check the reference).
* Claude Code git-ignores `settings.local.json` only when it creates the file. A file made by hand needs a `.gitignore` entry.
* A few security keys in managed settings honor a stricter value from a lower scope.

## Permissions

* `permissions` holds `allow`, `ask`, `deny`, `defaultMode`, and `additionalDirectories`, plus switches such as `disableBypassPermissionsMode`.
* Deny rules are checked first, across all scopes. A matching ask rule still prompts when an allow rule also matches.
* Rule forms: `Bash(npm run test *)` (the older `Bash(npm run test:*)` still works as a trailing wildcard), `Read(./.env)`, `Edit(src/**)`, `WebFetch(domain:example.com)`. A path pattern in an allow rule is anchored to the working directory; in a deny or ask rule it matches at any depth.
* `defaultMode`: `default`, `acceptEdits`, `plan`, `auto`, `dontAsk`, `bypassPermissions`. `auto` and `bypassPermissions` take effect only from user or managed settings, not from project or local files.

## Other keys worth checking

`$schema` (editor validation), `env`, `hooks` (event, then matcher groups, each with `type` and `command`), `model`, `outputStyle`, `statusLine`, `attribution` (an object with `commit`, `pr`, and `sessionUrl`; it replaces the deprecated `includeCoAuthoredBy`), `cleanupPeriodDays` (a number), `enabledPlugins`, `sandbox`, `skillListingBudgetFraction`, `apiKeyHelper` (a command that prints a credential), `disableAllHooks`.

## Audit checklist

Blocker
* The file is not valid JSON, or Claude Code rejects an entry (`claude doctor`).
* A token, password, or API key written in the file (in `env` or elsewhere).
* `defaultMode: bypassPermissions`, `Bash(*)`, or an allow rule that covers deletion, `sudo`, `curl | sh`, or pushes.
* No deny rule for files that hold secrets the project has (`.env`, key files, credential folders).

Major
* A key set where it has no effect (`auto` or `bypassPermissions` in a project or local file).
* The same rule allowed in one scope and denied or asked in another, or a personal rule in the shared project file.
* A deprecated key (`includeCoAuthoredBy`) or a type error (a string where a number is expected).
* A hook whose command or script path does not exist, or that runs a network download.
* `settings.local.json` tracked by git.

Minor
* Allow rules for commands or folders the project no longer uses; duplicates across scopes.
* No `$schema` line.
* Older `:*` rule form, where the user wants consistency.

## Options to offer (a menu, not a default)

* Hide Claude attribution in commits and pull requests (`attribution`), if the user's projects follow `git-versioning`.
* Deny reads of secret files; allow the read-only commands the user runs every day (tests, `git status`, `git diff`), in the scope where they belong.
* Raise `skillListingBudgetFraction` if `/doctor` reports skill descriptions dropped from the listing.
* Move a must-always rule from CLAUDE.md into a hook or permission rule, and a pure preference from settings into CLAUDE.md.

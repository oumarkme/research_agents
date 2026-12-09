# CLAUDE.md scopes

Checked against the Claude Code memory documentation on 2026-12-09; check it again if behavior differs.

| Scope | File | Shared with | Put here |
|---|---|---|---|
| Managed | set by an administrator | everyone on the machine | organization policy (not edited here) |
| Global (user) | `~/.claude/CLAUDE.md` | only you, all projects | personal preferences that hold in every project |
| Project | `./CLAUDE.md` or `./.claude/CLAUDE.md` | the team, through git | project facts, build and test commands, conventions |
| Local | `./CLAUDE.local.md` | only you, this project | personal notes for this project; git-ignore it |
| Subdirectory | `CLAUDE.md` in a subfolder | as the project | loads on demand when files there are read |

* All discovered files are concatenated, not overridden. Files closer to the working directory are read last.
* The file is delivered as context in a user message. It guides the model; it does not enforce anything.
* Target under 200 lines per file; longer files cost context and may lower adherence. Files over 4 MiB are skipped.
* `@path` imports (up to four hops deep; relative paths resolve from the importing file) organize content; the imported text still loads.
* `.claude/rules/*.md` (or `~/.claude/rules/`) with `paths` frontmatter load only when matching files are read.
* `/memory` lists what loaded; `/init` suggests improvements to an existing file.
* Anything that must always happen belongs in a hook or a permission rule in `settings.json` (`settings.md`), not in CLAUDE.md.

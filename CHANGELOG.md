# Changelog

Versions follow `major.minor.patch`. For versions before 2.10.0, see the git history.

## 2.15.0 (2026-12-10)

* `git_guard` no longer asks again for `git push`, `gh pr create`, or a major bump when the user's latest prompt already asked for that action. It reads the prompt from the session transcript and matches English and Chinese wording (push, PR, pull request, major, 推上, 大版本). Each action needs its own request; a request to open a PR does not cover a push.

## 2.14.2 (2026-12-09)

* New projects set up by `git-versioning` now get a GPL-3.0-or-later `LICENSE` instead of MIT, with the GNU notice in the README and the SPDX identifier in package metadata; the `project-readme` template header follows. Existing projects keep their license unless the user asks.

## 2.14.1 (2026-12-09)

* Changed the plugin license from MIT to GPL-3.0-or-later (`LICENSE`, `plugins/bioinfo-lab/LICENSE`, `plugin.json`, README). Versions up to 2.14.0 stay available under MIT.

## 2.14.0 (2026-12-09)

* Renamed `claude-md-setup` to `lab-setup`; type `/bioinfo-lab:lab-setup` instead of the old command.
* `lab-setup` now also audits and improves `settings.json` at user, project, and local scope: precedence and list merging, permission rules and modes, keys that have no effect at their scope, deprecated keys, secrets, broken hook commands, and git-ignored local files (`references/settings.md`, checked against the Claude Code docs on 2026-12-09). It backs up each file, writes only after approval, re-parses the JSON, and never weakens permissions, hooks, or the sandbox.

## 2.13.4 (2026-12-09)

* Every skill description now ends with "Not for ... (skill)" naming the right neighbor skill, as the contributing rules require.
* Fixed the remaining contradictions and errors from a second full review: `git-versioning` asked for a +0.2.0 bump the hook rejects (now one commit per item); README rows for `claude-md-setup`, `slides`, the `reviewer` tools, the hook, and the version files; wrong skill pointers in `polyploid-genotyping-dosage`, `omics-statistics-and-batch`, and the skill map; one label vocabulary in `writing` sources; exit-code handling in `update`; AI disclosure in `research-ethics`; progress messages a forked run cannot send in `sequencing-pipelines`; and an unverifiable citation removed from `ai-tools-in-analysis`.

## 2.13.3 (2026-12-09)

* Fixed findings from a full read of all 91 skills: one source-label vocabulary (`verified`, `snippet`, `blocked`) across lookup skills; pointers to `independent-review`, `second-opinion`, `long-analysis-job`, and the ethics and data-governance skills where a step needs them; broken reference paths; duplicated sections and seed lines; stale text about hooks and `CLAUDE.md` in the READMEs and design notes; and hard-coded versions and limits that should be looked up.

## 2.13.2 (2026-12-09)

* `evals/run.sh` copies the suite into the plugin for the run instead of linking it, because `claude plugin eval` now refuses a link that points outside the plugin. It copies results back to `evals/results/` (git-ignored) and removes the copy.

## 2.13.1 (2026-12-09)

* Shortened every skill description to about 145 characters on average (19,014 to 13,342 characters in total), so the skill listing no longer drops the descriptions of the last third of the skills.

## 2.13.0 (2026-12-09)

* `git-versioning` makes the version rule strict: every fix +0.0.1, every new function +0.1.0, major only when the user asks, and no commit without a bump except a repair of the previous unpushed commit.
* Added `check_bump.py`, which compares the staged version with HEAD for `fix`, `feature`, `major`, or `none` and checks that the README and changelog name it. It finds `VERSION`, `pyproject.toml`, `package.json`, `Cargo.toml`, `DESCRIPTION`, or a plugin manifest.
* Claude now commits finished, checked work without asking and never pushes, opens pull requests, or pushes tags unless the user says so.
* Added the plugin's first hook, `git_guard` (PreToolUse on Bash). It blocks a `git commit` whose version is not exactly one step above the last commit, is not staged, is missing from a tracked README or changelog, or whose message carries Claude attribution, and asks before a major bump, `git push`, or `gh pr create`. Repositories without a version file are left alone. The design principles now allow this one hook.

## 2.12.0 (2026-12-09)

* Added the `code-check` skill and its `code-reviewer` agent (opus, high, read-only). The main session can run it on its own after a non-trivial code change, so a Sonnet main session gets an Opus review without switching models.
* Added the `second-opinion` skill and its `consultant` agent (opus, high, read-only). The main session runs it when the same error survives two fixes or a design choice is stuck; `coding-style` and `troubleshooting-failed-jobs` point to it. It replaces the `/advisor` suggestion in `lab-team`, `start-here`, and the READMEs.
* The README suggests Sonnet as the main model for coding, with `code-check`, `independent-review`, and `second-opinion` handing work to Opus.

## 2.11.0 (2026-12-09)

* Added four plugin agents: `fact-checker`, `literature-reviewer`, `reviewer`, and `pipeline-runner`. Each sets the model, effort, and tools for one forked skill (`fact-lookup`, `literature-review`, `independent-review`, `long-analysis-job`) and preloads `lab-rules` and the skills the job needs.
* The four forked skills now wait for their result (`background: false`); `fact-lookup` and `independent-review` ran in the background by default before.
* `lab-team`, `start-here`, `lab-rules`, and the READMEs describe the agents. CI checks that each agent and the skills it names exist, and that forked skills name agents with the `bioinfo-lab:` prefix.
* The poppler test keeps the rest of the environment, so it also passes on Windows.

## 2.10.1 (2026-12-01)

* CI now also checks skill names, pointers between skills, named files, skill counts, the changelog version, and Python syntax. It installs OpenCC, so the Taiwan-spelling test runs, and uses current action versions.

## 2.10.0 (2026-12-01)

* Added the `office-files` skill: Word, Excel, and PowerPoint files use the official document skills when the session lists them, and Python libraries otherwise. The plugin declares no dependency on them.
* `slides` also runs the package validator of the `pptx` skill when that skill is available.

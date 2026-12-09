# Maintainer notes (this repository only; not shipped in the plugin)

* Plugin version `vx.x.x` in `plugins/bioinfo-lab/.claude-plugin/plugin.json`, the README, and `CHANGELOG.md` must agree (`marketplace.json` has no version field). Every commit bumps it in the same change: every fix +0.0.1, every new function +0.1.0, major +1.0.0 only when the owner asks. Before committing, stage and run `python plugins/bioinfo-lab/skills/git-versioning/scripts/check_bump.py --kind fix|feature|major|none --file plugins/bioinfo-lab/.claude-plugin/plugin.json`.
* Commit finished, checked work on your own judgment without asking; never push, open a pull request, or push tags unless the owner says so in the conversation. No Claude attribution in commits.
* Code style: Google style guides (Python, R, Bash); nf-core conventions for Nextflow.
* The plugin stays generic: no site-specific values, one hook only (`hooks/git_guard.py`, which enforces `git-versioning`), no `userConfig`, no plugin `settings.json`, no permission rules. Environment, safety, privacy, and language belong in the user's own `CLAUDE.md`.
* Agents stay few: one per forked skill, only where a job needs its own model, effort, or tool set. Skills carry the know-how; an agent preloads them and sets the tier.
* Check before a release: `claude plugin validate .` (in `plugins/bioinfo-lab`) and `python -m pytest plugins/bioinfo-lab/tests -q`; from the repository root, `python .github/scripts/check_metadata.py` (needs PyYAML).

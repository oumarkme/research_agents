# Project defaults

Every project that follows `git-versioning` has, at the repository root:

* **`LICENSE`:** MIT unless the user names another license. Copyright line: the current year and the holder's name from the user (or `git config user.name`; ask if neither is known). Mirror the license in the package metadata.
* **`README.md`:** written for strangers who may want to use the project, on GitHub's first screen. Follow `project-readme`: tagline, what and why, install, a tested quick start, usage, status, version, license, and where to get help (issues). Update it in the same change as the code.
* **`.gitignore`** for the language and tooling, with scratch notes, credentials, and large data excluded; never commit secrets.
* **Version file** as the single source of truth for the version rule: `VERSION`, `pyproject.toml`, `package.json`, `Cargo.toml`, `DESCRIPTION`, or `.claude-plugin/plugin.json`.

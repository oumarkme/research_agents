# Project defaults

Every project that follows `git-versioning` has, at the repository root:

* **`LICENSE`:** GPL-3.0-or-later unless the user names another license. `LICENSE` holds the unchanged GPL-3.0 text (https://www.gnu.org/licenses/gpl-3.0.txt). The README's License section gives the copyright line and the GNU notice with "either version 3 of the License, or (at your option) any later version". Copyright line: the current year and the holder's name from the user (or `git config user.name`; ask if neither is known). Package metadata uses the SPDX identifier `GPL-3.0-or-later` (R `DESCRIPTION`: `GPL (>= 3)`). Change the license of an existing project only when the user asks.
* **`README.md`:** written for strangers who may want to use the project, on GitHub's first screen. Follow `project-readme`: tagline, what and why, install, a tested quick start, usage, status, version, license, and where to get help (issues). Update it in the same change as the code.
* **`.gitignore`** for the language and tooling, with scratch notes, credentials, and large data excluded; never commit secrets.
* **Version file** as the single source of truth for the version rule: `VERSION`, `pyproject.toml`, `package.json`, `Cargo.toml`, `DESCRIPTION`, or `.claude-plugin/plugin.json`.

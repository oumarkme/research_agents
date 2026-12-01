# Changelog

Versions follow `major.minor.patch`. For versions before 2.10.0, see the git history.

## 2.10.1 (2026-12-01)

* CI now also checks skill names, pointers between skills, named files, skill counts, the changelog version, and Python syntax. It installs OpenCC, so the Taiwan-spelling test runs, and uses current action versions.

## 2.10.0 (2026-12-01)

* Added the `office-files` skill: Word, Excel, and PowerPoint files use the official document skills when the session lists them, and Python libraries otherwise. The plugin declares no dependency on them.
* `slides` also runs the package validator of the `pptx` skill when that skill is available.

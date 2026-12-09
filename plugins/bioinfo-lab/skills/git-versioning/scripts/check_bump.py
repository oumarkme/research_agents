#!/usr/bin/env python3
"""Checks that the staged version bump matches the kind of change.

Usage:
  python check_bump.py --kind {fix,feature,major,none} [--file PATH] [--repo DIR]

Compares the version in the staged version file with the one in HEAD:
  fix      patch +0.0.1            (1.4.2 -> 1.4.3)
  feature  minor +0.1.0, patch 0   (1.4.2 -> 1.5.0)
  major    major +1.0.0, rest 0    (1.4.2 -> 2.0.0; only when the user asked)
  none     version unchanged       (only to repair the previous unpushed commit)
A first commit must start at 0.1.0 (or 1.0.0 with --kind major). Staged
README.md and CHANGELOG.md, when tracked, must name the new version.

The version file is found among tracked files (VERSION, pyproject.toml,
package.json, Cargo.toml, DESCRIPTION, .claude-plugin/plugin.json); pass
--file when there is more than one. Exit status: 0 bump correct, 1 wrong or
missing bump, 2 usage error or no version file. Changes nothing.
"""
import argparse
import json
import re
import subprocess
import sys

CANDIDATES = ("VERSION", "pyproject.toml", "package.json", "Cargo.toml",
              "DESCRIPTION", "plugin.json")
SEMVER = re.compile(r"^v?(\d+)\.(\d+)\.(\d+)$")
DOCS = ("README.md", "CHANGELOG.md")


def git(repo, *args):
    """Runs git in repo; returns stdout, or None when git fails."""
    result = subprocess.run(["git", "-C", repo, *args], capture_output=True,
                            text=True, encoding="utf-8")
    return result.stdout if result.returncode == 0 else None


def find_version_files(repo):
    """Returns tracked or staged paths whose base name is a version file."""
    listing = git(repo, "ls-files", "--cached") or ""
    found = []
    for path in listing.splitlines():
        name = path.rsplit("/", 1)[-1]
        if name not in CANDIDATES:
            continue
        if name == "plugin.json" and not path.endswith(
                ".claude-plugin/plugin.json"):
            continue
        found.append(path)
    return found


def read_version(path, text):
    """Returns the version string declared in a version file, or None."""
    name = path.rsplit("/", 1)[-1]
    if name.endswith(".json"):
        try:
            value = json.loads(text).get("version")
        except (ValueError, AttributeError):
            return None
        return str(value) if value is not None else None
    if name == "VERSION":
        return text.strip() or None
    if name == "DESCRIPTION":
        match = re.search(r"^Version:\s*(\S+)", text, re.MULTILINE)
        return match.group(1) if match else None
    # TOML: the first version key in [project], [tool.poetry], or [package].
    section = None
    for line in text.splitlines():
        header = re.match(r"^\s*\[([^\]]+)\]", line)
        if header:
            section = header.group(1).strip()
            continue
        if section in ("project", "tool.poetry", "package"):
            match = re.match(r'^\s*version\s*=\s*["\']([^"\']+)["\']', line)
            if match:
                return match.group(1)
    return None


def parse(version):
    """Returns (major, minor, patch) for x.y.z or vx.y.z, else None."""
    match = SEMVER.match(version or "")
    return tuple(int(g) for g in match.groups()) if match else None


def expected(old, kind):
    """Returns the version tuple the kind of change requires."""
    major, minor, patch = old
    if kind == "fix":
        return (major, minor, patch + 1)
    if kind == "feature":
        return (major, minor + 1, 0)
    if kind == "major":
        return (major + 1, 0, 0)
    return old


def fmt(version):
    return ".".join(map(str, version))


def check(repo, path, kind):
    """Returns (problems, old, new) for the staged bump in path."""
    staged = git(repo, "show", f":{path}")
    if staged is None:
        return [f"{path} is not staged or tracked"], None, None
    new_text = read_version(path, staged)
    new = parse(new_text)
    if new is None:
        return [f"{path}: version {new_text!r} is not x.y.z"], None, None
    head = git(repo, "show", f"HEAD:{path}")
    old_text = read_version(path, head) if head is not None else None
    if old_text is None:
        first = (1, 0, 0) if kind == "major" else (0, 1, 0)
        problems = [] if new == first else [
            f"first version should be {fmt(first)}, found {fmt(new)}"]
        return problems, None, new
    old = parse(old_text)
    if old is None:
        return [f"HEAD version {old_text!r} is not x.y.z"], None, new
    want = expected(old, kind)
    problems = []
    if new != want:
        problems.append(f"{kind} needs {fmt(old)} -> {fmt(want)}, "
                        f"found {fmt(new)}")
    return problems, old, new


def check_docs(repo, new, problems):
    """Staged README and CHANGELOG, when tracked, must name the new version."""
    tracked = set((git(repo, "ls-files", "--cached") or "").splitlines())
    for doc in DOCS:
        if doc not in tracked:
            continue
        text = git(repo, "show", f":{doc}") or ""
        if fmt(new) not in text:
            problems.append(f"{doc} does not mention {fmt(new)}")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--kind", required=True,
                        choices=("fix", "feature", "major", "none"))
    parser.add_argument("--file", help="version file, relative to the repo")
    parser.add_argument("--repo", default=".", help="repository directory")
    args = parser.parse_args(argv)
    root = git(args.repo, "rev-parse", "--show-toplevel")
    if root is None:
        print(f"not a git repository: {args.repo}", file=sys.stderr)
        return 2
    repo = root.strip()
    if args.file:
        path = args.file.replace("\\", "/")
    else:
        files = find_version_files(repo)
        if len(files) != 1:
            names = ", ".join(files) or "none"
            print(f"need --file: version files found: {names}",
                  file=sys.stderr)
            return 2
        path = files[0]
    problems, old, new = check(repo, path, args.kind)
    if new is not None and not problems and args.kind != "none":
        check_docs(repo, new, problems)
    for problem in problems:
        print(f"FAIL {problem}")
    if problems:
        return 1
    before = fmt(old) if old else "none"
    print(f"OK {path}: {before} -> {fmt(new)} ({args.kind})")
    return 0


if __name__ == "__main__":
    sys.exit(main())

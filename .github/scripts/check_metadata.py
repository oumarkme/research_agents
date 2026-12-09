#!/usr/bin/env python3
"""Checks versions, skill front matter, cross-references, and counts.

Usage: python .github/scripts/check_metadata.py [repository_root]

Prints one GitHub "::error::" line per problem. Exit status: 0 clean, 1 failed.
Needs PyYAML.
"""
import json
import re
import sys
from pathlib import Path

import yaml

DESCRIPTION_LIMIT = 400  # characters; the platform truncates at 1,536
LINE_LIMIT = 500
SIZE_WARNING = 4096  # bytes

FRONT_MATTER = re.compile(r"\A---\r?\n(.*?)\r?\n---\r?\n", re.DOTALL)
# "(slug)" after "Not for"; "(/code-review)" names a command, not a skill.
POINTER = re.compile(r"\(([a-z0-9]+(?:-[a-z0-9]+)*)\)")
SKILL_DIR_PATH = re.compile(r"\$\{CLAUDE_SKILL_DIR\}/([^\s`\"')]+)")
# A backticked path inside the skill's own folder, written in SKILL.md.
LOCAL_PATH = re.compile(r"`((?:references|scripts|templates)/[^`\s]+)`")


def read(path):
    """Returns the file's text."""
    return path.read_text(encoding="utf-8")


def check_versions(root, plugin, errors):
    """README, CHANGELOG, and marketplace versions must match plugin.json."""
    manifest = json.loads(read(plugin / ".claude-plugin/plugin.json"))
    version = manifest["version"]
    match = re.search(r"Version:\s*(\d+(?:\.\d+)*[-\w.]*)",
                      read(root / "README.md"))
    readme = match.group(1) if match else None
    if readme != version:
        errors.append(f"README.md version {readme} != plugin.json {version}")
    match = re.search(r"^## (\d+\.\d+\.\d+)", read(root / "CHANGELOG.md"),
                      re.MULTILINE)
    latest = match.group(1) if match else None
    if latest != version:
        errors.append(
            f"CHANGELOG.md latest entry {latest} != plugin.json {version}")
    market = json.loads(read(root / ".claude-plugin/marketplace.json"))
    found = {}
    if "version" in market:
        found["marketplace.json"] = market["version"]
    if "version" in market.get("metadata", {}):
        found["marketplace.json metadata"] = market["metadata"]["version"]
    for entry in market.get("plugins", []):
        if entry.get("name") != "bioinfo-lab":
            continue
        if "version" in entry:
            found["marketplace.json plugin entry"] = entry["version"]
        if entry.get("description") != manifest["description"]:
            errors.append(
                "marketplace.json description differs from plugin.json")
    for where, other in found.items():
        if other != version:
            errors.append(f"{where} version {other} != plugin.json {version}")
    print(f"plugin.json {version}; README {readme}; CHANGELOG {latest}; "
          f"marketplace {found or 'no version field'}")
    return manifest


def front_matter(path, errors):
    """Returns the parsed front matter as a dict, or None after an error."""
    match = FRONT_MATTER.match(read(path))
    if not match:
        errors.append(f"{path}: no front matter")
        return None
    try:
        front = yaml.safe_load(match.group(1))
    except yaml.YAMLError as error:
        reason = " ".join(str(error).split())
        errors.append(f"{path}: invalid YAML in front matter: {reason}")
        return None
    if not isinstance(front, dict):
        errors.append(f"{path}: front matter is not a mapping")
        return None
    return front


def check_skill(path, skills, errors):
    """Checks one SKILL.md and returns its front matter, or None."""
    text = read(path)
    front = front_matter(path, errors)
    if front is None:
        return None
    for key in ("name", "description"):
        if not str(front.get(key) or "").strip():
            errors.append(f"{path}: front matter lacks {key}")
    folder = path.parent.name
    if front.get("name") and front["name"] != folder:
        errors.append(
            f"{path}: name {front['name']} differs from folder {folder}")
    description = str(front.get("description") or "")
    if len(description) > DESCRIPTION_LIMIT:
        errors.append(f"{path}: description is {len(description)} characters "
                      f"(limit {DESCRIPTION_LIMIT})")
    _, marker, pointers = description.partition("Not for")
    if marker:
        for target in POINTER.findall(pointers):
            if target not in skills:
                errors.append(f"{path}: points to missing skill {target}")
    if len(text.splitlines()) > LINE_LIMIT:
        errors.append(f"{path}: more than {LINE_LIMIT} lines")
    size = path.stat().st_size
    if size > SIZE_WARNING:
        print(f"::warning file={path}::SKILL.md is {size} bytes "
              f"(limit {SIZE_WARNING})")
    return front


def check_paths(skill_dir, errors):
    """Every bundled file that a skill names must exist."""
    for path in sorted(skill_dir.rglob("*.md")):
        text = read(path)
        names = [n.rstrip(".,;:") for n in SKILL_DIR_PATH.findall(text)]
        if path.name == "SKILL.md":
            names += LOCAL_PATH.findall(text)
        for name in names:
            if "<" in name or "*" in name:
                continue  # a placeholder, not a file
            if not (skill_dir / name).exists():
                errors.append(f"{path}: names a missing file: {name}")


def check_counts(root, plugin, manifest, count, errors):
    """The skill count in the manifest and both READMEs must be current."""
    if f"{count} skills" not in manifest["description"]:
        errors.append(f"plugin.json description should state {count} skills")
    for path in (root / "README.md", plugin / "README.md"):
        for stated in re.findall(r"\b(\d+) skills\b", read(path)):
            if int(stated) != count:
                errors.append(
                    f"{path}: states {stated} skills, found {count}")


def as_list(value):
    """Returns a front-matter list, accepting a comma-separated string."""
    if isinstance(value, str):
        return [v.strip() for v in value.split(",") if v.strip()]
    return list(value or [])


def check_agents(plugin, skills, skill_fronts, errors):
    """Each agent names real skills; each forked skill names a real agent."""
    agents = set()
    for path in sorted((plugin / "agents").glob("*.md")):
        front = front_matter(path, errors)
        if front is None:
            continue
        agents.add(path.stem)
        if front.get("name") != path.stem:
            errors.append(f"{path}: name {front.get('name')} differs from "
                          f"file name {path.stem}")
        for key in ("description", "model", "effort"):
            if not str(front.get(key) or "").strip():
                errors.append(f"{path}: front matter lacks {key}")
        for skill in as_list(front.get("skills")):
            if skill not in skills:
                errors.append(f"{path}: preloads missing skill {skill}")
    for path, front in skill_fronts.items():
        agent = str(front.get("agent") or "")
        if agent in agents:
            errors.append(
                f"{path}: write agent {agent} as bioinfo-lab:{agent}")
        elif agent.startswith("bioinfo-lab:"):
            if agent.split(":", 1)[1] not in agents:
                errors.append(f"{path}: names missing agent {agent}")
            for key in ("model", "effort"):
                if key in front:
                    errors.append(f"{path}: {key} belongs in agent {agent}")
    print(f"{len(agents)} agents checked")


def main(argv):
    """Runs every check and returns the exit status."""
    if any(a in ("-h", "--help") for a in argv):
        print(__doc__)
        return 0
    root = Path(argv[0] if argv else ".")
    plugin = root / "plugins/bioinfo-lab"
    errors = []
    manifest = check_versions(root, plugin, errors)
    files = sorted((plugin / "skills").glob("*/SKILL.md"))
    skills = {f.parent.name for f in files}
    fronts = {}
    for path in files:
        front = check_skill(path, skills, errors)
        if front is not None:
            fronts[path] = front
    for skill_dir in sorted(p for p in (plugin / "skills").iterdir()
                            if p.is_dir()):
        check_paths(skill_dir, errors)
    check_counts(root, plugin, manifest, len(files), errors)
    check_agents(plugin, skills, fronts, errors)
    for error in errors:
        print(f"::error::{error}")
    print(f"{len(files)} skills checked, {len(errors)} error(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

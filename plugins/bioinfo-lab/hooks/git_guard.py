#!/usr/bin/env python3
"""PreToolUse hook that enforces the git-versioning rules on Bash commands.

Reads the hook input (JSON) on stdin. For each `git commit` in the command:
  * The project's version file must differ from the last commit by exactly
    one step: patch +0.0.1, minor +0.1.0 (patch 0), or major +1.0.0 (rest 0).
    A major bump asks the user. `--amend` compares with the commit before.
  * The version file must be staged, or be added in the same command
    (`git add`, `git commit -a`).
  * Tracked README.md and CHANGELOG.md must name the new version.
  * The message must not carry Claude attribution.
Every `git push`, `gh pr create`, and major bump asks the user first, unless
the user's latest prompt in the session transcript already asks for it.

Repositories without a version file are left alone. Exit status 2 blocks the
command and shows the reason to Claude; a JSON reply asks the user.
"""
import json
import os
import re
import shlex
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills" /
                       "git-versioning" / "scripts"))
import check_bump  # noqa: E402  pylint: disable=wrong-import-position

ATTRIBUTION = re.compile(
    r"co-authored-by:[^\n]*(claude|anthropic)|generated with \[?claude",
    re.IGNORECASE)
SEPARATORS = re.compile(r"&&|\|\||;|\||\n")
ASCII_WORD = r"(?<![A-Za-z]){}(?![A-Za-z])"  # \b fails next to CJK text
REQUESTS = {
    "push": re.compile(ASCII_WORD.format("push(es|ed|ing)?") +
                       "|推上|推送|推到", re.IGNORECASE),
    "pr": re.compile(ASCII_WORD.format("PRs?") +
                     "|pull request|合併請求", re.IGNORECASE),
    "major": re.compile(ASCII_WORD.format("major") +
                        r"|\d+\.0\.0\b|大版本|主版本", re.IGNORECASE),
}
PREFERRED = (".claude-plugin/plugin.json", "VERSION", "pyproject.toml",
             "package.json", "Cargo.toml", "DESCRIPTION")


def git(repo, *args):
    return check_bump.git(repo, *args)


def segments(command):
    """Splits a shell command into token lists, one per simple command."""
    parts = []
    for chunk in SEPARATORS.split(command):
        try:
            tokens = shlex.split(chunk, posix=True)
        except ValueError:
            tokens = chunk.split()
        while tokens and re.match(r"^\w+=", tokens[0]):
            tokens = tokens[1:]  # VAR=value prefixes
        if tokens:
            parts.append(tokens)
    return parts


def git_call(tokens, cwd):
    """Returns (subcommand, args, repo dir) for a git call, else None."""
    if not tokens or Path(tokens[0]).name not in ("git", "git.exe"):
        return None
    repo = cwd
    rest = tokens[1:]
    while rest and rest[0].startswith("-"):
        if rest[0] == "-C" and len(rest) > 1:
            repo = os.path.join(repo, rest[1])
            rest = rest[2:]
        elif rest[0] == "-c" and len(rest) > 1:
            rest = rest[2:]
        else:
            rest = rest[1:]
    if not rest:
        return None
    return rest[0], rest[1:], repo


def version_file(repo):
    """Returns the project's version file path, or None if it has none."""
    files = check_bump.find_version_files(repo)
    for suffix in PREFERRED:
        for path in files:
            if path == suffix or path.endswith("/" + suffix):
                return path
    return files[0] if files else None


def read(repo, path):
    try:
        return (Path(repo) / path).read_text(encoding="utf-8")
    except OSError:
        return None


def check_commit(args, repo, command, adds):
    """Returns (problems, ask_reason) for one git commit."""
    problems = []
    message = command
    for flag in ("-F", "--file"):
        if flag in args and args.index(flag) + 1 < len(args):
            message += read(repo, args[args.index(flag) + 1]) or ""
    if ATTRIBUTION.search(message):
        problems.append("the commit message names Claude or Anthropic "
                        "(Co-Authored-By or 'Generated with'); remove it")
    root = git(repo, "rev-parse", "--show-toplevel")
    if root is None:
        return problems, None
    root = root.strip()
    path = version_file(root)
    if path is None:
        return problems, None
    amend = "--amend" in args
    base = "HEAD~1" if amend else "HEAD"
    if git(root, "rev-parse", "--verify", "-q", base) is None:
        return problems, None  # first commit: check_bump covers 0.1.0
    if git(root, "rev-parse", "--verify", "-q", "MERGE_HEAD") is not None:
        return problems, None  # concluding a merge keeps the merged version
    old_file = git(root, "show", f"{base}:{path}")
    if old_file is None:
        return problems, None  # the version file is new in this commit
    old = check_bump.parse(check_bump.read_version(path, old_file))
    new = check_bump.parse(check_bump.read_version(path,
                                                   read(root, path) or ""))
    if old is None or new is None:
        problems.append(f"{path}: cannot read an x.y.z version")
        return problems, None
    steps = {check_bump.expected(old, k): k
             for k in ("fix", "feature", "major")}
    kind = steps.get(new)
    if kind is None:
        problems.append(
            f"{path} is {check_bump.fmt(new)}; from {check_bump.fmt(old)} a "
            f"fix must be {check_bump.fmt(check_bump.expected(old, 'fix'))} "
            "and a new function "
            f"{check_bump.fmt(check_bump.expected(old, 'feature'))}. "
            "Bump the version in this commit (git-versioning)")
        return problems, None
    staged = git(root, "diff", "--cached", "--name-only") or ""
    all_flag = any(a == "-a" or a == "--all" or
                   (re.match(r"^-[a-zA-Z]+$", a) and "a" in a) for a in args)
    in_head = amend and check_bump.parse(check_bump.read_version(
        path, git(root, "show", f"HEAD:{path}") or "")) == new
    if (path not in staged.splitlines() and not adds and not all_flag
            and not in_head):
        problems.append(f"{path} has the new version but is not staged; "
                        "git add it")
    tracked = set((git(root, "ls-files") or "").splitlines())
    for doc in check_bump.DOCS:
        if doc in tracked and check_bump.fmt(new) not in (read(root, doc)
                                                          or ""):
            problems.append(f"{doc} does not mention {check_bump.fmt(new)}")
    ask = None
    if kind == "major" and not problems:
        ask = ("major", f"Major version bump {check_bump.fmt(old)} -> "
               f"{check_bump.fmt(new)}: allowed only when you asked for it.")
    return problems, ask


def decide(command, cwd):
    """Returns (block_reasons, ask_reasons) for a Bash command."""
    blocks, asks = [], []
    adds = False
    for tokens in segments(command):
        if tokens[:3] == ["gh", "pr", "create"]:
            asks.append(("pr", "Opening a pull request needs your "
                         "go-ahead."))
            continue
        call = git_call(tokens, cwd)
        if call is None:
            continue
        sub, args, repo = call
        if sub == "add":
            adds = True
        elif sub == "push":
            asks.append(("push", "Pushing needs your go-ahead "
                         "(git-versioning: never push unless the user says "
                         "so)."))
        elif sub == "commit":
            problems, ask = check_commit(args, repo, command, adds)
            blocks += problems
            if ask:
                asks.append(ask)
    return blocks, asks


def last_prompt(transcript):
    """Returns the text of the user's latest typed prompt, or ""."""
    text = ""
    try:
        with open(transcript, encoding="utf-8") as handle:
            for line in handle:
                try:
                    entry = json.loads(line)
                except ValueError:
                    continue
                if (entry.get("type") != "user" or entry.get("isMeta") or
                        entry.get("isSidechain")):
                    continue
                content = (entry.get("message") or {}).get("content")
                if isinstance(content, list):
                    if any(isinstance(c, dict) and
                           c.get("type") == "tool_result" for c in content):
                        continue
                    content = " ".join(
                        c.get("text", "") for c in content
                        if isinstance(c, dict) and c.get("type") == "text")
                if isinstance(content, str) and content.strip():
                    text = content
    except (OSError, TypeError):
        return ""
    return text


def main():
    try:
        data = json.load(sys.stdin)
    except ValueError:
        return 0
    if data.get("tool_name") != "Bash":
        return 0
    command = (data.get("tool_input") or {}).get("command") or ""
    if "git" not in command and "gh " not in command:
        return 0
    cwd = data.get("cwd") or os.getcwd()
    blocks, asks = decide(command, cwd)
    if asks:
        prompt = last_prompt(data.get("transcript_path"))
        asks = [reason for action, reason in asks
                if not REQUESTS[action].search(prompt)]
    if blocks:
        print("bioinfo-lab git guard blocked this command:\n- " +
              "\n- ".join(blocks), file=sys.stderr)
        return 2
    if asks:
        print(json.dumps({"hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "ask",
            "permissionDecisionReason": "bioinfo-lab: " + " ".join(asks)}}))
    return 0


if __name__ == "__main__":
    sys.exit(main())

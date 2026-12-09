import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

pytestmark = pytest.mark.skipif(shutil.which("git") is None,
                                reason="git not installed")
HOOK = Path(__file__).resolve().parents[1] / "hooks" / "git_guard.py"


def git(repo, *args):
    subprocess.run(["git", "-C", str(repo), *args], check=True,
                   capture_output=True)


def guard(command, cwd, tool="Bash"):
    payload = {"tool_name": tool, "tool_input": {"command": command},
               "cwd": str(cwd)}
    return subprocess.run(
        [sys.executable, "-I", "-B", str(HOOK)], input=json.dumps(payload),
        capture_output=True, text=True, encoding="utf-8")


@pytest.fixture
def repo(tmp_path):
    r = tmp_path / "repo"
    r.mkdir()
    git(r, "init", "-q")
    git(r, "config", "user.email", "t@example.org")
    git(r, "config", "user.name", "t")
    bump(r, "1.4.2")
    (r / "code.py").write_text("x = 1\n", encoding="utf-8")
    git(r, "add", "-A")
    git(r, "commit", "-q", "-m", "init")
    return r


def bump(repo, version, docs=True):
    (repo / "VERSION").write_text(version + "\n", encoding="utf-8")
    if docs:
        (repo / "README.md").write_text(f"Version {version}\n", "utf-8")
        (repo / "CHANGELOG.md").write_text(f"## {version}\n", "utf-8")


def asked(result):
    out = json.loads(result.stdout)["hookSpecificOutput"]
    return out["permissionDecision"] == "ask"


def test_other_commands_pass(repo):
    r = guard("ls -la && python run.py", repo)
    assert r.returncode == 0 and r.stdout == ""
    assert guard("git commit -m x", repo, tool="Read").returncode == 0


def test_commit_without_bump_blocked(repo):
    (repo / "code.py").write_text("x = 2\n", encoding="utf-8")
    git(repo, "add", "-A")
    r = guard('git commit -m "Fix x"', repo)
    assert r.returncode == 2
    assert "1.4.3" in r.stderr and "1.5.0" in r.stderr


@pytest.mark.parametrize("version", ["1.4.3", "1.5.0"])
def test_one_step_bump_passes(repo, version):
    bump(repo, version)
    git(repo, "add", "-A")
    r = guard('git commit -m "Change x"', repo)
    assert r.returncode == 0, r.stderr
    assert r.stdout == ""


@pytest.mark.parametrize("version", ["1.4.4", "1.5.1", "1.6.0", "1.4.2"])
def test_wrong_step_blocked(repo, version):
    bump(repo, version)
    git(repo, "add", "-A")
    assert guard('git commit -m "Change x"', repo).returncode == 2


def test_add_in_same_command_counts_as_staged(repo):
    bump(repo, "1.4.3")
    r = guard('git add -A && git commit -m "Fix x"', repo)
    assert r.returncode == 0, r.stderr
    assert guard('git commit -am "Fix x"', repo).returncode == 0


def test_unstaged_bump_blocked(repo):
    bump(repo, "1.4.3")
    r = guard('git commit -m "Fix x"', repo)
    assert r.returncode == 2 and "not staged" in r.stderr


def test_docs_must_name_version(repo):
    bump(repo, "1.4.3", docs=False)
    git(repo, "add", "-A")
    r = guard('git commit -m "Fix x"', repo)
    assert r.returncode == 2 and "README.md" in r.stderr


def test_attribution_blocked(repo):
    bump(repo, "1.4.3")
    git(repo, "add", "-A")
    cmd = ("git commit -F - <<'EOF'\nFix x\n\n"
           "Co-Authored-By: Claude Opus <noreply@anthropic.com>\nEOF")
    r = guard(cmd, repo)
    assert r.returncode == 2 and "Claude" in r.stderr


def test_major_asks(repo):
    bump(repo, "2.0.0")
    git(repo, "add", "-A")
    r = guard('git commit -m "Break x"', repo)
    assert r.returncode == 0 and asked(r)


def test_amend_compares_with_previous_commit(repo):
    bump(repo, "1.4.3")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "Fix x")
    (repo / "code.py").write_text("x = 3\n", encoding="utf-8")
    git(repo, "add", "-A")
    assert guard("git commit --amend --no-edit", repo).returncode == 0


@pytest.mark.parametrize("cmd", ["git push", "git -C . push origin main",
                                 "git status && git push --tags",
                                 "gh pr create --fill"])
def test_push_and_pr_ask(repo, cmd):
    r = guard(cmd, repo)
    assert r.returncode == 0 and asked(r)


def test_repo_without_version_file_left_alone(tmp_path):
    r = tmp_path / "plain"
    r.mkdir()
    git(r, "init", "-q")
    git(r, "config", "user.email", "t@example.org")
    git(r, "config", "user.name", "t")
    (r / "a.txt").write_text("a\n", encoding="utf-8")
    git(r, "add", "-A")
    git(r, "commit", "-q", "-m", "init")
    (r / "a.txt").write_text("b\n", encoding="utf-8")
    git(r, "add", "-A")
    assert guard('git commit -m "Edit a"', r).returncode == 0


def test_not_a_repository(tmp_path):
    assert guard('git commit -m "x"', tmp_path).returncode == 0

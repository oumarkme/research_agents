import json
import shutil
import subprocess

import pytest

from conftest import run

pytestmark = pytest.mark.skipif(shutil.which("git") is None,
                                reason="git not installed")
SCRIPT = "git-versioning/scripts/check_bump.py"


def git(repo, *args):
    subprocess.run(["git", "-C", str(repo), *args], check=True,
                   capture_output=True)


def make_repo(tmp_path, version="1.4.2", docs=True):
    repo = tmp_path / "repo"
    repo.mkdir()
    git(repo, "init", "-q")
    git(repo, "config", "user.email", "t@example.org")
    git(repo, "config", "user.name", "t")
    (repo / "VERSION").write_text(version + "\n", encoding="utf-8")
    if docs:
        (repo / "README.md").write_text(f"Version {version}\n", "utf-8")
        (repo / "CHANGELOG.md").write_text(f"## {version}\n", "utf-8")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "init")
    return repo


def stage(repo, version, docs=True):
    (repo / "VERSION").write_text(version + "\n", encoding="utf-8")
    if docs:
        (repo / "README.md").write_text(f"Version {version}\n", "utf-8")
        (repo / "CHANGELOG.md").write_text(f"## {version}\n", "utf-8")
    git(repo, "add", "-A")


@pytest.mark.parametrize("kind,new", [
    ("fix", "1.4.3"), ("feature", "1.5.0"), ("major", "2.0.0"),
    ("none", "1.4.2")])
def test_correct_bump_passes(tmp_path, kind, new):
    repo = make_repo(tmp_path)
    stage(repo, new)
    r = run(SCRIPT, "--kind", kind, "--repo", repo)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "OK VERSION" in r.stdout


@pytest.mark.parametrize("kind,new", [
    ("fix", "1.5.0"), ("feature", "1.5.1"), ("feature", "1.4.3"),
    ("fix", "1.4.2"), ("feature", "2.0.0")])
def test_wrong_bump_fails(tmp_path, kind, new):
    repo = make_repo(tmp_path)
    stage(repo, new)
    r = run(SCRIPT, "--kind", kind, "--repo", repo)
    assert r.returncode == 1
    assert "FAIL" in r.stdout


def test_docs_must_name_new_version(tmp_path):
    repo = make_repo(tmp_path)
    stage(repo, "1.4.3", docs=False)
    r = run(SCRIPT, "--kind", "fix", "--repo", repo)
    assert r.returncode == 1
    assert "README.md does not mention 1.4.3" in r.stdout


def test_first_commit_starts_at_0_1_0(tmp_path):
    repo = tmp_path / "new"
    repo.mkdir()
    git(repo, "init", "-q")
    (repo / "VERSION").write_text("0.1.0\n", encoding="utf-8")
    git(repo, "add", "-A")
    assert run(SCRIPT, "--kind", "feature", "--repo", repo).returncode == 0
    (repo / "VERSION").write_text("1.0.0\n", encoding="utf-8")
    git(repo, "add", "-A")
    assert run(SCRIPT, "--kind", "feature", "--repo", repo).returncode == 1


def test_plugin_json_found_and_others_need_file(tmp_path):
    repo = make_repo(tmp_path)
    plugin = repo / "p" / ".claude-plugin"
    plugin.mkdir(parents=True)
    (plugin / "plugin.json").write_text(json.dumps({"version": "1.4.2"}),
                                        encoding="utf-8")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "plugin")
    r = run(SCRIPT, "--kind", "fix", "--repo", repo)
    assert r.returncode == 2 and "need --file" in r.stderr
    (plugin / "plugin.json").write_text(json.dumps({"version": "1.4.3"}),
                                        encoding="utf-8")
    stage(repo, "1.4.2", docs=False)
    (repo / "README.md").write_text("Version 1.4.3\n", "utf-8")
    (repo / "CHANGELOG.md").write_text("## 1.4.3\n", "utf-8")
    git(repo, "add", "-A")
    r = run(SCRIPT, "--kind", "fix", "--file", "p/.claude-plugin/plugin.json",
            "--repo", repo)
    assert r.returncode == 0, r.stdout


def test_pyproject_version(tmp_path):
    repo = tmp_path / "py"
    repo.mkdir()
    git(repo, "init", "-q")
    git(repo, "config", "user.email", "t@example.org")
    git(repo, "config", "user.name", "t")
    toml = '[build-system]\nrequires = []\n\n[project]\nversion = "{}"\n'
    (repo / "pyproject.toml").write_text(toml.format("0.3.1"), "utf-8")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "init")
    (repo / "pyproject.toml").write_text(toml.format("0.4.0"), "utf-8")
    git(repo, "add", "-A")
    r = run(SCRIPT, "--kind", "feature", "--repo", repo)
    assert r.returncode == 0, r.stdout + r.stderr


def test_not_a_repository(tmp_path):
    r = run(SCRIPT, "--kind", "fix", "--repo", tmp_path)
    assert r.returncode == 2

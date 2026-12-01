"""lint_prose.py: residue, staged phrases, and zh-TW phrases."""
import pytest

from conftest import run

LINT = "writing/scripts/lint_prose.py"


@pytest.mark.parametrize("text,kind", [
    ("See https://example.org/a?utm_source=chatgpt.com for the data.",
     "residue"),
    ("The record was updated on 2025-XX-XX by the group.", "residue"),
    ("While specific details are limited, the cohort grew.", "residue"),
    ("Here's the thing: the filter removed most calls.", "staged phrase"),
])
def test_flags_english_tells(write, text, kind):
    r = run(LINT, write("a.md", text + "\n"))
    assert kind in r.stdout, r.stdout


def test_field_wording_and_code_pass(write):
    text = ("The variant was associated with height rather than weight.\n"
            "Replace the `INSERT_URL_HERE` field before running.\n")
    r = run(LINT, write("a.md", text))
    assert "residue" not in r.stdout and "staged" not in r.stdout, r.stdout


def test_zh_tw_phrases_need_the_flag(write):
    path = write("a.md", "值得注意的是，這個軟件很好。\n")
    r = run(LINT, "--zh-tw", path)
    assert "AI-typical Chinese phrase" in r.stdout, r.stdout
    assert "outside Taiwan" in r.stdout, r.stdout
    assert "Chinese phrase" not in run(LINT, path).stdout

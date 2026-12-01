"""One test per reported defect in the checkers and helpers."""
import os
import stat
import zipfile

import pytest

from conftest import load_module, run

PRESERVE = "humanizer/scripts/preserve_diff.py"
CHECK = "translator/scripts/check_translation.py"
LINT = "writing/scripts/lint_prose.py"


@pytest.mark.parametrize("before,after", [
    ("共納入1200名患者。", "共納入1300名患者。"),
    ("基因TP53有突變。", "基因TP63有突變。"),
    ("突變c.68A>G很重要。", "突變c.68A>T很重要。"),
    ("編號NM_000546.6的序列。", "編號NM_000547.6的序列。"),
    ("位點rs123456顯著。", "位點rs123457顯著。"),
    ("P = .05", "P = .5"),
    ("效果為–0.5。", "效果為0.5。"),
    ("The effect was –0.5 in cases.", "The effect was 0.5 in cases."),
    ("Aligned to GRCh38.", "Aligned to GRCh37."),
    ("Lifted from hg19.", "Lifted from hg38."),
    ("Found on chr1.", "Found on chr2."),
    ("The genome is 3 Gbp.", "The genome is 3 Mbp."),
    ("We added 5 μg.", "We added 5 μL."),
    ("P = 3 × 10⁻⁸", "P = 3 × 10⁻⁶"),
    ("A dose of 10⁻⁵", "A dose of 10⁵"),
])
def test_preserve_diff_sees_change(write, before, after):
    r = run(PRESERVE, write("a.md", before + "\n"), write("b.md", after + "\n"))
    assert r.returncode == 1, r.stdout


@pytest.mark.parametrize("src,tgt", [
    ("The P value was .05.", "P 值為 .5。"),
    ("The effect was –0.5 in cases.", "病例組效果為 0.5。"),
    ("We used 10⁵ cells.", "我們使用 105 個細胞。"),
    ("效果為–0.5。", "The effect was 0.5."),
])
def test_translation_number_change_fails(write, src, tgt):
    r = run(CHECK, write("s.txt", src), write("t.txt", tgt))
    assert "FAIL number" in r.stdout, r.stdout


@pytest.mark.parametrize("src,tgt", [
    ("We used GATK and BWA tools here.", "我們使用GATK與BWA工具。"),
    ("We enrolled 1200; 150 were female.", "樣本數為 1200，150 位為女性。"),
    ("P = 0.05 and r = 0.31 were found.", "發現 P = 0.05 且 r = 0.31。"),
])
def test_translation_no_false_alarm(write, src, tgt):
    r = run(CHECK, write("s.txt", src), write("t.txt", tgt))
    assert "0 FAIL, 0 WARN" in r.stdout, r.stdout


def test_lint_accepts_pairwise(write):
    out = run(LINT, write("a.md", "We ran pairwise comparisons.\n")).stdout
    assert "British" not in out, out


def test_lint_accepts_taiwan_spelling(write):
    pytest.importorskip("opencc")  # without OpenCC the check cannot fail
    out = run(LINT, "--zh-tw", write("b.md", "樣本來自台灣。\n")).stdout
    assert "Simplified" not in out, out


@pytest.mark.skipif(os.name == "nt", reason="POSIX permissions")
def test_deck_number_keeps_permissions(tmp_path):
    deck = load_module("slides/scripts/deck.py")
    path = tmp_path / "a.pptx"
    rels = ('<R><Relationship Type="x/slideLayout" '
            'Target="../slideLayouts/slideLayout1.xml"/></R>')
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("ppt/slides/slide1.xml", "<p:spTree></p:spTree>")
        z.writestr("ppt/slides/_rels/slide1.xml.rels", rels)
        z.writestr("ppt/slideLayouts/slideLayout1.xml",
                   '<p:sp><p:ph type="sldNum"/></p:sp>')
    path.chmod(0o644)
    assert deck.number_slides(path) == 1
    assert stat.S_IMODE(path.stat().st_mode) == 0o644


SVG = ('<svg xmlns="http://www.w3.org/2000/svg" width="80mm" height="50mm" '
       'viewBox="0 0 80 50">{}</svg>')
WHITE = '<rect width="80" height="50" fill="#FFFFFF"/>'


@pytest.mark.parametrize("body,failed", [
    (WHITE + '<text font-size="1" font-family="Times">x</text>',
     ("[FAIL] text size", "[FAIL] font")),
    (WHITE + '<text style="font: 1px Times New Roman">x</text>',
     ("[FAIL] text size", "[FAIL] font")),
    ('<rect width="80" height="50" fill="#000000"/>'
     '<text style="fill: #ffffff">x</text>', ("[FAIL] background",)),
])
def test_svg_check_catches_bad_text_and_background(tmp_path, body, failed):
    path = tmp_path / "p.svg"
    path.write_text(SVG.format(body))
    out = run("plotting/scripts/check_svg.py", path,
              "--outdir", tmp_path).stdout
    for line in failed:
        assert line in out, out


def test_fetch_template_rejects_file_destination(tmp_path):
    dest = tmp_path / "afile"
    dest.write_text("x")
    r = run("slides/scripts/fetch_template.py", dest)
    assert r.returncode == 2 and "Traceback" not in r.stderr, r.stderr

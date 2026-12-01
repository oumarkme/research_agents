"""deck.py: template to deck conversion and slide numbers."""
import zipfile

from conftest import load_module

deck = load_module("slides/scripts/deck.py")

NUMBER = ('<p:sp><p:cNvPr id="6" name="Slide Number"/>'
          '<p:ph type="sldNum" idx="12"/></p:sp>')
LAYOUTS = {
    1: f'<p:spTree><p:sp><p:ph type="ctrTitle"/></p:sp>{NUMBER}</p:spTree>',
    2: f'<p:spTree><p:sp><p:ph type="title"/></p:sp>{NUMBER}</p:spTree>',
}
SLIDE = ('<p:spTree><p:cNvPr id="1" name=""/><p:cNvPr id="7" name="t"/>'
         '</p:spTree>')
RELS = ('<Relationships><Relationship Id="rId1" Type="x/slideLayout" '
        'Target="../slideLayouts/slideLayout{}.xml"/>'
        '</Relationships>')


def make_template(path):
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("[Content_Types].xml", deck.TEMPLATE_TYPE.decode())
        for i, layout in LAYOUTS.items():
            z.writestr(f"ppt/slideLayouts/slideLayout{i}.xml", layout)
            z.writestr(f"ppt/slides/slide{i}.xml", SLIDE)
            z.writestr(f"ppt/slides/_rels/slide{i}.xml.rels", RELS.format(i))


def run_deck(monkeypatch, *args):
    monkeypatch.setattr(deck.sys, "argv", ["deck.py", *map(str, args)])
    return deck.main()


def read(path, name):
    with zipfile.ZipFile(path) as z:
        return z.read(name).decode()


def test_new_changes_type_and_keeps_existing_deck(monkeypatch, tmp_path):
    template, out = tmp_path / "t.potx", tmp_path / "a.pptx"
    make_template(template)
    assert run_deck(monkeypatch, "new", template, out) == 0
    assert read(out, "[Content_Types].xml") == deck.DECK_TYPE.decode()
    before = out.read_bytes()
    assert run_deck(monkeypatch, "new", template, out) == 2
    assert out.read_bytes() == before


def test_new_rejects_wrong_input(monkeypatch, tmp_path):
    template = tmp_path / "t.potx"
    make_template(template)
    assert run_deck(monkeypatch, "new", template, tmp_path / "a.potx") == 2
    out = tmp_path / "a.pptx"
    assert run_deck(monkeypatch, "new", template, out) == 0
    assert run_deck(monkeypatch, "new", out, tmp_path / "b.pptx") == 2
    assert not (tmp_path / "b.pptx").exists()


def test_number_skips_title_slide_and_runs_once(monkeypatch, tmp_path):
    template, out = tmp_path / "t.potx", tmp_path / "a.pptx"
    make_template(template)
    run_deck(monkeypatch, "new", template, out)
    assert deck.number_slides(out) == 1
    assert read(out, "ppt/slides/slide1.xml") == SLIDE
    second = read(out, "ppt/slides/slide2.xml")
    assert second.count('type="sldNum"') == 1
    assert 'id="8" name="Slide Number"' in second
    assert second.endswith("</p:sp></p:spTree>")
    assert deck.number_slides(out) == 0
    assert sorted(p.name for p in tmp_path.iterdir()) == ["a.pptx", "t.potx"]


def test_number_bad_input(monkeypatch, tmp_path):
    bad = tmp_path / "bad.pptx"
    bad.write_text("not a zip")
    assert run_deck(monkeypatch, "number", bad) == 2

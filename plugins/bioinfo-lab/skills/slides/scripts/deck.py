#!/usr/bin/env python3
"""PowerPoint helpers for the slide template (standard library only).

Usage: python deck.py new <template.potx> <deck.pptx>
       python deck.py number <deck.pptx>

new:    writes a .pptx copy of the template, which python-pptx and similar
        libraries can open. An existing file is never overwritten.
number: adds the layout's slide number to each slide that lacks it, because
        libraries do not copy it to new slides. The title slide is skipped.
Exit status: 0 ok, 2 failed.
"""
import os
import posixpath
import re
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path
from xml.etree import ElementTree

TEMPLATE_TYPE = b"presentationml.template.main+xml"
DECK_TYPE = b"presentationml.presentation.main+xml"
SLIDE_NUMBER = re.compile(r'<p:ph\b[^>]*\btype="sldNum"')
TITLE_SLIDE = re.compile(r'<p:ph\b[^>]*\btype="ctrTitle"')
SHAPE_ID = re.compile(r'(<p:cNvPr\b[^>]*?\bid=")(\d+)(")')


def new_deck(template, deck):
    """Copies a .potx to a .pptx by changing the declared content type."""
    if deck.suffix.lower() != ".pptx":
        raise ValueError(f"{deck} must end in .pptx")
    with zipfile.ZipFile(template) as src:
        types = src.read("[Content_Types].xml")
        if TEMPLATE_TYPE not in types:
            raise ValueError(f"{template} is not a PowerPoint template (.potx)")
        parts = [(info, src.read(info)) for info in src.infolist()]
    # Mode "x" fails if the deck exists, so earlier work is never overwritten.
    with open(deck, "xb") as handle, zipfile.ZipFile(handle, "w") as dst:
        for info, data in parts:
            if info.filename == "[Content_Types].xml":
                data = data.replace(TEMPLATE_TYPE, DECK_TYPE)
            dst.writestr(info, data, compress_type=zipfile.ZIP_DEFLATED)


def layout_of(z, slide):
    """Returns the part name of the layout that a slide uses."""
    folder, name = posixpath.split(slide)
    rels = ElementTree.fromstring(z.read(f"{folder}/_rels/{name}.rels"))
    for rel in rels:
        if rel.get("Type", "").endswith("/slideLayout"):
            target = rel.get("Target")
            if target.startswith("/"):
                return target.lstrip("/")
            return posixpath.normpath(posixpath.join(folder, target))
    raise ValueError(f"{slide} has no layout")


def with_number(slide_xml, layout_xml):
    """Returns slide XML with the layout's slide number, or None if unneeded."""
    if TITLE_SLIDE.search(layout_xml) or SLIDE_NUMBER.search(slide_xml):
        return None
    shapes = re.findall(r"<p:sp>.*?</p:sp>", layout_xml, re.DOTALL)
    shape = next((s for s in shapes if SLIDE_NUMBER.search(s)), None)
    end = slide_xml.rfind("</p:spTree>")
    if shape is None or end < 0:
        return None
    ids = [int(m.group(2)) for m in SHAPE_ID.finditer(slide_xml)]
    free = 1 + max(ids, default=1)
    shape = SHAPE_ID.sub(
        lambda m: f"{m.group(1)}{free}{m.group(3)}", shape, count=1)
    return slide_xml[:end] + shape + slide_xml[end:]


def number_slides(deck):
    """Adds missing slide numbers in place; returns how many slides changed."""
    changed = {}
    with zipfile.ZipFile(deck) as src:
        for name in src.namelist():
            if not re.fullmatch(r"ppt/slides/slide\d+\.xml", name):
                continue
            layout = src.read(layout_of(src, name)).decode("utf-8")
            new = with_number(src.read(name).decode("utf-8"), layout)
            if new is not None:
                changed[name] = new.encode("utf-8")
        if not changed:
            return 0
        parts = [(info, src.read(info)) for info in src.infolist()]
    # Write beside the deck, then swap, so a failure leaves the deck intact.
    fd, tmp = tempfile.mkstemp(suffix=".pptx", dir=deck.parent)
    os.close(fd)
    try:
        with zipfile.ZipFile(tmp, "w") as dst:
            for info, data in parts:
                data = changed.get(info.filename, data)
                dst.writestr(info, data, compress_type=zipfile.ZIP_DEFLATED)
        shutil.copymode(deck, tmp)  # mkstemp creates files with mode 0600
        os.replace(tmp, deck)
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)
    return len(changed)


def main():
    """Runs one subcommand and returns the exit status."""
    args = sys.argv[1:]
    if any(a in ("-h", "--help") for a in args):
        print(__doc__)
        return 0
    try:
        if len(args) == 3 and args[0] == "new":
            new_deck(Path(args[1]), Path(args[2]))
            print(f"Deck: {args[2]}")
            return 0
        if len(args) == 2 and args[0] == "number":
            count = number_slides(Path(args[1]))
            print(f"Added slide numbers to {count} slide(s).")
            return 0
    except FileExistsError:
        print(f"{args[2]} exists; choose a new name.")
        return 2
    except (OSError, KeyError, ValueError, zipfile.BadZipFile,
            ElementTree.ParseError) as e:
        print(f"Failed: {e}")
        return 2
    print(__doc__)
    return 2


if __name__ == "__main__":
    # Windows consoles default to a legacy code page.
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())

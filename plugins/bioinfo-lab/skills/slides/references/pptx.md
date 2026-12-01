# PowerPoint decks

Needs `python-pptx`, or another tool that edits an existing file and keeps its master, layouts, and theme. Do not start from a blank presentation. If `python-pptx` is missing, say so before installing.

## Build

The two `deck.py` commands are in `SKILL.md`, step 7:

1. `new` copies the template to a deck, because libraries cannot open `.potx`.
2. Fill the deck. It already holds one empty title slide: fill that one instead of adding another.
3. `number` adds the slide numbers, which libraries do not copy to new slides. Run it after the last slide is added.

```python
from pptx import Presentation

prs = Presentation("my-talk.pptx")
title = prs.slides[0]
title.placeholders[0].text = "Talk title"
title.placeholders[1].text = "Author\nAffiliation"

slide = prs.slides.add_slide(prs.slide_layouts.get_by_name("Title and Content"))
slide.placeholders[0].text = "A title that states the point"
body = slide.placeholders[1].text_frame
body.text = "First point"
detail = body.add_paragraph()
detail.text, detail.level = "Detail", 1
slide.notes_slide.notes_text_frame.text = "What to say on this slide."
prs.save("my-talk.pptx")
```

## Layouts

| Layout | Placeholders (`idx`) | Use |
|---|---|---|
| Title Slide | title (0), subtitle (1) | first slide; no slide number |
| Title and Content | title (0), content (1) | lists, figures, tables, References (last) |
| Section Header | title (0), text (1) | section breaks and the thank-you slide |
| Blank | none | full-slide figures or free layouts |

## Design

* Set no fonts, sizes, or positions on placeholder text; the theme supplies them. For code, set Consolas.
* Color through theme slots (`MSO_THEME_COLOR.ACCENT_1`): accent 1 blue, 2 vermillion, 3 bluish green, 4 orange, 5 sky blue, 6 reddish purple.
* The template has no figure or two-column layout. On "Title and Content", delete the content placeholder or narrow it to one side, then add the picture, table, or text box inside the text area: left 838200, top 1182848, width 10515600, height 4994115 (EMU).
* Pictures: set the width or the height, not both, and check that the other one fits.
* Tables: use native tables in the template's "Light Style 1" (`python-pptx` applies a filled style): `table._tbl.tblPr[0].text = "{9D7B26C5-4107-4FEC-AEDC-1716B250A1EF}"`.
* Remove unused placeholders. Text does not shrink or flow to a new slide when a library writes it, so split crowded slides.
* References: one entry per paragraph, alphabetical; continue on a second slide when they do not fit.
* Equations: insert them in PowerPoint's equation editor, or place a rendered image and say so.
* Footer or date: PowerPoint's Insert > Header & Footer; add them only on request.

## Rendering limits

LibreOffice substitutes fonts that are not installed (the theme uses Aptos and Microsoft JhengHei), so line breaks can differ from PowerPoint. Leave spare room in full text boxes, and tell the user when the deck was not opened in PowerPoint.

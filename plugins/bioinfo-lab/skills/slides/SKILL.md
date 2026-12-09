---
name: slides
description: 'Use when the user asks for a slide deck, presentation, or talk: builds it from the newest oumarkme/slide_template. Not for editing other Office files (office-files).'
---

# Slides

The default template is `https://github.com/oumarkme/slide_template`: one design (16:9, white pages, titles on a thin gray rule, Okabe-Ito colors) as a PowerPoint template (`.potx`) and a reveal.js HTML file. A template named in CLAUDE.md overrides it. Build from the newest copy, never from an older one.

## Workflow

1. Format: PowerPoint (`.pptx`) unless the user asks for HTML. For PDF, export the finished deck (PowerPoint or LibreOffice; HTML: open with `?print-pdf` and print from Chrome, margins none).
2. Fetch the template into a new, empty build folder: `python ${CLAUDE_SKILL_DIR}/scripts/fetch_template.py <build_dir>`. Report the version and commit it prints. If the download fails, say so and ask; do not substitute another design.
3. Read the template's `README.md` (layouts, classes, design sizes).
4. Plan first: one message per slide, a title that states the point, at most about 40 words per slide, speaker notes for detail. Author line: author and affiliation as the user gives them. Order: title slide, content, thank-you slide, then References.
5. Write slide text with `writing` (humanizer pass, lint the text). Slides in another language follow `translator`.
6. Figures: make each with `plotting` (JPEG 300 dpi by default). Colors follow `${CLAUDE_SKILL_DIR}/../plotting/references/color.md` ("Slides and posters"; do not repeat hex codes here). Do not recolor the template.
   * Citations: put none on material from the current project. Cite figures, tables, data, and findings taken or adapted from any other project, the user's or someone else's, in APA 7 in-text form, such as (Okabe & Ito, 2008). List each in full APA 7 form on a visible References slide directly after the thank-you slide; with nothing to cite, add no such slide. Verify each reference (`trusted-sources`).
7. Build, and save the deck under a descriptive name where the user wants it:
   * PowerPoint: copy the template to a deck with `python ${CLAUDE_SKILL_DIR}/scripts/deck.py new <template>/pptx/template.potx <deck>.pptx`, fill it as in `${CLAUDE_SKILL_DIR}/references/pptx.md`, then run `python ${CLAUDE_SKILL_DIR}/scripts/deck.py number <deck>.pptx`. The deck stays editable: template layouts, native text and tables, never pictures of slides. Build it this way even when a `pptx` skill is available.
   * HTML: copy `html/index.html` and replace only the demo slides; leave `<style>` and `<script>` unchanged. Put images beside the file and fix each `src`. The deck loads reveal.js and KaTeX from the network; say so when the user will present offline.
8. Check: render and view at least five slides (all if fewer), including the densest. Confirm that no text overflows, no figure is cut, slide numbers are right, and any footer the user asked for is present. PowerPoint: `soffice --headless --convert-to pdf --outdir <dir> <deck>.pptx`, then `pdftoppm -r 100 -png <dir>/<deck>.pdf <dir>/slide`. HTML: `node <template>/tools/html_to_png.cjs <deck>.html <dir> [WxH] [playwright_dir]` (Node 18+, Playwright with Chromium; pass the size, such as `1280x720`, and the `playwright` package folder when Node cannot find it from the template folder). Never report a deck you have not viewed; if no renderer is available, say it is unchecked.
   * When a `pptx` skill is available, load it and run `scripts/office/validate.py <deck>.pptx` from its base directory. It catches broken XML and part links but skips schema checks on slide files, so it does not replace viewing the render.
9. Report the deck path, template version, slide count, renderer, and what was checked.

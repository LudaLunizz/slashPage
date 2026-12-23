# slashPage

<picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/LudaLunizz/slashPage/main/assets/demo-dark.gif"><source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/LudaLunizz/slashPage/main/assets/demo-light.gif"><img src="https://raw.githubusercontent.com/LudaLunizz/slashPage/main/assets/demo-dark.gif" width="860" alt="slashPage drawn as a framing jig: each figure from the rack drops onto the 760 px, 4:3 house plate, the vise closes to pad it to shape or a flag goes up when it keeps its own, and the check block lights its desktop and phone windows"></picture>

A Claude Code skill. Type `/page PROJECT` and it adds that project to the LudaLunizz website, in the style the site uses at that moment. It can add:

- a page for a repo, or for a document (a PDF with a download button);
- one page for a family of repos with a section for each (like the numerical page), or a new repo on such a page;
- a new or redrawn anatomy figure, or a picture, on a page that is already there.

How it works:

- reads the site's README, `projects.toml` and recent history first, so the new page copies the newest pages;
- takes the facts from the project's GitHub repo (public projects only) or from the document itself, and checks that a document carries the copyright and nothing private;
- finds the project's anatomy figures in the anatomy folder and puts each one on the house plate: the copyright and MIT notice on top, and the width and shape most site figures have, so every frame on a page is the same size;
- writes the `[[project]]` block, makes the share picture, builds the site, measures every figure at desktop and phone width and takes screenshots to look at.

It works on a branch and stops there. Pushing and deploying happen only when you say so.

## What's new in v0.1.0

- More than a repo page with figures: pages for documents and for families of repos, new parts, redrawn figures (`--replace`) and pictures.
- Figures get the house shape, not only the width: the drawing is padded, centred, to 4:3, the shape most site figures have. Wider figures and figures that draw on a canvas keep their own shape, and `--keep-shape` keeps any figure as drawn.
- `--as NAME.html` gives a figure its name on the site (`layouts.html` → `nero-layouts.html`).
- The licence header is the one most site figures carry, so one odd file is never copied.
- `check_page.cjs`: frame sizes at 1920 and 390 px and full-page screenshots, headless.

## Files

- `skill/page/SKILL.md`: the steps.
- `skill/page/place_figure.py`: copies one figure into the site with the licence header, on the house plate. Check: `python3 skill/page/place_figure.py --selftest`.
- `skill/page/check_page.cjs`: measures the figures and pictures of a built page against the site's usual frame and saves screenshots, headless. Needs Node, playwright-core and Playwright's chrome-headless-shell: `NODE_PATH=<folder with playwright-core> node skill/page/check_page.cjs SITE_DIR SLUG OUT_DIR CHROME`.

## Install

Link `skill/page` into a skills folder, for example a noname environment: `ln -s "$PWD/skill/page" ~/.config/noname/envs/website/.claude/skills/page`.

## License

Copyright © 2026 LudaLunizz.

slashPage is licensed under the GNU General Public License v3.0 only (GPL-3.0-only, see [LICENSE](LICENSE)). It comes with no warranty.

Contact: hello@ludalunizz.com.

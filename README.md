# slashPage

A Claude Code skill. Type `/page PROJECT` and it adds that project to the LudaLunizz website, in the style the site uses at that moment:

- reads the site's README, `projects.toml` and recent history first, so the new page copies the newest pages;
- takes the facts from the project's GitHub repo (public projects only);
- finds the project's anatomy figures in the anatomy folder and puts them on the page with the copyright and MIT notice;
- writes the `[[project]]` block, makes the share picture, builds the site and checks the page in a local preview.

It works on a branch and stops there. Pushing and deploying happen only when you say so.

## Files

- `skill/page/SKILL.md`: the steps.
- `skill/page/place_figure.py`: copies one figure into the site with the licence header and the house width. Check: `python3 skill/page/place_figure.py --selftest`.

## Install

Link `skill/page` into a skills folder, for example a noname environment: `ln -s "$PWD/skill/page" ~/.config/noname/envs/website/.claude/skills/page`.

## License

Copyright © 2026 LudaLunizz.

slashPage is licensed under the GNU General Public License v3.0 only (GPL-3.0-only, see [LICENSE](LICENSE)). It comes with no warranty.

Contact: hello@ludalunizz.com.

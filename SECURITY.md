# Security policy

## Reporting a vulnerability

Please report it **privately**, not in an issue.

This repository is private for now, and GitHub's private reporting form is not available
for private repositories on the free plan. If you have access and find a problem, write to
hello@ludalunizz.com, with "Security" in the subject. Once the repository is public, use the **Security** tab → **Report a
vulnerability**; only you and the maintainer can see that report.

Please include:

- what happens and why you think it is a security problem,
- the steps to reproduce it,
- the slashPage version (the commit or release) and your system.

You will get an acknowledgement as soon as I see the report. For a verified problem I aim to have a fix released within about 90 days, and I will tell you if it will take longer. If you want to be credited in the release notes, say so.

## Supported versions

Only the latest release (or the latest `main`, while there is no release) gets security fixes.

## What is in scope

- `skill/page/place_figure.py`: reads a figure file and the site's `assets/anatomy/`, and writes one file there, never outside it. It overwrites a file only when told to (`--replace`).
- `skill/page/check_page.cjs`: serves the site's built `out/` folder on 127.0.0.1 (a random port, only while it runs) to a headless browser, and writes screenshots into the folder it is given.
- `skill/page/SKILL.md`: the steps Claude follows. They run `gh`, `git`, `python3 build.py`, a headless browser for the share picture and, only on the user's word, `wrangler deploy`. A step that makes Claude push, deploy or publish without the user's word is in scope.

## What is not a vulnerability by itself

- The figure files are trusted input: they are the site owner's own drawings, copied as they are.
- The local preview server listens on 127.0.0.1 only.

## Disclosure

Please give me the time above before you publish details. When a fix is released I will publish a GitHub security advisory that names the affected versions.

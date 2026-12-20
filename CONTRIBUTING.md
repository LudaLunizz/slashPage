# Contributing

Issues and pull requests are welcome. This file is the setup and the exact
commands; the [README](README.md) says what slashPage does.

## Setup

| Path | What it is |
|---|---|
| `skill/page/SKILL.md` | the `/page` steps |
| `skill/page/place_figure.py` | puts one anatomy figure on the site (Python 3.8+, no packages) |

## Before you open a pull request

There is no CI yet. Run this:

```sh
python3 skill/page/place_figure.py --selftest
```

## Conventions

- **GitHub Actions are pinned to a full commit SHA** with the version in a
  comment; Dependabot proposes updates.

## Issues and pull requests

Open an issue first for anything beyond a typo, saying what you want and why.
Work on a branch named `<issue number>-short-name`, and start the pull request
description with `Closes #<number>`. Wait for CI to be green; the maintainer
merges with a rebase (linear history).

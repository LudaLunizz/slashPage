---
name: page
description: Add a new project page, or a new anatomy figure, to the user's website ludalunizz.com in the site's current house style. It writes the projects.toml block, takes the project's figures from ~/project Anatomy, makes the share picture, builds and previews locally. Use when the user types /page or says "add X to my website", "make a site page for X", "put X on ludalunizz.com", "put the X figure on the site".
argument-hint: "PROJECT"
---

# /page PROJECT

Make the page for PROJECT on ludalunizz.com the same way the pages already there were made.
This is local work only: build, preview, commit on a branch. Nothing goes to GitHub or live until the user says so ("push it and deploy").

- Site clone: `~/project ludalunizz.com/ludalunizz.com` (private repo LudaLunizz/ludalunizz.com, Cloudflare Worker).
- Figures: `~/project Anatomy/`, one folder per project.
- Preview: http://127.0.0.1:8841/ (serves `out/`).
- The site uses the name LudaLunizz only, never a real name.

## 1. Learn the house style (every run, never from memory)

The site changes, so read it fresh each time:
- The site's `README.md`: how pages, figures, accents and share pictures work.
- `projects.toml`: the comment at the top, and the newest `[[project]]` blocks (`git log -p -3 -- projects.toml`). Copy their key order, the length and tone of `tagline` and `seo`, and the form of `points`: 2-5 short, plain sentences about what the program does for the user. No marketing words.
- `git log --stat -6`: the commits that added the last page show every file a new page touches.

If the site now works differently from the steps below, follow the site and tell the user what changed.

## 2. Facts about the project

- Repo: `gh repo view LudaLunizz/<Name> --json name,description,visibility,primaryLanguage,latestRelease,url`, and its README (`gh api repos/LudaLunizz/<Name>/readme -H "Accept: application/vnd.github.raw"`). Local clone, if there is one: `~/project <Name>/<Name>`.
- The site shows public projects only. If the repo is private, stop and ask (make it public first, or wait).
- Take every fact from the README and the code. Do not invent features, platforms or numbers. Ask when something is not clear.
- `slug`: the repo name in lowercase (a-z, 0-9, -), like the slugs already there.
- `group`: use a group that is already there when it fits. Make a new group only after you ask.
- `accent`: the project's own colour (from its UI/CSS, logo or figure). It must look clearly different from every accent in `projects.toml`. Tell the user which colour you chose and where it came from.
- `version`: the latest release tag. The page loads the live version; this text shows until it arrives. No release: leave the key out.

## 3. Find the figures

Find the project's folder in `~/project Anatomy/`. Compare the names in lowercase, without spaces, dashes and the word "anatomy" (`SubFloor anatomy` = subfloor, `RatioGolden` = ratiogolden). Look one level deeper too (`nero/nero-taskbar-anatomy/`). Never use `dont use/`.

- Use the dark figures: `*.html` files without `-light` in the name. Skip `shots/`, `checks/`, `source/`, `dump/` and `node_modules/`.
- More than one dark figure: list them and ask which go on the page, and in which order.
- No folder, or no figure in it: tell the user. The page can go up without a figure, or the user draws one first in `noname anatomy`. Ask which.

## 4. Make the page

1. Back up first: `tar czf "/run/media/$USER/DataSink/0000 Claude deprecated/LudaLunizz-site.bak-<slug>-page-$(date +%F).tgz" --exclude=out --exclude=.git -C ~/"project ludalunizz.com" ludalunizz.com`. If DataSink is not mounted, tell the user and stop.
2. Update and branch: `git switch main && git pull --ff-only`. Then, in a **separate call** (the guard hook checks the branch), `git switch -c <slug>-page`. Make sure `git config user.name` is `LudaLunizz` and `user.email` is `33155561+LudaLunizz@users.noreply.github.com`.
3. For each figure: `python3 -I <this skill's folder>/place_figure.py FIGURE.html ~/"project ludalunizz.com/ludalunizz.com"`. It copies the figure into `assets/anatomy/` with the site's copyright + MIT notice on top and the width that most site figures use. It does not overwrite a file. A figure that is already on the site is a change, not an addition: back it up and ask.
4. `projects.toml`: add the `[[project]]` block after the last project of its group (a new group goes at the end). `anatomy = [...]` lists the placed files in page order. For a new figure on a page that is already there, only add the file to that block's `anatomy` list.
5. `python3 build.py`. It stops on a missing key, a double slug or a broken link. Fix the cause.
6. Share picture: `NODE_PATH=~/.local/opt/n8n/node_modules node tools/og.cjs ~/.cache/ms-playwright/chromium_headless_shell-*/*/chrome-headless-shell` (headless, no window). It remakes every picture: keep only the new one with `git restore assets/og/`. Then run `python3 build.py` again.
7. Check it without opening a window. If nothing listens on :8841 (`ss -ltn | grep 8841`), start `python3 -m http.server 8841 --bind 127.0.0.1 --directory out` in the background. `curl` the new page and each figure (status 200). Look at `assets/og/<slug>.png` yourself: name, tagline and first figure must be there.
8. Commit on the branch, like `Add <Name> page with its anatomy figure`. In the body, write the accent and where it came from. End with the Co-Authored-By line for Claude.
9. Tell the user: the preview link `http://127.0.0.1:8841/<slug>/`, the accent, the figures used, and what is still open. The user's rule is two additions per push, so the page waits on its branch until a second addition is ready or the user says to push.

## 5. Go live (only when the user says "push it and deploy")

If the user said "local only", stop here.
1. Go through `~/.claude/gh-checklist.md`.
2. Open one issue per page on LudaLunizz/ludalunizz.com, in the user's own words.
3. `git push -u origin <branch>`. Open a PR into `main`: the body starts with `Closes #N` and ends with the Claude Code line.
4. Rebase-merge (`gh pr merge N --rebase`), then `git switch main && git pull --ff-only`.
5. `npx --yes wrangler@4 deploy` in the clone.
6. Check that live matches `out/` by sha256: the new page (`curl -s https://ludalunizz.com/<slug>/`, with Cloudflare's injected bot-check `<script>(function(){function c()…</script>` removed first) and each figure (`curl -sL`, Cloudflare redirects `.html`).
7. If `Closes #N` did not close the issue, close it by hand: "Fixed by #PR".

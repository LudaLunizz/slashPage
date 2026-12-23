---
name: page
description: Add something to the user's website ludalunizz.com in the site's current house style. That can be a page for a repo, a page for a document (PDF), one page for a family of repos, a new repo on a family page, or a new or redrawn anatomy figure or a picture on a page that is already there. It writes the projects.toml block, puts figures on the house plate, makes the share picture, builds, checks the page headless at desktop and phone width and commits on a local branch. Use when the user types /page or says "add X to my website", "make a site page for X", "put X on ludalunizz.com", "put the X figure on the site", "put the X PDF on the site".
argument-hint: "PROJECT"
---

# /page PROJECT

Add PROJECT to ludalunizz.com the same way the pages already there were made.
This is local work only: build, check, commit on a branch. Nothing goes to GitHub or live until the user says so ("push it and deploy").

- Site clone (`SITE` below): `~/project ludalunizz.com/ludalunizz.com` (private repo LudaLunizz/ludalunizz.com, Cloudflare Worker).
- Figures: `~/project Anatomy/`, one folder per project.
- Preview: http://127.0.0.1:8841/ (serves `out/`).
- `SKILL_DIR` below: this skill's folder, with `place_figure.py` and `check_page.cjs`.
- The share picture and the check run a headless browser (no window opens): chrome-headless-shell from `~/.cache/ms-playwright`, driven by playwright-core from `~/.local/opt/n8n/node_modules`. `DBUS_SESSION_BUS_ADDRESS=unix:path=/nonexistent` keeps it inside the session's CPU and memory limits.
- The site uses the name LudaLunizz only, never a real name.

## What can be added

Work out which of these the user wants. Ask when it is not clear. One page can hold several: a document page with a figure and a picture is fine.

| The user wants | In `projects.toml` |
|---|---|
| a page for a repo | a new `[[project]]` block with `repo` and `points` |
| a page for a document | a new block with `download = "File.pdf"` and `format = "PDF · N pages"` in place of `repo`, `language`, `platforms` and `version`; the file goes in `assets/` |
| one page for a family of repos | one `[[project]]` block (slug, name, group, tagline, accent, language, seo, description) with one `[[project.part]]` block per repo, like `numerical` |
| a new repo in a family that is there | a `[[project.part]]` block after the family's last part |
| a new figure on a page that is there | the file added to that block's `anatomy` list (or that part's) |
| a redrawn figure | nothing: the same file, replaced |
| a picture (screenshot, photo) | `image = "<slug>.webp"`: one per page, under the tagline and above the figures (parts have none) |

## 1. Learn the house style (every run, never from memory)

The site changes, so read it fresh each time:
- The site's `README.md`: how pages, parts, documents, pictures, figures, accents and share pictures work.
- `projects.toml`: the comment at the top, and the newest `[[project]]` blocks (`git log -p -3 -- projects.toml`). Copy their key order, the length and tone of `tagline`, `seo` and `description` (at most 155 characters, the build checks), and the form of `points`: 2-5 short, plain sentences about what the program or document does for the user. No marketing words.
- `git log --stat -6`: the commits that added the last pages show every file a new page touches.

If the site now works differently from the steps below, follow the site and tell the user what changed.

## 2. Facts

Take every fact from the source. Do not invent features, platforms or numbers. Ask when something is not clear.

- **Repo** (a repo page, or each part of a family): `gh repo view LudaLunizz/<Name> --json name,description,visibility,primaryLanguage,latestRelease,url`, and its README (`gh api repos/LudaLunizz/<Name>/readme -H "Accept: application/vnd.github.raw"`). Local clone, if there is one: `~/project <Name>/<Name>`. The site shows public repos only: if the repo is private, stop and ask (make it public first, or wait).
- **Document:** ask where the file is unless the user said so. The site offers PDFs only (its button and search data say PDF). Read all of it, because it goes public. It must carry the user's copyright (`pdftotext FILE - | grep -c LudaLunizz`; the Token Savings Guide has "© 2026 LudaLunizz" on every page) and nothing private: no real name, no e-mail address other than hello@ludalunizz.com, no local paths, keys or tokens. If it fails either, stop and tell the user: the fix belongs in the document's source, not in the site.
- **Picture:** look at it before you use it. Nothing private on it: names, e-mail addresses, paths, notifications, other people's windows.
- `slug`: the repo name (a document: its short title) in lowercase (a-z, 0-9, -), like the slugs already there.
- `group`: use a group that is already there when it fits. Make a new group only after you ask.
- `accent`: the project's own colour (from its UI/CSS, logo, figure or document). It must look clearly different from every accent in `projects.toml`, parts included. Tell the user which colour you chose and where it came from. A family page has one for the page and one per part.
- `version`: the latest release tag. The build reads the current one from GitHub; this text is only the fallback. No release, or a document: leave the key out.
- A new part: check that the family block's `tagline`, `description` and `language` still cover it. If not, propose the change.

## 3. Find the figures

Find the project's folder in `~/project Anatomy/`. Compare the names in lowercase, without spaces, dashes and the word "anatomy" (`SubFloor anatomy` = subfloor, `RatioGolden` = ratiogolden). Look one level deeper too (`nero/nero-taskbar-anatomy/`). Never use `dont use/`.

- Use the dark figures: `*.html` files without `-light` in the name. Skip `shots/`, `checks/`, `source/`, `dump/` and `node_modules/`.
- More than one dark figure: list them and ask which go on the page, and in which order. The order in `anatomy = [...]` is the order on the page (Fig 1, Fig 2, ...). The page's first figure (on a family page: the first part's) is in its share picture.
- The name on the site must say which project it is: keep the source's name when it does (`subfloor-sonar.html`, `bankonme.html`), else put the slug in front (`layouts.html` → `nero-layouts.html`). Lowercase a-z, 0-9 and -, like the files in `assets/anatomy/`.
- No folder, or no figure in it: tell the user. The page can go up without a figure, or the user draws one first in `noname anatomy` (their list of figure prompts: `~/project Anatomy/anatomy-prompts.md`). Ask which.

## 4. Make the page

1. Back up first: `tar czf "/run/media/$USER/DataSink/0000 Claude deprecated/LudaLunizz-site.bak-<slug>-page-$(date +%F).tgz" --exclude=out --exclude=.git -C ~/"project ludalunizz.com" ludalunizz.com`. If DataSink is not mounted, tell the user and stop.
2. Update and branch. If another session works in the clone (changed files you did not make, or a branch you did not make), do not switch its branch: `git fetch`, `git worktree add ../wt-<slug>-page -b <slug>-page origin/main`, copy the clone's `lastmod.json` (not in git) into it and work there (`SITE` = the worktree). Else `git switch main && git pull --ff-only`, then, in a **separate call** (the guard hook checks the branch), `git switch -c <slug>-page`. Make sure `git config user.name` is `LudaLunizz` and `user.email` is `33155561+LudaLunizz@users.noreply.github.com`.
3. Figures: for each one, `python3 -I SKILL_DIR/place_figure.py FIGURE.html SITE --as NAME.html`. It copies the figure into `assets/anatomy/` with the site's copyright + MIT notice on top and puts it on the house plate: the width most site figures use and, at that width, the drawing padded to the shape they have (4:3), so its frame is the size of the others. It prints what it did. When it keeps a figure's shape (a wider figure, or one with a WebGL `<canvas>`), tell the user. It never overwrites a file: a redrawn figure is a change, so ask first, then run it again with `--replace` (step 1 holds the old file). If the check in step 9 shows the drawing off its own labels or layers, place it again with `--replace --keep-shape`.
4. Document: copy it into `assets/`, named after its title with dashes (`Token-Savings-Guide.pdf`). `format = "PDF · N pages"`, with N from `pdfinfo FILE`.
5. Picture: make it a WebP of at most 2640 px wide (twice the page column): `python3 -I -c "from PIL import Image; im = Image.open('PICTURE'); im.thumbnail((2640, 99999)); im.save('assets/<slug>.webp', quality=82)"`.
6. `projects.toml`: a new block goes after the last project of its group (a new group goes at the end), a new part after the family's last part. Keys in the order of the newest blocks, `image` before `anatomy`. `anatomy = [...]` lists the placed files in page order. For a figure on a page that is already there, only add the file to that block's (or part's) list.
7. `python3 build.py`. It stops on a missing key, a double slug, a description over 155 characters or a broken link. Fix the cause.
8. Share picture: `DBUS_SESSION_BUS_ADDRESS=unix:path=/nonexistent NODE_PATH=~/.local/opt/n8n/node_modules node tools/og.cjs $(ls -d ~/.cache/ms-playwright/chromium_headless_shell-*/*/chrome-headless-shell | head -1)`. It remakes every picture, so keep only the one of your page: `git restore -- assets/og/ ':!assets/og/<slug>.png'` (a new page's picture is a new file and stays anyway). For a page that was already there, keep its new picture only if its name, tagline or first figure changed. Then run `python3 build.py` again.
9. Check it: `DBUS_SESSION_BUS_ADDRESS=unix:path=/nonexistent NODE_PATH=~/.local/opt/n8n/node_modules node SKILL_DIR/check_page.cjs SITE <slug> ~/.cache/claude-tmp/page-check $(ls -d ~/.cache/ms-playwright/chromium_headless_shell-*/*/chrome-headless-shell | head -1)`. It measures every figure and picture on the page at 1920 and 390 px against the frame most site figures have, and saves a full-page screenshot at both widths. Every figure must load (exit 1 if not). A frame of another size needs a reason the user hears (a wider figure, a WebGL one). Look at both screenshots yourself: figures in the right order and nothing cut off, the picture sharp, facts and buttons right ("Download the PDF", format and size for a document). Look at `assets/og/<slug>.png` too: name, tagline and first figure must be there.
10. Preview: if nothing listens on :8841 (`ss -ltn | grep 8841`), start `python3 -m http.server 8841 --bind 127.0.0.1 --directory out` in the background.
11. Commit on the branch, worded like the newest commits (`Add <Name> page with its anatomy figure`, `Add <Name> page with its PDF and anatomy figure`). In the body, write the accent and where it came from. End with the Co-Authored-By line for Claude.
12. Tell the user: the preview link `http://127.0.0.1:8841/<slug>/`, the accent, what went where (figures in their order, document, picture), what the check found, and what is still open. The user's rule is two additions per push, so the page waits on its branch until a second addition is ready or the user says to push.

## 5. Go live (only when the user says "push it and deploy")

If the user said "local only", stop here.
1. Go through `~/.claude/gh-checklist.md`.
2. Open one issue per page on LudaLunizz/ludalunizz.com, in the user's own words.
3. `git push -u origin <branch>`. Open a PR into `main`: the body starts with `Closes #N` and ends with the Claude Code line.
4. Rebase-merge (`gh pr merge N --rebase`). Then get the merged `main` where you built the page: in the clone `git switch main && git pull --ff-only`; in a worktree `git fetch && git switch --detach origin/main` (`main` stays checked out in the clone).
5. `npx --yes wrangler@4 deploy` in that same folder. Never deploy from a clone where another session has changes: its unfinished work would go live. Leave the worktree until the user says it can go.
6. Check that live matches `out/` by sha256: the page (`curl -s https://ludalunizz.com/<slug>/`, with Cloudflare's injected bot-check `<script>(function(){function c()…</script>` removed first), each figure (`curl -sL`, Cloudflare redirects `.html`), and the document or picture.
7. If `Closes #N` did not close the issue, close it by hand: "Fixed by #PR".

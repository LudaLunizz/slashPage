// Copyright © 2026 LudaLunizz
// SPDX-License-Identifier: GPL-3.0-only

// Check one page of the built site the way visitors see it, headless (no window opens): every figure frame and picture
// at desktop (1920 px) and phone (390 px) width, compared with the frame most figures on the site have at that width,
// plus a full-page screenshot of the page at both widths to look at. Exit 1 when a figure or picture does not load.
//   NODE_PATH=<folder with playwright-core> node check_page.cjs SITE_DIR SLUG OUT_DIR CHROME
const { chromium } = require('playwright-core');
const http = require('http'), fs = require('fs'), path = require('path');

const [site, slug, outDir, chrome] = process.argv.slice(2);
if (!chrome) { console.error('usage: node check_page.cjs SITE_DIR SLUG OUT_DIR CHROME'); process.exit(2); }
const root = path.resolve(site, 'out');
const types = { '.html': 'text/html', '.css': 'text/css', '.js': 'text/javascript', '.woff2': 'font/woff2', '.ttf': 'font/ttf', '.jpg': 'image/jpeg', '.png': 'image/png', '.webp': 'image/webp', '.mp4': 'video/mp4', '.pdf': 'application/pdf' };
const srv = http.createServer((req, res) => {
  let f;
  try { f = path.join(root, decodeURIComponent(req.url.split('?')[0])); } catch { return res.writeHead(400).end(); }
  if (f !== root && !f.startsWith(root + path.sep)) return res.writeHead(403).end();
  if (fs.existsSync(f) && fs.statSync(f).isDirectory()) f = path.join(f, 'index.html');
  if (!fs.existsSync(f)) return res.writeHead(404).end();
  res.writeHead(200, { 'Content-Type': types[path.extname(f)] || 'application/octet-stream' }).end(fs.readFileSync(f));
});

(async () => {
  await new Promise(r => srv.listen(0, '127.0.0.1', r));
  const base = `http://127.0.0.1:${srv.address().port}/`;
  const slugs = fs.readdirSync(root).filter(d => fs.existsSync(path.join(root, d, 'index.html')) && !['privacy', 'artcraftstats', 'about'].includes(d));
  if (!slugs.includes(slug)) { console.error(`no page ${slug}/ in ${root}: build first`); process.exit(2); }
  fs.mkdirSync(outDir, { recursive: true });
  const browser = await chromium.launch({ executablePath: chrome, args: ['--no-sandbox'] });
  let bad = 0;
  for (const width of [1920, 390]) {
    const page = await browser.newPage({ viewport: { width, height: 1000 }, reducedMotion: 'reduce' });
    const rows = [];
    for (const s of slugs) {
      await page.goto(base + s + '/', { waitUntil: 'networkidle' });
      // figures load lazily, once they come near the screen: walk down the page first
      for (let y = 0; y < await page.evaluate(() => document.body.scrollHeight); y += 700) await page.evaluate(y => scrollTo(0, y), y);
      await page.waitForLoadState('networkidle');
      await page.waitForTimeout(500);
      const found = await page.evaluate(() => ({
        sideways: document.documentElement.scrollWidth > innerWidth + 1,
        items: [...document.querySelectorAll('iframe.anatomy, img.shot')].map(f => {
          const b = f.getBoundingClientRect(), img = f.tagName === 'IMG';
          return { file: (f.getAttribute('src') || '(no src)').split('/').pop(), kind: img ? 'picture' : 'figure', w: Math.round(b.width), h: Math.round(b.height),
                   loaded: img ? f.complete && f.naturalWidth > 0 : !!f.contentDocument?.querySelector('.iso-page'), natural: img ? f.naturalWidth : 0 };
        }),
      }));
      rows.push(...found.items.map(r => ({ page: s, ...r })));
      if (s === slug) {
        if (found.sideways) { bad++; console.log(`@${width}: the page scrolls sideways`); }
        await page.evaluate(() => scrollTo(0, 0));
        await page.addStyleTag({ content: '.consent{display:none!important}' }); // the privacy question would hide the first figure
        await page.screenshot({ path: path.join(outDir, `${slug}-${width}.png`), fullPage: true });
      }
    }
    const heights = {};
    for (const r of rows) if (r.kind === 'figure' && r.loaded) heights[r.h] = (heights[r.h] || 0) + 1;
    const house = +Object.keys(heights).sort((a, b) => heights[b] - heights[a])[0];
    console.log(`@${width} px: most figure frames on the site are ${house} px high (${heights[house]} of ${rows.filter(r => r.kind === 'figure').length})`);
    for (const r of rows.filter(r => r.page === slug)) {
      let say = 'ok';
      if (!r.loaded) { say = 'DID NOT LOAD'; bad++; }
      else if (r.kind === 'figure' && Math.abs(r.h - house) > 2) say = `not the house frame (${house} px): look at the screenshot`;
      else if (r.kind === 'picture') say = `ok, file ${r.natural} px wide`;
      console.log(`  ${r.kind} ${r.file}: ${r.w}x${r.h}  ${say}`);
    }
    await page.close();
  }
  console.log(`screenshots: ${path.join(outDir, slug)}-1920.png and -390.png`);
  await browser.close();
  srv.close();
  process.exitCode = bad ? 1 : 0;
})();

// Draws site/assets/share.png, the image that apps show for a shared link.
//   NODE_PATH=DIR/node_modules node tools/site/share.cjs     (DIR has playwright)
// The typical result comes from bench/lean/results.json. After a change, raise the
// number in `share.png?v=N` on both pages, because apps keep the old image.
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

const root = path.resolve(__dirname, '../..');
const site = path.join(root, 'site');
const result = JSON.parse(fs.readFileSync(path.join(root, 'bench/lean/results.json')));
const least = Math.floor(Math.min(...Object.values(result.command_ms).map(v => v.lean / v.loeb)) / 10) * 10;
const lines = [
  [['Lean 4, rewritten in '], ['Blood', true], ['.']],
  [[`${result.times_faster.median.toFixed(1)}× faster`, true], [' kernel · '], ['1 MB', true], [' peak RAM.']],
  [[`${least}× faster`, true], [' cold starts · '], [`${result.times_smaller.median.toFixed(1)}× smaller`, true], [' proofs.']],
];

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ bypassCSP: true, viewport: { width: 1200, height: 630 } });
  await page.route('https://loeb.sh/**', route => {
    const { pathname } = new URL(route.request().url());
    return route.fulfill({ path: path.join(site, pathname === '/' ? 'index.html' : pathname) });
  });
  await page.goto('https://loeb.sh/');
  await page.evaluate(lines => {
    const card = document.createElement('div');
    card.className = 'card';
    card.append(document.querySelector('.lockup'));
    for (const segments of lines) {
      const line = document.createElement('p');
      for (const [text, isStamp] of segments) {
        if (isStamp) {
          const mark = document.createElement('span');
          mark.className = 'stamp';
          mark.textContent = text;
          line.append(mark);
        } else {
          line.append(text);
        }
      }
      card.append(line);
    }
    document.querySelector('main').replaceChildren(card);
    for (const extra of document.querySelectorAll('.corner, footer')) extra.remove();
  }, lines);
  await page.addStyleTag({ content: `
    main { max-width: none; padding: 0 }
    .card { padding: 112px 66px 0 }
    .card .lockup { --cap: 204px; height: 204px; margin: 0 0 46px }
    .card p { font-size: 35px; line-height: 1.68; white-space: nowrap }
  ` });
  await page.evaluate(() => document.fonts.ready);
  await page.screenshot({ path: path.join(site, 'assets/share.png'), clip: { x: 0, y: 0, width: 1200, height: 630 } });
  await browser.close();
})();

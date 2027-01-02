// Checks the website in a browser, straight from site/.
//   NODE_PATH=DIR/node_modules node tools/site/check.cjs     (DIR has playwright)
// Opens every tab and step at five widths and looks for content that runs off the
// page, compares the code on the page with site/proofs, tries the copy buttons, and
// loads the page without JavaScript. The headers come from site/vercel.json.
const assert = require('assert/strict');
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

const site = path.resolve(__dirname, '../../site');
const read = name => fs.readFileSync(path.join(site, name), 'utf8');
const policy = JSON.parse(read('vercel.json')).headers[0].headers.find(h => h.key === 'Content-Security-Policy').value;
const pages = { '/': 'index.html', '/compatibility': 'compatibility.html' };
const verdicts = { Mismatch: 'type mismatch', Unequal: 'type mismatch', ZeroIsOne: '1 different', FiveIsTwo: '1 different', FourBelowTwo: '1 different' };

async function open(browser, errors, options = {}) {
  const page = await (await browser.newContext(options)).newPage();
  page.on('pageerror', error => errors.push(error.message));
  page.on('console', message => { if (message.type() === 'error') errors.push(message.text()); });
  await page.route('https://loeb.sh/**', route => {
    const { pathname } = new URL(route.request().url());
    if (pathname === '/_vercel/insights/script.js') {
      return route.fulfill({
        status: 200,
        contentType: 'application/javascript; charset=utf-8',
        body: '',
        headers: { 'Content-Security-Policy': policy },
      });
    }
    const file = path.join(site, pages[pathname] ?? pathname);
    if (!fs.existsSync(file)) {
      errors.push(`missing ${pathname}`);
      return route.fulfill({ status: 404 });
    }
    return route.fulfill({ path: file, headers: { 'Content-Security-Policy': policy } });
  });
  return page;
}

const overflow = page => page.evaluate(() => [...document.querySelectorAll('body *')]
  .filter(e => !e.closest('.tabs, .grain, svg, .sr') && getComputedStyle(e).visibility !== 'hidden'
    && e.getBoundingClientRect().right > innerWidth + 1)
  .map(e => `${e.tagName}.${e.className}`));

async function checkPanel(page, id) {
  const panel = page.locator(`#${id}`);
  assert(await panel.isVisible(), id);
  assert.deepEqual(await overflow(page), [], id);
  const download = panel.locator('.get').first();
  if (await download.count()) {
    const file = await download.getAttribute('href');
    assert.equal((await panel.locator('.source').textContent()).trimEnd(), read(file).trimEnd(), file);
    const verdict = verdicts[path.basename(file, '.lean')] ?? 'accepted';
    assert.equal(await panel.locator('.verdict .stamp').textContent(), verdict, file);
  }
  for (const step of await panel.locator('.track button').all()) {
    await step.click();
    assert.equal(await panel.locator('.state:visible').count(), 1, id);
    assert.deepEqual(await overflow(page), [], id);
  }
}

(async () => {
  const browser = await chromium.launch();
  const errors = [];
  try {
    const page = await open(browser, errors);
    for (const width of [1440, 1024, 768, 390, 320]) {
      await page.setViewportSize({ width, height: 900 });
      await page.goto('https://loeb.sh/');
      await page.evaluate(() => document.fonts.ready);
      for (const tab of await page.locator('[role=tab]').all()) {
        await tab.click();
        await checkPanel(page, await tab.getAttribute('aria-controls'));
      }
      await page.locator('#tab-one-proof').click();
      await page.locator('#one-proof .letter').click();
      assert(await page.locator('#one-mismatch').isVisible());
      await page.goto('https://loeb.sh/compatibility');
      assert.deepEqual(await overflow(page), []);
      console.log(`${width} px ok`);
    }

    const copy = await open(browser, errors, { permissions: ['clipboard-read', 'clipboard-write'] });
    await copy.goto('https://loeb.sh/');
    for (const id of ['get-terminal', 'get-agent', 'get-source']) {
      await copy.locator(`#tab-${id}`).click();
      await copy.locator(`#${id} .copy`).click();
      const text = await copy.evaluate(() => navigator.clipboard.readText());
      assert.equal(text, (await copy.locator(`#${id} code`).textContent()).trim());
    }
    console.log('copy buttons ok');

    const plain = await open(browser, errors, { javaScriptEnabled: false });
    await plain.goto('https://loeb.sh/');
    assert.equal(await plain.locator('[role=tabpanel]:visible').count(), await plain.locator('[role=tabpanel]').count());
    console.log('without JavaScript ok');
    assert.deepEqual(errors, []);
  } finally {
    await browser.close();
  }
})();

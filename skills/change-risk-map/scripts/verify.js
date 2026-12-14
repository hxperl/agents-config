// Render a built change risk map headlessly and check it.
// Usage: node verify.js <dir containing node_modules/playwright-core> <map.html> <out dir>
// Writes full.png and hover.png to <out dir>, prints card count and page errors.
// Exit 0 = rendered with no page errors and every card present, 1 otherwise.
// It never opens a visible browser window.
const path = require('path');
const [pwDir, html, outDir] = process.argv.slice(2);
if (!pwDir || !html || !outDir) {
  console.error('usage: node verify.js <playwright-core parent dir> <map.html> <out dir>');
  process.exit(1);
}
const { chromium } = require(path.join(pwDir, 'node_modules', 'playwright-core'));
(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1280, height: 900 } });
  const errors = [];
  page.on('pageerror', e => errors.push(e.message));
  page.on('console', m => { if (m.type() === 'error') errors.push(m.text()); });
  await page.goto('file://' + path.resolve(html));
  await page.waitForTimeout(300);
  await page.screenshot({ path: path.join(outDir, 'full.png'), fullPage: true });
  const expected = await page.evaluate(() => JSON.parse(document.getElementById('data').textContent).cards.length);
  const rendered = await page.$$eval('section.card', els => els.length);
  const firstRef = await page.$('section.card a.ref');
  let popupShown = false;
  if (firstRef) {
    await firstRef.hover();
    await page.waitForTimeout(150);
    popupShown = await page.$eval('#pop', el => getComputedStyle(el).display !== 'none');
    await page.screenshot({ path: path.join(outDir, 'hover.png') });
  }
  console.log(JSON.stringify({ expectedCards: expected, renderedCards: rendered, popupShown, errors }));
  await browser.close();
  process.exit(errors.length === 0 && expected === rendered && popupShown ? 0 : 1);
})().catch(e => { console.error(e.message); process.exit(1); });

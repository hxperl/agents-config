// Usage: node browser_check.cjs <playwright module dir> <page.html> <out dir> <prefix>
// Opens the page from file:// offline, walks the same interactions in 4 viewport/theme combos,
// saves full-page screenshots and writes <prefix>-log.json (console errors, page errors, http requests, checks).
// Needs a local Playwright install and Chrome; pass the playwright package directory as the first argument.
// DUMP_DOM=<dir> also writes the <main> markup per step, to explain any pixel difference.
const fs = require('node:fs');
const path = require('node:path');
const {pathToFileURL} = require('node:url');
const [, , pwDir, pagePath, outDir, prefix] = process.argv;
const {chromium} = require(pwDir);

const combos = [
  {name: 'desktop-light', viewport: {width: 1440, height: 900}, colorScheme: 'light'},
  {name: 'desktop-dark', viewport: {width: 1440, height: 900}, colorScheme: 'dark'},
  {name: 'mobile-light', viewport: {width: 390, height: 844}, colorScheme: 'light'},
  {name: 'mobile-dark', viewport: {width: 390, height: 844}, colorScheme: 'dark'},
];

(async () => {
  fs.mkdirSync(outDir, {recursive: true});
  const browser = await chromium.launch({channel: 'chrome', headless: true});
  const log = {page: path.basename(pagePath), combos: {}};
  try {
    for (const combo of combos) {
      const context = await browser.newContext({viewport: combo.viewport, colorScheme: combo.colorScheme,
        offline: true, reducedMotion: 'reduce', deviceScaleFactor: 1});
      const page = await context.newPage();
      const record = {consoleErrors: [], pageErrors: [], http: [], checks: {}, overflowX: null};
      page.on('console', m => { if (m.type() === 'error') record.consoleErrors.push(m.text()); });
      page.on('pageerror', e => record.pageErrors.push(e.message));
      page.on('request', r => { if (!r.url().startsWith('file:')) record.http.push(r.url()); });
      const url = pathToFileURL(path.resolve(pagePath)).href;
      const shot = async step => {
        await page.evaluate(() => document.fonts.ready);
        await page.evaluate(() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r))));
        await page.waitForTimeout(600);
        await page.screenshot({path: path.join(outDir, `${prefix}-${combo.name}-${step}.png`), fullPage: true});
        if (process.env.DUMP_DOM) fs.writeFileSync(path.join(process.env.DUMP_DOM, `${prefix}-${combo.name}-${step}.html`),
          await page.evaluate(() => JSON.stringify({scroll: [scrollX, scrollY], hash: location.hash, active: document.activeElement?.outerHTML?.slice(0, 200)}) + '\n' +
            document.querySelector('main').outerHTML.replace(/></g, '>\n<')));
      };
      await page.goto(url);
      record.checks.title = await page.title();
      record.checks.h1 = await page.locator('h1').textContent();
      record.checks.snapshot = await page.locator('#snapshot').textContent();
      record.overflowX = await page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth);
      await shot('01-overview');

      // Screen selection: first overview card, then the first API, then the first table chip.
      await page.locator('#center .overview-card').first().click();
      const target = await page.evaluate(() => {
        const map = JSON.parse(document.getElementById('mapping').textContent);
        const screen = map.screens.find(s => s.apis.length && s.apis.some(a => a.tables.length));
        return {group: map.screenGroups.findIndex(g => g.id === screen.group), title: screen.title, api: screen.apis.findIndex(a => a.tables.length)};
      });
      await page.locator('#rail details').nth(target.group).evaluate(d => { d.open = true; });
      await page.locator('#rail .rail-screen').filter({hasText: target.title}).first().click();
      record.checks.screenTitle = await page.locator('#center h2').textContent();
      await page.locator('#center .route').nth(target.api).click();
      record.checks.apiPressed = await page.locator('#center .route[aria-pressed=true]').count();
      await page.locator('#center .chip').first().click();
      record.checks.inspector = await page.locator('#inspector h2').textContent();
      record.checks.hash = await page.evaluate(() => location.hash);
      await shot('02-screen');

      // Search by column name.
      await page.keyboard.press('/');
      record.checks.searchFocused = await page.evaluate(() => document.activeElement.id === 'search');
      await page.locator('#search').fill('created_at');
      record.checks.searchSummary = await page.locator('#center [role=status]').textContent();
      await page.locator('#center .search-item').first().click();
      record.checks.searchOpened = await page.locator('#inspector h2').textContent();
      await shot('03-search');

      // Domain ERD: zoom, drag, keyboard, fit.
      await page.locator('#search').fill('');
      await page.locator('#domains').click();
      const svg = page.locator('#center svg.erd-viewport').first();
      const before = await svg.getAttribute('viewBox');
      await page.locator('#center .erd-controls button').nth(0).click();
      const zoomed = await svg.getAttribute('viewBox');
      await svg.scrollIntoViewIfNeeded();
      const box = await svg.boundingBox();
      await page.mouse.move(box.x + box.width / 2, box.y + box.height / 2);
      await page.mouse.down();
      await page.mouse.move(box.x + box.width / 2 - 60, box.y + box.height / 2 - 30, {steps: 5});
      await page.mouse.up();
      const dragged = await svg.getAttribute('viewBox');
      await svg.focus();
      await page.keyboard.press('ArrowRight');
      const keyed = await svg.getAttribute('viewBox');
      record.checks.diagram = {zoomChanged: before !== zoomed, dragChanged: zoomed !== dragged, keyChanged: dragged !== keyed};
      await page.locator('#center .erd-controls button').nth(3).click();
      await page.locator('#center .erd-node').first().focus();
      await page.keyboard.press('Enter');
      record.checks.nodeOpened = await page.locator('#inspector h2').textContent();
      await shot('04-domains');

      // Every domain in the rail renders; last one shown.
      const domainButtons = await page.locator('#rail .domain-nav').count();
      for (let i = 0; i < domainButtons; i++) await page.locator('#rail .domain-nav').nth(i).click();
      record.checks.domainsVisited = domainButtons;
      await shot('05-last-domain');

      // Full table catalog and reload restores the hash.
      await page.locator('#tables').click();
      await page.locator('#center .catalog-item').first().click({force: true}).catch(async () => {
        await page.locator('#center details.catalog-section').first().evaluate(d => { d.open = true; });
        await page.locator('#center .catalog-item').first().click();
      });
      const tableHash = await page.evaluate(() => location.hash);
      await page.reload();
      record.checks.reloadRestored = (await page.evaluate(() => location.hash)) === tableHash &&
        (await page.locator('#inspector h2').textContent()).length > 0;
      await shot('06-tables');
      log.combos[combo.name] = record;
      await context.close();
    }
  } finally {
    await browser.close();
  }
  fs.writeFileSync(path.join(outDir, `${prefix}-log.json`), JSON.stringify(log, null, 2));
  console.log(JSON.stringify(Object.fromEntries(Object.entries(log.combos).map(([k, v]) =>
    [k, {console: v.consoleErrors.length, page: v.pageErrors.length, http: v.http.length, overflowX: v.overflowX, ...v.checks}]))));
})().catch(error => { console.error(error); process.exit(1); });

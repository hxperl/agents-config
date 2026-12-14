// Usage: node browser_check.cjs <playwright module dir> <page.html> <out dir> <prefix>
// Opens the page from file:// offline, walks the same interactions in 4 viewport/theme combos,
// saves full-page screenshots and writes <prefix>-log.json (console errors, page errors, http requests, checks).
// Use the installed Chrome channel or set CHROME_BIN to a compatible Chromium executable.
// DUMP_DOM=<dir> also writes the <main> markup per step, to explain any pixel difference.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const {pathToFileURL} = require('node:url');
const [, , pwDir, pagePath, outDir, prefix] = process.argv;
if (!prefix || !outDir || !pagePath || !pwDir) {
  console.error('usage: node browser_check.cjs <playwright module dir> <page.html> <out dir> <prefix>');
  process.exit(2);
}
const {chromium} = require(path.resolve(pwDir));

const combos = [
  {name: 'desktop-light', viewport: {width: 1440, height: 900}, colorScheme: 'light'},
  {name: 'desktop-dark', viewport: {width: 1440, height: 900}, colorScheme: 'dark'},
  {name: 'mobile-light', viewport: {width: 390, height: 844}, colorScheme: 'light'},
  {name: 'mobile-dark', viewport: {width: 390, height: 844}, colorScheme: 'dark'},
];

(async () => {
  fs.mkdirSync(outDir, {recursive: true});
  if (process.env.DUMP_DOM) fs.mkdirSync(process.env.DUMP_DOM, {recursive: true});
  const executable = process.env.CHROME_BIN ? {executablePath: process.env.CHROME_BIN} : {channel: 'chrome'};
  const browser = await chromium.launch({...executable, headless: true});
  let failed = false;
  const log = {page: path.basename(pagePath), combos: {}};
  try {
    for (const combo of combos) {
      const context = await browser.newContext({viewport: combo.viewport, colorScheme: combo.colorScheme,
        offline: true, reducedMotion: 'reduce', deviceScaleFactor: 1});
      const page = await context.newPage();
      page.setDefaultTimeout(8000);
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
      const inspector = page.locator('#inspector h2');
      const selected = key => page.evaluate(key => new URLSearchParams(location.hash.slice(1)).get(key), key);
      try {
        await page.goto(url);
        record.checks.title = await page.title();
        record.checks.h1 = await page.locator('h1').textContent();
        record.checks.snapshot = await page.locator('#snapshot').textContent();
        record.overflowX = await page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth);
        await shot('01-overview');

        const input = await page.evaluate(() => {
          const map = JSON.parse(document.getElementById('mapping').textContent);
          const screen = map.screens.find(s => s.apis.some(a => a.tables.length))
            ?? map.screens.find(s => s.apis.length) ?? map.screens[0];
          const group = map.screenGroups.findIndex(g => g.id === screen?.group);
          const screensInGroup = map.screens.filter(s => s.group === screen?.group);
          const api = screen?.apis.findIndex(a => a.tables.length) ?? -1;
          return {id: screen?.id, group, screen: screensInGroup.indexOf(screen),
            api: api >= 0 ? api : screen?.apis.length ? 0 : -1, hasTables: api >= 0,
            searchTable: tableByName.keys().next().value, domains: map.domainView.domains.map(d => d.id)};
        });
        if (input.id) {
          const group = page.locator('#rail details').nth(input.group);
          await group.evaluate(d => { d.open = true; });
          await group.locator('.rail-screen').nth(input.screen).click();
          assert.equal(await selected('screen'), input.id);
          record.checks.screenTitle = await page.locator('#center h2').textContent();
          if (input.api >= 0) {
            await page.locator('#center .route').nth(input.api).click();
            record.checks.apiPressed = await page.locator('#center .route[aria-pressed=true]').count();
            assert.equal(record.checks.apiPressed, 1);
            assert.equal(await selected('api'), String(input.api));
            if (input.hasTables) {
              const chip = page.locator('#center .chip').first();
              const table = await chip.locator('code').textContent();
              await chip.click();
              assert.equal(await inspector.textContent(), table);
              record.checks.inspector = table;
            }
          }
        } else {
          record.checks.screenTitle = 'skipped (no screens)';
        }
        await shot('02-screen');

        await page.keyboard.press('/');
        record.checks.searchFocused = await page.evaluate(() => document.activeElement.id === 'search');
        assert.equal(record.checks.searchFocused, true);
        await page.locator('#search').fill(input.searchTable);
        record.checks.searchSummary = await page.locator('#center [role=status]').textContent();
        await page.getByText(input.searchTable, {exact: true}).and(page.locator('#center .search-item strong.mono')).click();
        record.checks.searchOpened = await inspector.textContent();
        assert.equal(record.checks.searchOpened, input.searchTable);
        await shot('03-search');

        // Find a domain with a diagram even if the first domain has no tables.
        await page.locator('#search').fill('');
        await page.locator('#domains').click();
        const svg = page.locator('#center svg.erd-viewport').first();
        const nav = page.locator('#rail .domain-nav');
        assert.equal(await nav.count(), input.domains.length);
        for (let i = 0; i < input.domains.length && !(await svg.count()); i++) {
          await nav.nth(i).click();
        }
        assert.equal(await svg.count(), 1, 'no domain relationship diagram');
        await svg.and(page.locator('[viewBox]')).waitFor();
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
        assert.ok(Object.values(record.checks.diagram).every(Boolean), 'diagram interaction failed');
        await page.locator('#center .erd-controls button').nth(3).click();
        assert.equal(await svg.getAttribute('viewBox'), before, 'diagram reset failed');
        const node = page.locator('#center .erd-node:has(.erd-node-head)').first();
        const nodeTitle = await node.locator('.erd-title').textContent();
        await node.focus();
        await page.keyboard.press('Enter');
        record.checks.nodeOpened = await inspector.textContent();
        assert.equal(record.checks.nodeOpened, nodeTitle);
        await shot('04-domains');

        // Every domain in the rail renders; last one shown.
        for (const [i, id] of input.domains.entries()) {
          await nav.nth(i).click();
          assert.equal(await selected('domain'), id);
        }
        record.checks.domainsVisited = input.domains.length;
        await shot('05-last-domain');

        // Full table catalog and reload restores the hash.
        await page.locator('#tables').click();
        const firstItem = page.locator('#center .catalog-item').first();
        await firstItem.evaluate(item => {
          for (let detail = item.closest('details'); detail; detail = detail.parentElement.closest('details')) {
            detail.open = true;
          }
        });
        const firstName = await firstItem.locator('strong').textContent();
        await firstItem.click();
        assert.equal(await inspector.textContent(), firstName);
        const tableHash = await page.evaluate(() => location.hash);
        await page.reload();
        record.checks.reloadRestored = (await page.evaluate(() => location.hash)) === tableHash &&
          (await inspector.textContent()) === firstName;
        assert.equal(record.checks.reloadRestored, true);
        await shot('06-tables');
      } catch (error) {
        record.failure = error.message;
      } finally {
        record.overflowX = Math.max(record.overflowX ?? 0,
          await page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth));
        failed ||= !!record.failure || record.overflowX > 0 || record.consoleErrors.length > 0 ||
          record.pageErrors.length > 0 || record.http.length > 0;
      }
      log.combos[combo.name] = record;
      await context.close();
    }
  } finally {
    await browser.close();
  }
  fs.writeFileSync(path.join(outDir, `${prefix}-log.json`), JSON.stringify(log, null, 2));
  console.log(JSON.stringify(Object.fromEntries(Object.entries(log.combos).map(([k, v]) =>
    [k, {console: v.consoleErrors.length, page: v.pageErrors.length, http: v.http.length, overflowX: v.overflowX, failure: v.failure, ...v.checks}]))));
  if (failed) process.exitCode = 1;
})().catch(error => { console.error(error); process.exit(1); });

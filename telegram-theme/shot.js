// Screenshots previews/*.html into previews/*.png (run after make_previews.py).
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ deviceScaleFactor: 2 });
  for (const key of ['light', 'dark', 'amoled']) {
    await page.goto('file://' + path.join(__dirname, 'previews', key + '.html'));
    await page.locator('body').screenshot({ path: path.join(__dirname, 'previews', key + '.png') });
  }
  await browser.close();
})();

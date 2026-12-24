// Run after generating the sandboxed bundle. Browser dependency is optional.
const {chromium} = require('playwright-core');
const assert = require('node:assert/strict');
const pairs = require('../../docs/disclosure.json');

(async () => {
  const browser = await chromium.launch({executablePath:process.env.CHROME_PATH});
  try {
    for (const width of [1360, 650, 390]) {
      const page = await browser.newPage({viewport:{width,height:900}});
      let total = 0;
      for (const [name,pair] of Object.entries(pairs)) {
        for (const [arm,row] of Object.entries(pair)) {
          await page.setContent(row.html);
          const stats = await page.evaluate(() => {
            const folds = [...document.querySelectorAll('main details:not([open])')];
            const fits = () => document.documentElement.scrollWidth <= innerWidth + 1;
            const closed = fits();
            for (const fold of folds) fold.querySelector('summary').click();
            const open = fits() && folds.every(fold=>fold.open);
            return {closed, open, count:folds.length};
          });
          assert.equal(stats.count,row.closed.folds,name);
          assert(stats.closed && stats.open, JSON.stringify({name,arm,width,stats}));
          total += stats.count;
        }
      }
      await page.close();
      console.log(width, total, 'disclosures checked');
    }
  } finally {
    await browser.close();
  }
})().catch(error=>{console.error(error);process.exitCode=1});

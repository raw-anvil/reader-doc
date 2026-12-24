// Serve docs locally first. No submissions or participant records.
const {chromium} = require('playwright-core');
const assert = require('node:assert/strict');

async function focusCheck(page, selector) {
  return page.evaluate(selector => {
    const el = document.activeElement;
    if (!el.matches(selector)) return 'unexpected focus';
    const rect = el.getBoundingClientRect();
    const top = document.elementFromPoint(rect.x + rect.width/2, rect.y + rect.height/2);
    return el.contains(top) ? null : top?.tagName || 'outside viewport';
  }, selector);
}

async function run() {
  const browser = await chromium.launch({executablePath:process.env.CHROME_PATH});
  try {
    let failures = 0;
    for (const [width,height] of [[390,844],[740,340],[320,480],[1280,800]]) {
      const page = await browser.newPage({viewport:{width,height}});
      // Keep the same option order on each run.
      page.setDefaultTimeout(8000);
      await page.addInitScript(() => { Math.random = () => 0.9; });
      let checks = 0, missed = 0;
      for (const kind of ['deep','explain']) {
        for (let slot = 0; slot < 10; slot++) {
          const url = new URL('study.html',process.argv[2] || 'http://127.0.0.1:8563/');
          url.search = new URLSearchParams({kind,slot});
          await page.goto(url.href);
          await page.click('#start');
          await page.waitForSelector('#play:visible');
          await page.locator('#questions input').first().focus();
          for (const [step,index] of [0,1,2,3,4,3,2,1,0].entries()) {
            if (step) await page.keyboard.press(step <= 4 ? 'Tab' : 'Shift+Tab');
            const selector = index === 4 ? '#quiz button' : '#quiz input[name=q'+index+']';
            const issue = await focusCheck(page, selector);
            checks++;
            if (issue) {
              console.error(width,kind,slot,selector,issue);
              missed++;
            }
            if (index < 4) await page.keyboard.press('Space');
          }
          assert.equal(await page.locator('#quiz input:checked').count(),4);
        }
      }
      await page.close();
      console.log(width,height,missed,'obscured of',checks);
      failures += missed;
    }
    assert.equal(failures,0);
  } finally {
    await browser.close();
  }
}
run().catch(error => {console.error(error);process.exitCode=1;});

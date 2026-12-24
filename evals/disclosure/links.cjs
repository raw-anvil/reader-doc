// Serve docs locally. The optional baseline run checks the old URL behavior too.
const {chromium} = require('playwright-core');
const assert = require('node:assert/strict');
const base = process.argv[2] || 'http://127.0.0.1:8563/';

async function run() {
  const browser = await chromium.launch({executablePath:process.env.CHROME_PATH});
  try {
    const page = await browser.newPage();
    page.setDefaultTimeout(6000);
    let restored = 0;
    for (const project of ['react','spring','kafka','fastapi','axios']) {
      for (const kind of ['deep','explain']) {
        for (const mode of ['revision','plain']) {
          await page.goto(base+'#'+project+'/'+kind);
          await page.locator('[data-mode='+mode+']').click();
          await page.waitForSelector('[data-mode='+mode+'][aria-pressed=true]');
          await page.reload();
          await page.waitForSelector('#panels iframe');
          const source = await page.locator('#panels article a').first().getAttribute('href');
          const arm = mode==='plain' ? 'plain' : 'before';
          if (source.endsWith('/'+project+'-'+kind+'-1-'+arm+'/doc.html')) restored++;
        }
      }
    }
    console.log(restored,'of 20 comparisons restored');
    assert.equal(restored,20);
    await page.setViewportSize({width:390,height:844});
    await page.goto(base+'?private=omit#kafka/deep/plain');
    await page.click('[data-key=spring]');
    await page.click('[data-kind=explain]');
    await page.waitForURL(url => url.hash==='#spring/explain/plain');
    await page.click('.results-link');
    await page.click('#share-link');
    assert.equal(await page.locator('dialog pre').innerText(),base+'#spring/explain/plain');
    await page.keyboard.press('Escape');
    await page.click('[data-mode=revision]');
    await page.waitForSelector('[data-mode=revision][aria-pressed=true]');
    await page.goBack();
    await page.goBack();
    await page.waitForSelector('[data-mode=plain][aria-pressed=true]');
    assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
  } finally {
    await browser.close();
  }
}

run().catch(error=>{console.error(error);process.exitCode=1;});

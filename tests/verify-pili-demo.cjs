// Manual browser check of the Pili Words demo. Uses the locally installed
// Playwright and Chrome, like verify-demo.cjs:
//   PLAYWRIGHT_PATH, CHROME_PATH, DEMO_URL (default http://127.0.0.1:4321), DEMO_EVIDENCE
// Each device opens the page, starts the demo, plays the first step of the
// tutorial by tapping, skips it, and closes and reopens the game to see that it
// remembers. Look at the pictures it writes.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const { chromium } = require(process.env.PLAYWRIGHT_PATH || 'playwright');

const base = process.env.DEMO_URL || 'http://127.0.0.1:4321';
const evidence = process.env.DEMO_EVIDENCE || path.join(require('node:os').tmpdir(), 'pili-words-browser-check');
const devices = [
  { name: 'phone', viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true, deviceScaleFactor: 2 },
  { name: 'small-phone', viewport: { width: 320, height: 568 }, isMobile: true, hasTouch: true, deviceScaleFactor: 2 },
  { name: 'desktop', viewport: { width: 1280, height: 900 } },
];

const started = frame => frame.waitForFunction(() => document.querySelector('#canvas') && !document.querySelector('#status'), null, { timeout: 90000 });

async function check(browser, device) {
  const context = await browser.newContext(device);
  const page = await context.newPage();
  const errors = [];
  const requests = [];
  page.on('pageerror', error => errors.push(error.message));
  page.on('console', message => { if (message.type() === 'error') errors.push(message.text()); });
  page.on('request', request => requests.push(request.url()));
  await page.goto(`${base}/pili-words/#play`);
  assert.equal(await page.locator('iframe').count(), 0, 'The game loads only on demand');
  assert.ok(!requests.some(url => /\.(wasm|pck)/.test(url)));
  assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth), 'No sideways scrolling');
  await page.screenshot({ path: path.join(evidence, `${device.name}-page.png`), fullPage: true });
  await page.getByRole('button', { name: 'Play now' }).click();
  const frame = await (await page.locator('iframe').elementHandle()).contentFrame();
  await frame.waitForURL(/pili-words-play/);
  await started(frame);
  assert.ok(requests.some(url => /index\.[0-9a-f]{12}\.pck$/.test(url)), 'The current game pack is loaded');
  await page.locator('iframe').evaluate(iframe => iframe.scrollIntoView({ block: 'center', behavior: 'instant' }));
  await page.waitForTimeout(5000);

  const canvas = frame.locator('#canvas');
  const box = await canvas.boundingBox();
  assert.ok(Math.abs(box.width / box.height - 9 / 16) < 0.02, `The game keeps its shape: ${JSON.stringify(box)}`);
  const picture = name => canvas.screenshot({ path: path.join(evidence, `${device.name}-${name}.png`) });
  const tap = async (x, y) => {
    const at = [box.x + box.width * x, box.y + box.height * y];
    await (device.hasTouch ? page.touchscreen.tap(...at) : page.mouse.click(...at));
    await page.waitForTimeout(900);
  };
  const before = await picture('1-tutorial');
  await tap(0.5, 0.88); // DOG
  assert.ok(!before.equals(await picture('2-picked')), 'A tap reaches the game');
  await tap(0.28, 0.29); // the yellow spot
  await picture('3-placed');
  await tap(0.86, 0.06); // Skip
  await page.waitForTimeout(1500);
  await picture('4-levels');

  // Leaving and coming back: the save is in the browser, so no tutorial again.
  await page.reload();
  await page.getByRole('button', { name: 'Play now' }).click();
  const again = await (await page.locator('iframe').elementHandle()).contentFrame();
  await again.waitForURL(/pili-words-play/);
  await started(again);
  await page.waitForTimeout(5000);
  await again.locator('#canvas').screenshot({ path: path.join(evidence, `${device.name}-5-back.png`) });
  assert.deepEqual(errors, [], `${device.name}: browser errors`);
  await context.close();
  console.log(`PASS ${device.name}: loads on demand, fits, takes taps, comes back, no browser errors`);
}

(async () => {
  fs.mkdirSync(evidence, { recursive: true });
  const browser = await chromium.launch({
    executablePath: process.env.CHROME_PATH,
    headless: true,
    args: ['--enable-webgl', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--mute-audio'],
  });
  try {
    await Promise.all(devices.map(device => check(browser, device)));
    console.log(`Pictures: ${evidence}`);
  } finally {
    await browser.close();
  }
})().catch(error => { console.error(error); process.exitCode = 1; });

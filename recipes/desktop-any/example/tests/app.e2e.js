import { AxeBuilder } from '@axe-core/playwright';
import { _electron, expect, test } from '@playwright/test';

/** @type {import('@playwright/test').ElectronApplication} */
let app;
/** @type {import('@playwright/test').Page} */
let window;

test.beforeEach(async () => {
  // CI containers often run as root, where Chromium's own sandbox cannot start.
  const args = process.env.QA_NO_SANDBOX ? ['--no-sandbox', '.'] : ['.'];
  app = await _electron.launch({ args });
  window = await app.firstWindow();
});

test.afterEach(async () => {
  await app.close();
});

test('[P0] shows the discounted total', async () => {
  await window.getByLabel('Unit price in cents').fill('10005');
  await window.getByLabel('Quantity').fill('1');
  await window.getByRole('button', { name: 'Calculate' }).click();

  await expect(window.getByRole('status')).toHaveText('Total: 9004 cents');
});

test('[P1] explains a bad quantity', async () => {
  await window.getByLabel('Unit price in cents').fill('100');
  await window.getByLabel('Quantity').fill('0');
  await window.getByRole('button', { name: 'Calculate' }).click();

  await expect(window.getByRole('status')).toHaveText('Error: quantity must be 1 to 999');
});

test('[P1] the window cannot reach Node.js', async () => {
  expect(await window.evaluate(() => typeof globalThis.require)).toBe('undefined');
  expect(await window.evaluate(() => typeof globalThis.process)).toBe('undefined');
});

test('has no automatically detectable accessibility problems', async () => {
  // Electron has no second browser context, which axe needs unless legacy mode is on.
  const result = await new AxeBuilder({ page: window }).setLegacyMode(true).analyze();

  expect(result.violations).toEqual([]);
});

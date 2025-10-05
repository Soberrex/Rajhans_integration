import { test, expect } from '@playwright/test';

test('EMI History page loads and fetches EMI data', async ({ page }) => {
  // Intercept API requests to assert they succeed
  const apiEmi = page.waitForResponse((resp) => resp.url().includes('/api/emihistory') && resp.status() === 200);
  const apiLoans = page.waitForResponse((resp) => resp.url().includes('/api/loan-accounts') && resp.status() === 200);

  // Navigate to the EMI History route
  await page.goto('/reports/emihistory');

  // Wait for API responses
  const [emiResp, loansResp] = await Promise.all([apiEmi, apiLoans]);

  const emiJson = await emiResp.json();
  const loansJson = await loansResp.json();

  // Basic sanity checks
  expect(Array.isArray(emiJson)).toBeTruthy();
  expect(Array.isArray(loansJson)).toBeTruthy();

  // The page should render the EMI list container (if present)
  const heading = await page.locator('h2', { hasText: /EMI History|Paid EMI History/i }).first();
  expect(await heading.count()).toBeGreaterThan(0);

  // If data exists, verify that at least one row is visible
  if (emiJson.length > 0) {
    const row = page.locator('table tbody tr').first();
    await expect(row).toBeVisible();
  }
});

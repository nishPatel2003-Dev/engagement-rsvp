import { expect, test } from '@playwright/test'

test('guest placeholder switches to Gujarati, persists and fits 360px', async ({ page }) => {
  await page.goto('/')
  const title = page.getByRole('heading', { level: 1 })
  const english = await title.textContent()

  await page.getByRole('button', { name: 'ગુજ' }).click()
  await expect(title).not.toHaveText(english ?? '')
  const gujarati = await title.textContent()

  await page.reload()
  await expect(title).toHaveText(gujarati ?? '')
  await expect(page.locator('html')).toHaveAttribute('lang', 'gu')

  const scrollWidth = await page.evaluate(() => document.documentElement.scrollWidth)
  expect(scrollWidth).toBeLessThanOrEqual(360)
})

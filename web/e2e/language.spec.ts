import { expect, test } from '@playwright/test'
import en from '../content/en.json' with { type: 'json' }
import gu from '../content/gu.json' with { type: 'json' }

test('guest placeholder switches to Gujarati, persists and fits 360px', async ({ page }) => {
  await page.goto('/')
  const title = page.getByRole('heading', { level: 1 })
  await expect(title).toHaveText(en.guest.title)

  await page.getByRole('button', { name: 'ગુજ' }).click()
  await expect(title).toHaveText(gu.guest.title)

  await page.reload()
  await expect(title).toHaveText(gu.guest.title)
  await expect(page.locator('html')).toHaveAttribute('lang', 'gu')

  const scrollWidth = await page.evaluate(() => document.documentElement.scrollWidth)
  expect(scrollWidth).toBeLessThanOrEqual(360)
})

import { defineConfig } from '@playwright/test'

const PORT = 4317

export default defineConfig({
  testDir: 'e2e',
  forbidOnly: true,
  reporter: [['list'], ['json', { outputFile: 'reports/playwright.json' }]],
  projects: [{ name: 'phone', use: { viewport: { width: 360, height: 740 } } }],
  webServer: {
    command: `npm run build && npx vite preview --port ${PORT} --strictPort`,
    url: `http://localhost:${PORT}`,
    reuseExistingServer: false,
    timeout: 120_000,
  },
  use: { baseURL: `http://localhost:${PORT}` },
})

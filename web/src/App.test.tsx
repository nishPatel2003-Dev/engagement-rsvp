import { render, screen } from '@testing-library/react'
import { MemoryRouter } from 'react-router'
import { I18nextProvider } from 'react-i18next'
import { afterEach, describe, expect, it } from 'vitest'
import en from '../content/en.json'
import { AppRoutes } from './App'
import { initI18n } from './shared/i18n'

function renderAt(path: string) {
  return render(
    <MemoryRouter initialEntries={[path]}>
      <AppRoutes />
    </MemoryRouter>,
  )
}

describe('AppRoutes', () => {
  afterEach(() => {
    localStorage.clear()
  })

  it('renders guest area at /', async () => {
    renderAt('/')
    expect(await screen.findByTestId('guest-app')).toBeInTheDocument()
  })

  it('renders admin area at /admin/households', async () => {
    renderAt('/admin/households')
    expect(await screen.findByTestId('admin-app')).toBeInTheDocument()
  })

  it('renders admin area at bare /admin', async () => {
    renderAt('/admin')
    expect(await screen.findByTestId('admin-app')).toBeInTheDocument()
  })

  it('redirects unknown URLs to the guest area', async () => {
    renderAt('/rsvp')
    expect(await screen.findByTestId('guest-app')).toBeInTheDocument()
  })

  it('shows English admin title even when the guest chose Gujarati', async () => {
    localStorage.setItem('rsvp.lang', 'gu')
    const i18n = initI18n()
    render(
      <I18nextProvider i18n={i18n}>
        <MemoryRouter initialEntries={['/admin']}>
          <AppRoutes />
        </MemoryRouter>
      </I18nextProvider>,
    )
    expect(await screen.findByRole('heading', { level: 1 })).toHaveTextContent(en.admin.title)
    expect(i18n.language).toBe('gu')
    expect(document.documentElement.lang).toBe('en')
    expect(localStorage.getItem('rsvp.lang')).toBe('gu')
  })

  it('restores the page language when leaving admin', async () => {
    document.documentElement.lang = 'gu'
    const { unmount } = renderAt('/admin')
    await screen.findByTestId('admin-app')
    expect(document.documentElement.lang).toBe('en')
    unmount()
    expect(document.documentElement.lang).toBe('gu')
  })
})

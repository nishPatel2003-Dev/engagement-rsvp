import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { I18nextProvider, useTranslation } from 'react-i18next'
import { beforeEach, describe, expect, it } from 'vitest'
import en from '../../content/en.json'
import gu from '../../content/gu.json'
import { initI18n } from './i18n'
import { LanguageToggle } from './LanguageToggle'

function Title() {
  const { t } = useTranslation()
  return <h1>{t('guest.title')}</h1>
}

function setup() {
  const i18n = initI18n()
  render(
    <I18nextProvider i18n={i18n}>
      <LanguageToggle />
      <Title />
    </I18nextProvider>,
  )
  return i18n
}

describe('LanguageToggle', () => {
  beforeEach(() => {
    localStorage.clear()
    document.documentElement.lang = ''
  })

  it('switches text, storage and html lang to Gujarati', async () => {
    const i18n = setup()
    expect(screen.getByRole('heading')).toHaveTextContent(en.guest.title)
    await userEvent.click(screen.getByRole('button', { name: gu.lang.gu }))
    expect(screen.getByRole('heading')).toHaveTextContent(gu.guest.title)
    expect(localStorage.getItem('rsvp.lang')).toBe('gu')
    expect(document.documentElement.lang).toBe('gu')
    expect(i18n.language).toBe('gu')
    expect(screen.getByRole('button', { name: gu.lang.gu })).toHaveAttribute('aria-pressed', 'true')
    expect(screen.getByRole('button', { name: gu.lang.en })).toHaveAttribute('aria-pressed', 'false')
  })

  it('falls back to English for an unknown stored language', () => {
    localStorage.setItem('rsvp.lang', 'fr')
    const i18n = setup()
    expect(i18n.language).toBe('en')
    expect(document.documentElement.lang).toBe('en')
    expect(screen.getByRole('heading')).toHaveTextContent(en.guest.title)
  })

  it('restores a stored Gujarati choice', () => {
    localStorage.setItem('rsvp.lang', 'gu')
    setup()
    expect(screen.getByRole('heading')).toHaveTextContent(gu.guest.title)
  })
})

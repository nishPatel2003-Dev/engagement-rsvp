import { useTranslation } from 'react-i18next'
import { LanguageToggle } from '../shared/LanguageToggle'

export default function GuestApp() {
  const { t } = useTranslation()
  return (
    <main data-testid="guest-app">
      <LanguageToggle />
      <h1>{t('guest.title')}</h1>
      <p>{t('guest.subtitle')}</p>
    </main>
  )
}

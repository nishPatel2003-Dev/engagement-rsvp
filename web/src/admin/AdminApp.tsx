import { useTranslation } from 'react-i18next'

// Admin is English-only (design system); a fixed `lng` leaves the guest's stored choice untouched.
export default function AdminApp() {
  const { t } = useTranslation(undefined, { lng: 'en' })
  return (
    <main data-testid="admin-app">
      <h1>{t('admin.title')}</h1>
    </main>
  )
}

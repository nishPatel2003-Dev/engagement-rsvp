import { useTranslation } from 'react-i18next'

export default function AdminApp() {
  const { t } = useTranslation()
  return (
    <main data-testid="admin-app">
      <h1>{t('admin.title')}</h1>
    </main>
  )
}

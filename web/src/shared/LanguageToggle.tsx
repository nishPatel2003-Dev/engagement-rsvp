import { useTranslation } from 'react-i18next'
import { LANGUAGES } from './i18n'

export function LanguageToggle() {
  const { t, i18n } = useTranslation()
  return (
    <div role="group" aria-label={t('lang.label')}>
      {LANGUAGES.map((language) => (
        <button
          key={language}
          lang={language}
          type="button"
          aria-pressed={i18n.language === language}
          onClick={() => void i18n.changeLanguage(language)}
        >
          {t(`lang.${language}`)}
        </button>
      ))}
    </div>
  )
}

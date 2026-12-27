import { createInstance, type i18n } from 'i18next'
import { initReactI18next } from 'react-i18next'
import en from '../../content/en.json'
import gu from '../../content/gu.json'

export const LANGUAGES = ['en', 'gu'] as const
export type Language = (typeof LANGUAGES)[number]
export const LANGUAGE_STORAGE_KEY = 'rsvp.lang'

function isLanguage(value: string | null): value is Language {
  return LANGUAGES.some((language) => language === value)
}

function storedLanguage(): Language {
  try {
    const stored = localStorage.getItem(LANGUAGE_STORAGE_KEY)
    return isLanguage(stored) ? stored : 'en'
  } catch {
    return 'en'
  }
}

function storeLanguage(language: string): void {
  try {
    localStorage.setItem(LANGUAGE_STORAGE_KEY, language)
  } catch {
    // Storage unavailable (private mode, quota): the choice just isn't remembered.
  }
}

export function initI18n(): i18n {
  const instance = createInstance().use(initReactI18next)
  void instance.init({
    resources: { en: { translation: en }, gu: { translation: gu } },
    lng: storedLanguage(),
    fallbackLng: 'en',
    supportedLngs: LANGUAGES,
    interpolation: { escapeValue: false },
    initAsync: false,
  })
  document.documentElement.lang = instance.language
  instance.on('languageChanged', (language) => {
    storeLanguage(language)
    document.documentElement.lang = language
  })
  return instance
}

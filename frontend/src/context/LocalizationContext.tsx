import { createContext, useCallback, useContext, useEffect, useMemo, useState } from 'react'
import type { ReactNode } from 'react'
import {
  CURRENCY_STORAGE_KEY,
  LANGUAGE_STORAGE_KEY,
  COUNTRY_STORAGE_KEY,
} from '../services/api'
import {
  DEFAULT_CURRENCY,
  DEFAULT_LANGUAGE,
  SUPPORTED_CURRENCIES,
  SUPPORTED_LANGUAGES,
  UI_TRANSLATIONS,
  formatMoney,
  currencyMeta,
} from '../i18n/localization'
import type { CurrencyMeta } from '../i18n/localization'

interface LocalizationContextValue {
  currency: string
  language: string
  country: string | null
  currencyInfo: CurrencyMeta
  currencies: typeof SUPPORTED_CURRENCIES
  languages: typeof SUPPORTED_LANGUAGES
  setCurrency: (code: string) => void
  setLanguage: (code: string) => void
  setCountry: (code: string | null) => void
  formatCurrency: (amount: number | string | null | undefined) => string
  t: (key: string) => string
}

const LocalizationContext = createContext<LocalizationContextValue | undefined>(undefined)

function readStored(key: string, fallback: string): string {
  if (typeof window === 'undefined') return fallback
  return window.localStorage.getItem(key) || fallback
}

export function LocalizationProvider({ children }: { children: ReactNode }) {
  const [currency, setCurrencyState] = useState(() => readStored(CURRENCY_STORAGE_KEY, DEFAULT_CURRENCY))
  const [language, setLanguageState] = useState(() => readStored(LANGUAGE_STORAGE_KEY, DEFAULT_LANGUAGE))
  const [country, setCountryState] = useState<string | null>(
    () => window.localStorage.getItem(COUNTRY_STORAGE_KEY),
  )

  useEffect(() => {
    document.documentElement.lang = language
  }, [language])

  // Currency/language are sent as request headers by the axios interceptor,
  // so changing them requires refetching data. A reload keeps every module in
  // sync without threading the locale through each query.
  const setCurrency = useCallback((code: string) => {
    if (!SUPPORTED_CURRENCIES[code] || code === currency) return
    window.localStorage.setItem(CURRENCY_STORAGE_KEY, code)
    setCurrencyState(code)
    window.location.reload()
  }, [currency])

  const setLanguage = useCallback((code: string) => {
    if (!SUPPORTED_LANGUAGES[code] || code === language) return
    window.localStorage.setItem(LANGUAGE_STORAGE_KEY, code)
    setLanguageState(code)
    window.location.reload()
  }, [language])

  const setCountry = useCallback((code: string | null) => {
    if (code) window.localStorage.setItem(COUNTRY_STORAGE_KEY, code)
    else window.localStorage.removeItem(COUNTRY_STORAGE_KEY)
    setCountryState(code)
  }, [])

  const formatCurrency = useCallback(
    (amount: number | string | null | undefined) => formatMoney(amount, currency),
    [currency],
  )

  const t = useCallback(
    (key: string) => {
      const catalog = UI_TRANSLATIONS[language] || {}
      return catalog[key] ?? UI_TRANSLATIONS[DEFAULT_LANGUAGE][key] ?? key
    },
    [language],
  )

  const value = useMemo<LocalizationContextValue>(
    () => ({
      currency,
      language,
      country,
      currencyInfo: currencyMeta(currency),
      currencies: SUPPORTED_CURRENCIES,
      languages: SUPPORTED_LANGUAGES,
      setCurrency,
      setLanguage,
      setCountry,
      formatCurrency,
      t,
    }),
    [currency, language, country, setCurrency, setLanguage, setCountry, formatCurrency, t],
  )

  return <LocalizationContext.Provider value={value}>{children}</LocalizationContext.Provider>
}

export function useLocalization(): LocalizationContextValue {
  const ctx = useContext(LocalizationContext)
  if (!ctx) {
    throw new Error('useLocalization must be used within a LocalizationProvider')
  }
  return ctx
}

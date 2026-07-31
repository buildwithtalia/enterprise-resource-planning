/**
 * Currency formatting and language selection for localisation.
 *
 * Currency is driven by the `currency`/`locale` fields the API returns per
 * record (derived from that record's country — see backend `locale_utils.py`).
 * UI language is chosen independently: it defaults to the browser's
 * language and can be overridden with the switcher in the header.
 */

export const SUPPORTED_LANGUAGES = [
  { code: 'en', label: 'English' },
  { code: 'es', label: 'Español' },
  { code: 'fr', label: 'Français' },
  { code: 'de', label: 'Deutsch' },
  { code: 'ja', label: '日本語' },
  { code: 'pt', label: 'Português' },
] as const

export type LanguageCode = (typeof SUPPORTED_LANGUAGES)[number]['code']

const DEFAULT_LANGUAGE: LanguageCode = 'en'

/** Map a browser language tag (e.g. "fr-CA") to a supported language, falling back to English. */
export function detectBrowserLanguage(): LanguageCode {
  const candidates = navigator.languages && navigator.languages.length ? navigator.languages : [navigator.language]
  for (const tag of candidates) {
    const base = tag.split('-')[0].toLowerCase()
    if (SUPPORTED_LANGUAGES.some((l) => l.code === base)) {
      return base as LanguageCode
    }
  }
  return DEFAULT_LANGUAGE
}

/**
 * Format a monetary amount using the currency/locale of the record it came
 * from. Defaults to USD/en-US so existing callers keep working unchanged.
 */
export function formatCurrency(amount: number | null | undefined, currency = 'USD', locale = 'en-US'): string {
  const value = amount ?? 0
  try {
    return new Intl.NumberFormat(locale, { style: 'currency', currency }).format(value)
  } catch {
    return new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD' }).format(value)
  }
}

/** Convenience overload: format using the locale fields attached to an API record. */
export function formatRecordCurrency(amount: number | null | undefined, record?: { currency?: string; locale?: string } | null): string {
  return formatCurrency(amount, record?.currency || 'USD', record?.locale || 'en-US')
}

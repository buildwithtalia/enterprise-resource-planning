/**
 * Location-based localisation helpers.
 *
 * Mirrors the currency/language mapping used by the backend
 * (src/locale_utils.py) so the UI can format amounts consistently even
 * when a record predates the `currency`/`language` fields the API now
 * returns (e.g. cached data, or a downstream service that hasn't rolled
 * the fields out yet).
 */

export const DEFAULT_LANGUAGE = 'en-US'
export const DEFAULT_CURRENCY = 'USD'

const LOCATION_LOCALES: Array<[needle: string, language: string, currency: string]> = [
  ['tokyo', 'ja-JP', 'JPY'],
  ['osaka', 'ja-JP', 'JPY'],
  ['japan', 'ja-JP', 'JPY'],
  ['berlin', 'de-DE', 'EUR'],
  ['munich', 'de-DE', 'EUR'],
  ['germany', 'de-DE', 'EUR'],
  ['paris', 'fr-FR', 'EUR'],
  ['france', 'fr-FR', 'EUR'],
  ['madrid', 'es-ES', 'EUR'],
  ['spain', 'es-ES', 'EUR'],
  ['dublin', 'en-IE', 'EUR'],
  ['ireland', 'en-IE', 'EUR'],
  ['london', 'en-GB', 'GBP'],
  ['manchester', 'en-GB', 'GBP'],
  ['united kingdom', 'en-GB', 'GBP'],
  ['uk', 'en-GB', 'GBP'],
  ['toronto', 'en-CA', 'CAD'],
  ['vancouver', 'en-CA', 'CAD'],
  ['canada', 'en-CA', 'CAD'],
  ['sydney', 'en-AU', 'AUD'],
  ['melbourne', 'en-AU', 'AUD'],
  ['australia', 'en-AU', 'AUD'],
  ['bangalore', 'en-IN', 'INR'],
  ['bengaluru', 'en-IN', 'INR'],
  ['mumbai', 'en-IN', 'INR'],
  ['delhi', 'en-IN', 'INR'],
  ['india', 'en-IN', 'INR'],
  ['sao paulo', 'pt-BR', 'BRL'],
  ['são paulo', 'pt-BR', 'BRL'],
  ['brazil', 'pt-BR', 'BRL'],
  ['singapore', 'en-SG', 'SGD'],
  ['shanghai', 'zh-CN', 'CNY'],
  ['beijing', 'zh-CN', 'CNY'],
  ['shenzhen', 'zh-CN', 'CNY'],
  ['china', 'zh-CN', 'CNY'],
  ['mexico', 'es-MX', 'MXN'],
]

export interface Locale {
  language: string
  currency: string
}

/** Resolve {language, currency} for a free-text location/address string. */
export function resolveLocale(location?: string | null): Locale {
  if (location) {
    const text = location.toLowerCase()
    for (const [needle, language, currency] of LOCATION_LOCALES) {
      if (text.includes(needle)) return { language, currency }
    }
  }
  return { language: DEFAULT_LANGUAGE, currency: DEFAULT_CURRENCY }
}

/**
 * Format a numeric amount as currency, preferring the language/currency the
 * record itself carries (from the API) and falling back to resolving them
 * from a location string, then to USD/en-US.
 */
export function formatCurrency(
  amount: number | null | undefined,
  currency?: string | null,
  language?: string | null
): string {
  const value = typeof amount === 'number' && !Number.isNaN(amount) ? amount : 0
  try {
    return new Intl.NumberFormat(language || DEFAULT_LANGUAGE, {
      style: 'currency',
      currency: currency || DEFAULT_CURRENCY,
    }).format(value)
  } catch {
    return new Intl.NumberFormat(DEFAULT_LANGUAGE, { style: 'currency', currency: DEFAULT_CURRENCY }).format(value)
  }
}

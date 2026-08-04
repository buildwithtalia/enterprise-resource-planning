/** Locale metadata returned alongside money-bearing API resources. */
export interface Locale {
  countryCode: string
  locale: string
  language: string
  currency: string
  currencySymbol: string
}

/**
 * Format an amount using the currency/locale the API resolved for the
 * underlying record's location. Falls back to USD when no locale is
 * present (e.g. older cached responses).
 */
export function formatCurrency(amount: number, locale?: Locale | null): string {
  const value = Number.isFinite(amount) ? amount : 0
  try {
    return new Intl.NumberFormat(locale?.locale ?? 'en-US', {
      style: 'currency',
      currency: locale?.currency ?? 'USD',
    }).format(value)
  } catch {
    return `${locale?.currencySymbol ?? '$'}${value.toLocaleString()}`
  }
}

// Shared localisation config for the ERP frontend.
//
// Currency metadata mirrors the backend (`src/localization.py`). Monetary
// amounts returned by the API are already converted into the active currency
// (the backend reads the `X-Currency` header), so the frontend only needs to
// format them with the correct symbol and decimal precision.

export interface CurrencyMeta {
  code: string
  name: string
  symbol: string
  decimals: number
  // BCP 47 locale used for Intl number grouping.
  locale: string
}

export interface LanguageMeta {
  code: string
  name: string
  nativeName: string
}

export const SUPPORTED_CURRENCIES: Record<string, CurrencyMeta> = {
  USD: { code: 'USD', name: 'US Dollar', symbol: '$', decimals: 2, locale: 'en-US' },
  EUR: { code: 'EUR', name: 'Euro', symbol: '€', decimals: 2, locale: 'de-DE' },
  GBP: { code: 'GBP', name: 'British Pound', symbol: '£', decimals: 2, locale: 'en-GB' },
  JPY: { code: 'JPY', name: 'Japanese Yen', symbol: '¥', decimals: 0, locale: 'ja-JP' },
  CAD: { code: 'CAD', name: 'Canadian Dollar', symbol: 'CA$', decimals: 2, locale: 'en-CA' },
  AUD: { code: 'AUD', name: 'Australian Dollar', symbol: 'A$', decimals: 2, locale: 'en-AU' },
  INR: { code: 'INR', name: 'Indian Rupee', symbol: '₹', decimals: 2, locale: 'en-IN' },
  CNY: { code: 'CNY', name: 'Chinese Yuan', symbol: 'CN¥', decimals: 2, locale: 'zh-CN' },
  BRL: { code: 'BRL', name: 'Brazilian Real', symbol: 'R$', decimals: 2, locale: 'pt-BR' },
  MXN: { code: 'MXN', name: 'Mexican Peso', symbol: 'MX$', decimals: 2, locale: 'es-MX' },
  CHF: { code: 'CHF', name: 'Swiss Franc', symbol: 'CHF', decimals: 2, locale: 'de-CH' },
  SGD: { code: 'SGD', name: 'Singapore Dollar', symbol: 'S$', decimals: 2, locale: 'en-SG' },
  ZAR: { code: 'ZAR', name: 'South African Rand', symbol: 'R', decimals: 2, locale: 'en-ZA' },
  AED: { code: 'AED', name: 'UAE Dirham', symbol: 'د.إ', decimals: 2, locale: 'ar-AE' },
}

export const SUPPORTED_LANGUAGES: Record<string, LanguageMeta> = {
  en: { code: 'en', name: 'English', nativeName: 'English' },
  es: { code: 'es', name: 'Spanish', nativeName: 'Español' },
  fr: { code: 'fr', name: 'French', nativeName: 'Français' },
  de: { code: 'de', name: 'German', nativeName: 'Deutsch' },
  ja: { code: 'ja', name: 'Japanese', nativeName: '日本語' },
  zh: { code: 'zh', name: 'Chinese', nativeName: '中文' },
  pt: { code: 'pt', name: 'Portuguese', nativeName: 'Português' },
  hi: { code: 'hi', name: 'Hindi', nativeName: 'हिन्दी' },
  ar: { code: 'ar', name: 'Arabic', nativeName: 'العربية' },
}

export const DEFAULT_CURRENCY = 'USD'
export const DEFAULT_LANGUAGE = 'en'

// UI string catalog. Missing keys/languages fall back to English then the key.
export const UI_TRANSLATIONS: Record<string, Record<string, string>> = {
  en: {
    dashboard: 'Dashboard',
    language: 'Language',
    currency: 'Currency',
    totalInvoiced: 'Total Invoiced',
    totalOutstanding: 'Total Outstanding',
    active: 'Active',
    inactive: 'Inactive',
    pending: 'Pending',
    paid: 'Paid',
    draft: 'Draft',
    cancelled: 'Cancelled',
    shipped: 'Shipped',
    delivered: 'Delivered',
  },
  es: {
    dashboard: 'Panel',
    language: 'Idioma',
    currency: 'Moneda',
    totalInvoiced: 'Total Facturado',
    totalOutstanding: 'Total Pendiente',
    active: 'Activo',
    inactive: 'Inactivo',
    pending: 'Pendiente',
    paid: 'Pagado',
    draft: 'Borrador',
    cancelled: 'Cancelado',
    shipped: 'Enviado',
    delivered: 'Entregado',
  },
  fr: {
    dashboard: 'Tableau de bord',
    language: 'Langue',
    currency: 'Devise',
    totalInvoiced: 'Total facturé',
    totalOutstanding: 'Total dû',
    active: 'Actif',
    inactive: 'Inactif',
    pending: 'En attente',
    paid: 'Payé',
    draft: 'Brouillon',
    cancelled: 'Annulé',
    shipped: 'Expédié',
    delivered: 'Livré',
  },
  de: {
    dashboard: 'Übersicht',
    language: 'Sprache',
    currency: 'Währung',
    totalInvoiced: 'Gesamt fakturiert',
    totalOutstanding: 'Gesamt offen',
    active: 'Aktiv',
    inactive: 'Inaktiv',
    pending: 'Ausstehend',
    paid: 'Bezahlt',
    draft: 'Entwurf',
    cancelled: 'Storniert',
    shipped: 'Versandt',
    delivered: 'Geliefert',
  },
}

export function currencyMeta(code: string): CurrencyMeta {
  return SUPPORTED_CURRENCIES[code] || SUPPORTED_CURRENCIES[DEFAULT_CURRENCY]
}

// Format an amount (already expressed in `code`) as a display string.
export function formatMoney(amount: number | string | null | undefined, code: string): string {
  const meta = currencyMeta(code)
  const value = Number(amount ?? 0)
  try {
    return new Intl.NumberFormat(meta.locale, {
      style: 'currency',
      currency: meta.code,
      minimumFractionDigits: meta.decimals,
      maximumFractionDigits: meta.decimals,
    }).format(value)
  } catch {
    // Fallback for environments without full Intl currency data.
    return `${meta.symbol}${value.toLocaleString(undefined, {
      minimumFractionDigits: meta.decimals,
      maximumFractionDigits: meta.decimals,
    })}`
  }
}

"""Location-based locale resolution: currency and language by country.

Maps an ISO 3166-1 alpha-2 country code to the currency and language
conventionally used there, so records surface local currency/language
instead of a hardcoded USD/English. Unknown or missing codes fall back to
the US locale used by all pre-existing data.
"""
from __future__ import annotations

DEFAULT_COUNTRY = "US"

_LOCALES = {
    "US": {"currency": "USD", "currencySymbol": "$", "language": "en", "locale": "en-US"},
    "GB": {"currency": "GBP", "currencySymbol": "£", "language": "en", "locale": "en-GB"},
    "CA": {"currency": "CAD", "currencySymbol": "$", "language": "en", "locale": "en-CA"},
    "DE": {"currency": "EUR", "currencySymbol": "€", "language": "de", "locale": "de-DE"},
    "FR": {"currency": "EUR", "currencySymbol": "€", "language": "fr", "locale": "fr-FR"},
    "ES": {"currency": "EUR", "currencySymbol": "€", "language": "es", "locale": "es-ES"},
    "IT": {"currency": "EUR", "currencySymbol": "€", "language": "it", "locale": "it-IT"},
    "JP": {"currency": "JPY", "currencySymbol": "¥", "language": "ja", "locale": "ja-JP"},
    "CN": {"currency": "CNY", "currencySymbol": "¥", "language": "zh", "locale": "zh-CN"},
    "IN": {"currency": "INR", "currencySymbol": "₹", "language": "hi", "locale": "hi-IN"},
    "AU": {"currency": "AUD", "currencySymbol": "$", "language": "en", "locale": "en-AU"},
    "BR": {"currency": "BRL", "currencySymbol": "R$", "language": "pt", "locale": "pt-BR"},
    "MX": {"currency": "MXN", "currencySymbol": "$", "language": "es", "locale": "es-MX"},
}


def resolve_locale(country_code: str | None) -> dict:
    """Return {country, currency, currencySymbol, language, locale} for a country code.

    Falls back to DEFAULT_COUNTRY when country_code is missing or unrecognized.
    """
    code = (country_code or "").strip().upper() or DEFAULT_COUNTRY
    if code not in _LOCALES:
        code = DEFAULT_COUNTRY
    return {"country": code, **_LOCALES[code]}

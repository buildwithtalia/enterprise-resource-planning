"""Resolve currency and language metadata from a location.

Maps a free-text location/address string (or an explicit ISO 3166-1
country code) to the language and currency an ERP module should use
when presenting data for that location, without pulling in a full
i18n framework.
"""
from __future__ import annotations

DEFAULT_COUNTRY = "US"
DEFAULT_LOCALE = "en-US"
DEFAULT_LANGUAGE = "en"
DEFAULT_CURRENCY = "USD"

# ISO 3166-1 alpha-2 -> (BCP-47 locale, language, ISO 4217 currency)
LOCATION_MAP = {
    "US": ("en-US", "en", "USD"),
    "GB": ("en-GB", "en", "GBP"),
    "CA": ("en-CA", "en", "CAD"),
    "MX": ("es-MX", "es", "MXN"),
    "DE": ("de-DE", "de", "EUR"),
    "FR": ("fr-FR", "fr", "EUR"),
    "ES": ("es-ES", "es", "EUR"),
    "IT": ("it-IT", "it", "EUR"),
    "NL": ("nl-NL", "nl", "EUR"),
    "IE": ("en-IE", "en", "EUR"),
    "PT": ("pt-PT", "pt", "EUR"),
    "JP": ("ja-JP", "ja", "JPY"),
    "CN": ("zh-CN", "zh", "CNY"),
    "IN": ("en-IN", "en", "INR"),
    "AU": ("en-AU", "en", "AUD"),
    "NZ": ("en-NZ", "en", "NZD"),
    "BR": ("pt-BR", "pt", "BRL"),
    "SG": ("en-SG", "en", "SGD"),
    "AE": ("ar-AE", "ar", "AED"),
    "ZA": ("en-ZA", "en", "ZAR"),
    "KR": ("ko-KR", "ko", "KRW"),
    "CH": ("de-CH", "de", "CHF"),
    "SE": ("sv-SE", "sv", "SEK"),
}

CURRENCY_SYMBOLS = {
    "USD": "$", "GBP": "£", "EUR": "€", "CAD": "$", "MXN": "$",
    "JPY": "¥", "CNY": "¥", "INR": "₹", "AUD": "$", "NZD": "$",
    "BRL": "R$", "SGD": "$", "AED": "د.إ", "ZAR": "R", "KRW": "₩",
    "CHF": "CHF", "SEK": "kr",
}

# Country names/aliases that show up in free-text location/address fields.
_COUNTRY_ALIASES = {
    "USA": "US", "UNITED STATES": "US", "U.S.": "US", "U.S.A.": "US",
    "UK": "GB", "UNITED KINGDOM": "GB", "GREAT BRITAIN": "GB", "ENGLAND": "GB",
    "MEXICO": "MX", "GERMANY": "DE", "FRANCE": "FR", "SPAIN": "ES", "ITALY": "IT",
    "NETHERLANDS": "NL", "IRELAND": "IE", "PORTUGAL": "PT", "JAPAN": "JP",
    "CHINA": "CN", "INDIA": "IN", "AUSTRALIA": "AU", "NEW ZEALAND": "NZ",
    "BRAZIL": "BR", "SINGAPORE": "SG", "UAE": "AE", "SOUTH AFRICA": "ZA",
    "SOUTH KOREA": "KR", "KOREA": "KR", "SWITZERLAND": "CH", "SWEDEN": "SE",
    "CANADA": "CA",
}


def _country_from_text(text: str | None) -> str | None:
    """Best-effort extraction of an ISO country code from free text."""
    if not text:
        return None
    normalised = text.upper().replace(",", " ")
    for alias, code in _COUNTRY_ALIASES.items():
        if alias in normalised:
            return code
    for token in reversed(normalised.split()):
        if token in LOCATION_MAP:
            return token
    return None


def resolve_locale(location: str | None = None, country_code: str | None = None) -> dict:
    """Resolve locale metadata for a location string and/or explicit country code."""
    code = (country_code or _country_from_text(location) or DEFAULT_COUNTRY).upper()
    if code not in LOCATION_MAP:
        code = DEFAULT_COUNTRY
    locale, language, currency = LOCATION_MAP[code]
    return {
        "countryCode": code,
        "locale": locale,
        "language": language,
        "currency": currency,
        "currencySymbol": CURRENCY_SYMBOLS.get(currency, currency),
    }

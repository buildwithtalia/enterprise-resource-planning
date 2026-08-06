"""Location-based localisation: resolves currency and language from a
free-text location string (department office, customer/vendor address,
shipment origin, etc.).

Shared by every module's serializers so the same "location -> locale"
mapping is used consistently across the monolith.
"""
from __future__ import annotations

# Matched by case-insensitive substring against the location/address text.
# Ordered so city-level entries are checked before their country to keep
# the most specific language tag (e.g. "sao paulo" before "brazil").
_LOCATION_LOCALES: list[tuple[str, str, str]] = [
    ("tokyo", "ja-JP", "JPY"),
    ("osaka", "ja-JP", "JPY"),
    ("japan", "ja-JP", "JPY"),
    ("berlin", "de-DE", "EUR"),
    ("munich", "de-DE", "EUR"),
    ("germany", "de-DE", "EUR"),
    ("paris", "fr-FR", "EUR"),
    ("france", "fr-FR", "EUR"),
    ("madrid", "es-ES", "EUR"),
    ("spain", "es-ES", "EUR"),
    ("dublin", "en-IE", "EUR"),
    ("ireland", "en-IE", "EUR"),
    ("london", "en-GB", "GBP"),
    ("manchester", "en-GB", "GBP"),
    ("united kingdom", "en-GB", "GBP"),
    ("uk", "en-GB", "GBP"),
    ("toronto", "en-CA", "CAD"),
    ("vancouver", "en-CA", "CAD"),
    ("canada", "en-CA", "CAD"),
    ("sydney", "en-AU", "AUD"),
    ("melbourne", "en-AU", "AUD"),
    ("australia", "en-AU", "AUD"),
    ("bangalore", "en-IN", "INR"),
    ("bengaluru", "en-IN", "INR"),
    ("mumbai", "en-IN", "INR"),
    ("delhi", "en-IN", "INR"),
    ("india", "en-IN", "INR"),
    ("sao paulo", "pt-BR", "BRL"),
    ("são paulo", "pt-BR", "BRL"),
    ("brazil", "pt-BR", "BRL"),
    ("singapore", "en-SG", "SGD"),
    ("shanghai", "zh-CN", "CNY"),
    ("beijing", "zh-CN", "CNY"),
    ("shenzhen", "zh-CN", "CNY"),
    ("china", "zh-CN", "CNY"),
    ("mexico", "es-MX", "MXN"),
]

DEFAULT_LANGUAGE = "en-US"
DEFAULT_CURRENCY = "USD"

CURRENCY_SYMBOLS = {
    "USD": "$", "GBP": "\u00a3", "EUR": "\u20ac", "JPY": "\u00a5",
    "CAD": "CA$", "AUD": "A$", "INR": "\u20b9", "BRL": "R$",
    "SGD": "S$", "CNY": "\u00a5", "MXN": "MX$",
}


def get_locale_for_location(location: str | None) -> dict:
    """Resolve {"language", "currency"} for a free-text location/address.

    Falls back to en-US/USD when the location is missing or unrecognised.
    """
    if location:
        text = location.lower()
        for needle, language, currency in _LOCATION_LOCALES:
            if needle in text:
                return {"language": language, "currency": currency}
    return {"language": DEFAULT_LANGUAGE, "currency": DEFAULT_CURRENCY}


def format_currency(amount, currency: str = DEFAULT_CURRENCY) -> str:
    """Format a numeric amount using the given currency's symbol.

    e.g. format_currency(1234.5, "EUR") -> "\u20ac1,234.50"
    """
    try:
        value = float(amount) if amount is not None else 0.0
    except (TypeError, ValueError):
        value = 0.0
    symbol = CURRENCY_SYMBOLS.get(currency, f"{currency} ")
    return f"{symbol}{value:,.2f}"

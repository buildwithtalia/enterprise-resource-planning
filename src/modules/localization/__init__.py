"""Localization module.

Resolves a {country, currency, language, locale} tuple from the free-text
location/address strings the ERP already stores (department.location,
customer/vendor.address) — no new columns required. Every module that
serializes a location- or money-bearing entity attaches the result under a
`locale` key so downstream consumers can format amounts and copy correctly.
"""

DEFAULT_LOCALE = {"country": "US", "currency": "USD", "language": "en", "locale": "en-US"}

_LOCATION_LOCALE_MAP = {
    "nyc": {"country": "US", "currency": "USD", "language": "en", "locale": "en-US"},
    "new york": {"country": "US", "currency": "USD", "language": "en", "locale": "en-US"},
    "chicago": {"country": "US", "currency": "USD", "language": "en", "locale": "en-US"},
    "san francisco": {"country": "US", "currency": "USD", "language": "en", "locale": "en-US"},
    "remote": dict(DEFAULT_LOCALE),
    "london": {"country": "GB", "currency": "GBP", "language": "en", "locale": "en-GB"},
    "united kingdom": {"country": "GB", "currency": "GBP", "language": "en", "locale": "en-GB"},
    "uk": {"country": "GB", "currency": "GBP", "language": "en", "locale": "en-GB"},
    "berlin": {"country": "DE", "currency": "EUR", "language": "de", "locale": "de-DE"},
    "germany": {"country": "DE", "currency": "EUR", "language": "de", "locale": "de-DE"},
    "paris": {"country": "FR", "currency": "EUR", "language": "fr", "locale": "fr-FR"},
    "france": {"country": "FR", "currency": "EUR", "language": "fr", "locale": "fr-FR"},
    "madrid": {"country": "ES", "currency": "EUR", "language": "es", "locale": "es-ES"},
    "spain": {"country": "ES", "currency": "EUR", "language": "es", "locale": "es-ES"},
    "tokyo": {"country": "JP", "currency": "JPY", "language": "ja", "locale": "ja-JP"},
    "japan": {"country": "JP", "currency": "JPY", "language": "ja", "locale": "ja-JP"},
    "toronto": {"country": "CA", "currency": "CAD", "language": "en", "locale": "en-CA"},
    "canada": {"country": "CA", "currency": "CAD", "language": "en", "locale": "en-CA"},
    "sydney": {"country": "AU", "currency": "AUD", "language": "en", "locale": "en-AU"},
    "australia": {"country": "AU", "currency": "AUD", "language": "en", "locale": "en-AU"},
    "singapore": {"country": "SG", "currency": "SGD", "language": "en", "locale": "en-SG"},
    "mumbai": {"country": "IN", "currency": "INR", "language": "hi", "locale": "hi-IN"},
    "bangalore": {"country": "IN", "currency": "INR", "language": "hi", "locale": "hi-IN"},
    "india": {"country": "IN", "currency": "INR", "language": "hi", "locale": "hi-IN"},
    "sao paulo": {"country": "BR", "currency": "BRL", "language": "pt", "locale": "pt-BR"},
    "brazil": {"country": "BR", "currency": "BRL", "language": "pt", "locale": "pt-BR"},
    "mexico city": {"country": "MX", "currency": "MXN", "language": "es", "locale": "es-MX"},
    "mexico": {"country": "MX", "currency": "MXN", "language": "es", "locale": "es-MX"},
}


def resolve_locale(location_hint):
    """Resolve {country, currency, language, locale} for a free-text location/address.

    Falls back to DEFAULT_LOCALE when the hint is empty or unrecognized.
    """
    if not location_hint:
        return dict(DEFAULT_LOCALE)
    hint = location_hint.lower()
    for keyword, locale in _LOCATION_LOCALE_MAP.items():
        if keyword in hint:
            return dict(locale)
    return dict(DEFAULT_LOCALE)


def list_supported_locales():
    """Unique, sorted list of locales known to the map (for discovery endpoints)."""
    seen = set()
    locales = []
    for locale in _LOCATION_LOCALE_MAP.values():
        if locale["locale"] not in seen:
            seen.add(locale["locale"])
            locales.append(locale)
    return sorted(locales, key=lambda entry: entry["locale"])

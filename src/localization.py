"""Localisation helpers — resolve currency and language from location.

Central place for mapping a location (ISO 3166-1 alpha-2 country code) to a
default currency and language, resolving a request/customer locale, and
formatting monetary amounts for display.

Kept dependency-free (stdlib only) so both the monolith and the extracted
microservices can reuse the same rules.
"""
from __future__ import annotations

# ISO 3166-1 alpha-2 country → default ISO 4217 currency code.
COUNTRY_CURRENCY: dict[str, str] = {
    "US": "USD", "CA": "CAD", "GB": "GBP", "IE": "EUR", "FR": "EUR",
    "DE": "EUR", "ES": "EUR", "IT": "EUR", "NL": "EUR", "PT": "EUR",
    "AT": "EUR", "BE": "EUR", "FI": "EUR", "GR": "EUR", "CH": "CHF",
    "SE": "SEK", "NO": "NOK", "DK": "DKK", "PL": "PLN", "CZ": "CZK",
    "JP": "JPY", "CN": "CNY", "IN": "INR", "AU": "AUD", "NZ": "NZD",
    "SG": "SGD", "HK": "HKD", "AE": "AED", "SA": "SAR", "ZA": "ZAR",
    "BR": "BRL", "MX": "MXN", "AR": "ARS", "CL": "CLP", "KR": "KRW",
}

# ISO 3166-1 alpha-2 country → default IETF BCP 47 language tag.
COUNTRY_LANGUAGE: dict[str, str] = {
    "US": "en-US", "CA": "en-CA", "GB": "en-GB", "IE": "en-IE", "AU": "en-AU",
    "NZ": "en-NZ", "SG": "en-SG", "HK": "en-HK", "ZA": "en-ZA", "IN": "en-IN",
    "FR": "fr-FR", "BE": "fr-BE", "CH": "de-CH", "DE": "de-DE", "AT": "de-AT",
    "ES": "es-ES", "MX": "es-MX", "AR": "es-AR", "CL": "es-CL",
    "IT": "it-IT", "NL": "nl-NL", "PT": "pt-PT", "BR": "pt-BR",
    "SE": "sv-SE", "NO": "nb-NO", "DK": "da-DK", "FI": "fi-FI",
    "PL": "pl-PL", "CZ": "cs-CZ", "GR": "el-GR",
    "JP": "ja-JP", "CN": "zh-CN", "KR": "ko-KR", "AE": "ar-AE", "SA": "ar-SA",
}

# Currency → (symbol, number of minor-unit decimals, symbol placement).
CURRENCY_FORMAT: dict[str, tuple[str, int, str]] = {
    "USD": ("$", 2, "prefix"), "CAD": ("$", 2, "prefix"), "AUD": ("$", 2, "prefix"),
    "NZD": ("$", 2, "prefix"), "SGD": ("$", 2, "prefix"), "HKD": ("$", 2, "prefix"),
    "MXN": ("$", 2, "prefix"), "ARS": ("$", 2, "prefix"), "CLP": ("$", 0, "prefix"),
    "GBP": ("\u00a3", 2, "prefix"), "EUR": ("\u20ac", 2, "prefix"),
    "CHF": ("CHF ", 2, "prefix"), "JPY": ("\u00a5", 0, "prefix"),
    "CNY": ("\u00a5", 2, "prefix"), "INR": ("\u20b9", 2, "prefix"),
    "KRW": ("\u20a9", 0, "prefix"), "BRL": ("R$", 2, "prefix"),
    "ZAR": ("R", 2, "prefix"), "AED": ("\u062f.\u0625 ", 2, "prefix"),
    "SAR": ("\ufdfc ", 2, "prefix"), "SEK": (" kr", 2, "suffix"),
    "NOK": (" kr", 2, "suffix"), "DKK": (" kr", 2, "suffix"),
    "PLN": (" z\u0142", 2, "suffix"), "CZK": (" K\u010d", 2, "suffix"),
}

DEFAULT_COUNTRY = "US"
DEFAULT_CURRENCY = "USD"
DEFAULT_LOCALE = "en-US"

SUPPORTED_CURRENCIES = sorted(set(COUNTRY_CURRENCY.values()) | {DEFAULT_CURRENCY})
SUPPORTED_LOCALES = sorted(set(COUNTRY_LANGUAGE.values()) | {DEFAULT_LOCALE})


def currency_for_country(country: str | None) -> str:
    """Return the default currency for an ISO country code."""
    if not country:
        return DEFAULT_CURRENCY
    return COUNTRY_CURRENCY.get(country.strip().upper(), DEFAULT_CURRENCY)


def language_for_country(country: str | None) -> str:
    """Return the default language tag for an ISO country code."""
    if not country:
        return DEFAULT_LOCALE
    return COUNTRY_LANGUAGE.get(country.strip().upper(), DEFAULT_LOCALE)


def _country_from_locale(locale: str | None) -> str | None:
    """Extract the region subtag (e.g. ``US`` from ``en-US``)."""
    if not locale:
        return None
    parts = locale.replace("_", "-").split("-")
    if len(parts) >= 2 and len(parts[-1]) == 2:
        return parts[-1].upper()
    return None


def parse_accept_language(header: str | None) -> str | None:
    """Return the highest-priority locale from an Accept-Language header."""
    if not header:
        return None
    best_tag, best_q = None, -1.0
    for part in header.split(","):
        token = part.strip()
        if not token:
            continue
        tag, _, params = token.partition(";")
        tag = tag.strip()
        if not tag or tag == "*":
            continue
        q = 1.0
        if params.strip().startswith("q="):
            try:
                q = float(params.strip()[2:])
            except ValueError:
                q = 1.0
        if q > best_q:
            best_tag, best_q = tag, q
    return best_tag


def normalize_locale(locale: str | None) -> str | None:
    """Normalise a locale tag to ``ll-CC`` form, or ``None`` if unusable."""
    if not locale:
        return None
    parts = locale.replace("_", "-").split("-")
    lang = parts[0].strip().lower()
    if not lang:
        return None
    if len(parts) >= 2 and len(parts[-1]) == 2:
        return f"{lang}-{parts[-1].upper()}"
    return lang


def resolve_locale(
    country: str | None = None,
    accept_language: str | None = None,
    explicit_locale: str | None = None,
) -> dict[str, str]:
    """Resolve locale, language and currency from available location signals.

    Precedence: explicit locale/param → Accept-Language header → country →
    application defaults. Currency follows the resolved country (derived from
    the locale's region subtag when a standalone country is not supplied).
    """
    locale = normalize_locale(explicit_locale) or normalize_locale(
        parse_accept_language(accept_language)
    )
    resolved_country = (country or "").strip().upper() or _country_from_locale(locale)

    if not locale:
        locale = language_for_country(resolved_country) if resolved_country else DEFAULT_LOCALE
    if not resolved_country:
        resolved_country = _country_from_locale(locale) or DEFAULT_COUNTRY

    return {
        "locale": locale,
        "language": locale.split("-")[0],
        "country": resolved_country,
        "currency": currency_for_country(resolved_country),
    }


def format_currency(amount, currency: str | None = None) -> str:
    """Format a numeric amount as a localised currency string."""
    code = (currency or DEFAULT_CURRENCY).upper()
    symbol, decimals, placement = CURRENCY_FORMAT.get(code, ("", 2, "prefix"))
    try:
        value = float(amount or 0)
    except (TypeError, ValueError):
        value = 0.0
    number = f"{value:,.{decimals}f}"
    if not symbol:
        return f"{number} {code}"
    return f"{symbol}{number}" if placement == "prefix" else f"{number}{symbol}"

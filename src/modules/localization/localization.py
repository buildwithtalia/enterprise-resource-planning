"""Localization core library for the ERP monolith.

Provides location-aware resolution of currency and language, plus helpers to
format monetary amounts and translate a small set of UI/domain strings.

The design mirrors the rest of the codebase: no external dependencies, plain
data tables, and pure functions that other modules and serializers can import
without side effects.

Resolution order used by :func:`resolve_locale`:

1. an explicit ``locale`` (e.g. ``en-US``, ``fr-FR``)
2. an explicit ``country`` (ISO 3166-1 alpha-2, e.g. ``US``, ``FR``)
3. an ``Accept-Language`` header value (first acceptable language)
4. the configured default locale
"""
from __future__ import annotations

from decimal import Decimal, ROUND_HALF_UP
from typing import Any, Dict, Iterable, List, Optional

# Default locale used whenever nothing else can be resolved.
DEFAULT_LOCALE = "en-US"

# --------------------------------------------------------------------------- #
# Currency metadata
# --------------------------------------------------------------------------- #
# `rate` is the amount of the currency per 1 USD (indicative, static rates used
# for demonstration — real deployments would source these from an FX service).
CURRENCIES: Dict[str, Dict[str, Any]] = {
    "USD": {"name": "US Dollar", "symbol": "$", "decimals": 2, "rate": 1.0, "symbolFirst": True},
    "EUR": {"name": "Euro", "symbol": "\u20ac", "decimals": 2, "rate": 0.92, "symbolFirst": False},
    "GBP": {"name": "British Pound", "symbol": "\u00a3", "decimals": 2, "rate": 0.79, "symbolFirst": True},
    "JPY": {"name": "Japanese Yen", "symbol": "\u00a5", "decimals": 0, "rate": 149.5, "symbolFirst": True},
    "CAD": {"name": "Canadian Dollar", "symbol": "CA$", "decimals": 2, "rate": 1.36, "symbolFirst": True},
    "AUD": {"name": "Australian Dollar", "symbol": "A$", "decimals": 2, "rate": 1.52, "symbolFirst": True},
    "INR": {"name": "Indian Rupee", "symbol": "\u20b9", "decimals": 2, "rate": 83.2, "symbolFirst": True},
    "BRL": {"name": "Brazilian Real", "symbol": "R$", "decimals": 2, "rate": 4.97, "symbolFirst": True},
    "CNY": {"name": "Chinese Yuan", "symbol": "\u00a5", "decimals": 2, "rate": 7.24, "symbolFirst": True},
    "MXN": {"name": "Mexican Peso", "symbol": "MX$", "decimals": 2, "rate": 17.1, "symbolFirst": True},
}

# --------------------------------------------------------------------------- #
# Language metadata
# --------------------------------------------------------------------------- #
LANGUAGES: Dict[str, Dict[str, str]] = {
    "en": {"name": "English", "nativeName": "English"},
    "fr": {"name": "French", "nativeName": "Fran\u00e7ais"},
    "de": {"name": "German", "nativeName": "Deutsch"},
    "es": {"name": "Spanish", "nativeName": "Espa\u00f1ol"},
    "pt": {"name": "Portuguese", "nativeName": "Portugu\u00eas"},
    "ja": {"name": "Japanese", "nativeName": "\u65e5\u672c\u8a9e"},
    "zh": {"name": "Chinese", "nativeName": "\u4e2d\u6587"},
    "hi": {"name": "Hindi", "nativeName": "\u0939\u093f\u0928\u094d\u0926\u0940"},
}

# --------------------------------------------------------------------------- #
# Locale table: maps a locale code to its country, language and currency.
# Keyed by locale so lookups are exact; a country index is derived below.
# --------------------------------------------------------------------------- #
LOCALES: Dict[str, Dict[str, str]] = {
    "en-US": {"country": "US", "language": "en", "currency": "USD", "name": "English (United States)"},
    "en-GB": {"country": "GB", "language": "en", "currency": "GBP", "name": "English (United Kingdom)"},
    "en-CA": {"country": "CA", "language": "en", "currency": "CAD", "name": "English (Canada)"},
    "en-AU": {"country": "AU", "language": "en", "currency": "AUD", "name": "English (Australia)"},
    "en-IN": {"country": "IN", "language": "en", "currency": "INR", "name": "English (India)"},
    "fr-FR": {"country": "FR", "language": "fr", "currency": "EUR", "name": "French (France)"},
    "fr-CA": {"country": "CA", "language": "fr", "currency": "CAD", "name": "French (Canada)"},
    "de-DE": {"country": "DE", "language": "de", "currency": "EUR", "name": "German (Germany)"},
    "es-ES": {"country": "ES", "language": "es", "currency": "EUR", "name": "Spanish (Spain)"},
    "es-MX": {"country": "MX", "language": "es", "currency": "MXN", "name": "Spanish (Mexico)"},
    "pt-BR": {"country": "BR", "language": "pt", "currency": "BRL", "name": "Portuguese (Brazil)"},
    "ja-JP": {"country": "JP", "language": "ja", "currency": "JPY", "name": "Japanese (Japan)"},
    "zh-CN": {"country": "CN", "language": "zh", "currency": "CNY", "name": "Chinese (China)"},
    "hi-IN": {"country": "IN", "language": "hi", "currency": "INR", "name": "Hindi (India)"},
}

# First matching locale for each country (used when only a country is known).
COUNTRY_DEFAULT_LOCALE: Dict[str, str] = {}
for _code, _info in LOCALES.items():
    COUNTRY_DEFAULT_LOCALE.setdefault(_info["country"], _code)

# --------------------------------------------------------------------------- #
# Translations for a small set of domain/UI strings, keyed by language.
# English is the fallback for any missing key or language.
# --------------------------------------------------------------------------- #
TRANSLATIONS: Dict[str, Dict[str, str]] = {
    "en": {
        "invoice": "Invoice",
        "customer": "Customer",
        "amount": "Amount",
        "total": "Total",
        "subtotal": "Subtotal",
        "tax": "Tax",
        "balance_due": "Balance Due",
        "paid": "Paid",
        "overdue": "Overdue",
    },
    "fr": {
        "invoice": "Facture",
        "customer": "Client",
        "amount": "Montant",
        "total": "Total",
        "subtotal": "Sous-total",
        "tax": "Taxe",
        "balance_due": "Solde d\u00fb",
        "paid": "Pay\u00e9",
        "overdue": "En retard",
    },
    "de": {
        "invoice": "Rechnung",
        "customer": "Kunde",
        "amount": "Betrag",
        "total": "Gesamt",
        "subtotal": "Zwischensumme",
        "tax": "Steuer",
        "balance_due": "F\u00e4lliger Betrag",
        "paid": "Bezahlt",
        "overdue": "\u00dcberf\u00e4llig",
    },
    "es": {
        "invoice": "Factura",
        "customer": "Cliente",
        "amount": "Importe",
        "total": "Total",
        "subtotal": "Subtotal",
        "tax": "Impuesto",
        "balance_due": "Saldo pendiente",
        "paid": "Pagado",
        "overdue": "Vencido",
    },
    "pt": {
        "invoice": "Fatura",
        "customer": "Cliente",
        "amount": "Valor",
        "total": "Total",
        "subtotal": "Subtotal",
        "tax": "Imposto",
        "balance_due": "Saldo devedor",
        "paid": "Pago",
        "overdue": "Vencido",
    },
    "ja": {
        "invoice": "\u8acb\u6c42\u66f8",
        "customer": "\u9867\u5ba2",
        "amount": "\u91d1\u984d",
        "total": "\u5408\u8a08",
        "subtotal": "\u5c0f\u8a08",
        "tax": "\u7a0e",
        "balance_due": "\u672a\u6255\u6b8b\u9ad8",
        "paid": "\u652f\u6255\u6e08\u307f",
        "overdue": "\u671f\u9650\u8d85\u904e",
    },
    "zh": {
        "invoice": "\u53d1\u7968",
        "customer": "\u5ba2\u6237",
        "amount": "\u91d1\u989d",
        "total": "\u603b\u8ba1",
        "subtotal": "\u5c0f\u8ba1",
        "tax": "\u7a0e",
        "balance_due": "\u5e94\u4ed8\u4f59\u989d",
        "paid": "\u5df2\u4ed8\u6b3e",
        "overdue": "\u903e\u671f",
    },
    "hi": {
        "invoice": "\u091a\u093e\u0932\u093e\u0928",
        "customer": "\u0917\u094d\u0930\u093e\u0939\u0915",
        "amount": "\u0930\u093e\u0936\u093f",
        "total": "\u0915\u0941\u0932",
        "subtotal": "\u0909\u092a\u092f\u094b\u0917",
        "tax": "\u0915\u0930",
        "balance_due": "\u092c\u0915\u093e\u092f\u093e \u0936\u0947\u0937",
        "paid": "\u092d\u0941\u0917\u0924\u093e\u0928 \u0915\u093f\u092f\u093e",
        "overdue": "\u0905\u0924\u093f\u0926\u0947\u092f",
    },
}


def is_supported_locale(locale: Optional[str]) -> bool:
    """Return True if ``locale`` is a known, supported locale code."""
    return bool(locale) and locale in LOCALES


def _normalize_locale(value: str) -> Optional[str]:
    """Normalize a raw locale-ish token to a supported locale code.

    Accepts values like ``en_US``, ``en-us`` or a bare language ``fr`` and maps
    them onto a supported locale when possible.
    """
    if not value:
        return None
    token = value.strip().replace("_", "-")
    if not token:
        return None
    parts = token.split("-")
    lang = parts[0].lower()
    if len(parts) >= 2:
        region = parts[1].upper()
        candidate = f"{lang}-{region}"
        if candidate in LOCALES:
            return candidate
    # Bare language: pick the first supported locale for that language.
    for code, info in LOCALES.items():
        if info["language"] == lang:
            return code
    return None


def _parse_accept_language(header: str) -> List[str]:
    """Parse an ``Accept-Language`` header into an ordered list of locales.

    Honors quality (``q=``) weighting; ignores malformed segments.
    """
    if not header:
        return []
    weighted = []
    for part in header.split(","):
        segment = part.strip()
        if not segment:
            continue
        lang, _, params = segment.partition(";")
        quality = 1.0
        if params.strip().startswith("q="):
            try:
                quality = float(params.strip()[2:])
            except ValueError:
                quality = 0.0
        lang = lang.strip()
        if lang and lang != "*":
            weighted.append((quality, lang))
    weighted.sort(key=lambda item: item[0], reverse=True)
    return [lang for _, lang in weighted]


def resolve_locale(
    locale: Optional[str] = None,
    country: Optional[str] = None,
    accept_language: Optional[str] = None,
    default: str = DEFAULT_LOCALE,
) -> str:
    """Resolve a supported locale from the available signals.

    See module docstring for the resolution order. Always returns a supported
    locale code (falling back to ``default``).
    """
    if locale:
        normalized = _normalize_locale(locale)
        if normalized:
            return normalized

    if country:
        code = country.strip().upper()
        if code in COUNTRY_DEFAULT_LOCALE:
            return COUNTRY_DEFAULT_LOCALE[code]

    if accept_language:
        for candidate in _parse_accept_language(accept_language):
            normalized = _normalize_locale(candidate)
            if normalized:
                return normalized

    return default if default in LOCALES else DEFAULT_LOCALE


def locale_info(locale: str) -> Dict[str, Any]:
    """Return the full descriptor (locale, country, language, currency) for a locale."""
    code = locale if locale in LOCALES else DEFAULT_LOCALE
    info = LOCALES[code]
    currency_code = info["currency"]
    language_code = info["language"]
    return {
        "locale": code,
        "name": info["name"],
        "country": info["country"],
        "language": {"code": language_code, **LANGUAGES.get(language_code, {})},
        "currency": {"code": currency_code, **CURRENCIES.get(currency_code, {})},
    }


def currency_for_locale(locale: str) -> str:
    """Return the ISO currency code associated with ``locale``."""
    return LOCALES.get(locale, LOCALES[DEFAULT_LOCALE])["currency"]


def language_for_locale(locale: str) -> str:
    """Return the language code associated with ``locale``."""
    return LOCALES.get(locale, LOCALES[DEFAULT_LOCALE])["language"]


def convert_amount(amount: float, to_currency: str, from_currency: str = "USD") -> float:
    """Convert ``amount`` from ``from_currency`` to ``to_currency``.

    Amounts are stored in USD across the ERP, so ``from_currency`` defaults to
    USD. Rounds to the target currency's precision.
    """
    if amount is None:
        amount = 0
    src = CURRENCIES.get(from_currency, CURRENCIES["USD"])
    dst = CURRENCIES.get(to_currency, CURRENCIES["USD"])
    usd_value = Decimal(str(amount)) / Decimal(str(src["rate"]))
    converted = usd_value * Decimal(str(dst["rate"]))
    quant = Decimal(1).scaleb(-dst["decimals"])
    return float(converted.quantize(quant, rounding=ROUND_HALF_UP))


def format_money(amount: float, currency: str) -> str:
    """Format ``amount`` as a display string for ``currency``.

    Example: ``format_money(1234.5, "USD") -> "$1,234.50"``.
    """
    meta = CURRENCIES.get(currency, CURRENCIES["USD"])
    decimals = meta["decimals"]
    quant = Decimal(1).scaleb(-decimals)
    value = Decimal(str(amount if amount is not None else 0)).quantize(
        quant, rounding=ROUND_HALF_UP
    )
    formatted = f"{value:,.{decimals}f}"
    symbol = meta["symbol"]
    if meta.get("symbolFirst", True):
        return f"{symbol}{formatted}"
    return f"{formatted}\u00a0{symbol}"


def localize_money(amount: float, locale: str, base_currency: str = "USD") -> Dict[str, Any]:
    """Build a localized money block for a base (USD) ``amount``.

    Returns the original amount, the converted amount in the locale currency,
    the currency code and a ready-to-render formatted string.
    """
    currency = currency_for_locale(locale)
    converted = convert_amount(amount, currency, from_currency=base_currency)
    return {
        "amount": float(amount) if amount is not None else 0.0,
        "currency": currency,
        "convertedAmount": converted,
        "formatted": format_money(converted, currency),
    }


def translate(key: str, locale: str) -> str:
    """Translate a domain string ``key`` for ``locale`` (falls back to English)."""
    language = language_for_locale(locale)
    table = TRANSLATIONS.get(language, TRANSLATIONS["en"])
    return table.get(key, TRANSLATIONS["en"].get(key, key))


def supported_locales() -> List[Dict[str, Any]]:
    """List every supported locale descriptor."""
    return [locale_info(code) for code in LOCALES]


def supported_currencies() -> List[Dict[str, Any]]:
    """List every supported currency descriptor."""
    return [{"code": code, **meta} for code, meta in CURRENCIES.items()]


def supported_languages() -> List[Dict[str, Any]]:
    """List every supported language descriptor."""
    return [{"code": code, **meta} for code, meta in LANGUAGES.items()]


def resolve_locale_from_request(request, default: str = DEFAULT_LOCALE) -> str:
    """Resolve a locale from a Flask request's query args and headers.

    Reads ``?locale=``, ``?country=`` and the ``Accept-Language`` header.
    Kept here so serializers and routes share one resolution path.
    """
    return resolve_locale(
        locale=request.args.get("locale"),
        country=request.args.get("country"),
        accept_language=request.headers.get("Accept-Language"),
        default=default,
    )

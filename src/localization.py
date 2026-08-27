"""Localisation engine for the ERP monolith.

Provides currency and language support driven by location. The module is
self-contained (no external services) so every ERP module can resolve a
locale, convert/format monetary amounts, and translate labels through a single
shared implementation — mirroring the app's "shared dependency" architecture.

Resolution precedence (highest first):
    1. Explicit currency / language chosen by the caller
       (``X-Currency`` / ``X-Language`` headers, or ``currency`` / ``lang``
       query params).
    2. Location supplied by the caller (``X-Country`` header or ``country``
       query param) mapped to its default currency and language.
    3. The ``Accept-Language`` header.
    4. The system defaults (USD / English).

All monetary amounts are stored and computed in the base currency (USD).
``convert_amount`` and ``format_currency`` project those base values into the
locale the caller asked for.
"""
from __future__ import annotations

import os
from decimal import Decimal, ROUND_HALF_UP
from typing import Any, Dict, Optional

# Amounts are always stored and computed in this base currency.
BASE_CURRENCY = "USD"
# Fallback locale when the caller provides no location/currency/language.
# Overridable per-environment via DEFAULT_CURRENCY / DEFAULT_LANGUAGE.
DEFAULT_CURRENCY = os.environ.get("DEFAULT_CURRENCY", "USD").upper()
DEFAULT_LANGUAGE = os.environ.get("DEFAULT_LANGUAGE", "en").lower()
DEFAULT_COUNTRY = os.environ.get("DEFAULT_COUNTRY", "US").upper()

# Supported currencies. ``rate`` is the value of 1 USD expressed in the
# currency (i.e. multiply a USD amount by ``rate`` to convert). Rates are
# indicative static reference values; wire a rates provider here to make them
# live without touching any caller.
SUPPORTED_CURRENCIES: Dict[str, Dict[str, Any]] = {
    "USD": {"name": "US Dollar", "symbol": "$", "decimals": 2, "rate": 1.0},
    "EUR": {"name": "Euro", "symbol": "€", "decimals": 2, "rate": 0.92},
    "GBP": {"name": "British Pound", "symbol": "£", "decimals": 2, "rate": 0.79},
    "JPY": {"name": "Japanese Yen", "symbol": "¥", "decimals": 0, "rate": 151.0},
    "CAD": {"name": "Canadian Dollar", "symbol": "CA$", "decimals": 2, "rate": 1.36},
    "AUD": {"name": "Australian Dollar", "symbol": "A$", "decimals": 2, "rate": 1.52},
    "INR": {"name": "Indian Rupee", "symbol": "₹", "decimals": 2, "rate": 83.2},
    "CNY": {"name": "Chinese Yuan", "symbol": "CN¥", "decimals": 2, "rate": 7.24},
    "BRL": {"name": "Brazilian Real", "symbol": "R$", "decimals": 2, "rate": 5.05},
    "MXN": {"name": "Mexican Peso", "symbol": "MX$", "decimals": 2, "rate": 17.1},
    "CHF": {"name": "Swiss Franc", "symbol": "CHF", "decimals": 2, "rate": 0.9},
    "SGD": {"name": "Singapore Dollar", "symbol": "S$", "decimals": 2, "rate": 1.35},
    "ZAR": {"name": "South African Rand", "symbol": "R", "decimals": 2, "rate": 18.7},
    "AED": {"name": "UAE Dirham", "symbol": "د.إ", "decimals": 2, "rate": 3.67},
}

# Supported display languages.
SUPPORTED_LANGUAGES: Dict[str, Dict[str, str]] = {
    "en": {"name": "English", "nativeName": "English"},
    "es": {"name": "Spanish", "nativeName": "Español"},
    "fr": {"name": "French", "nativeName": "Français"},
    "de": {"name": "German", "nativeName": "Deutsch"},
    "ja": {"name": "Japanese", "nativeName": "日本語"},
    "zh": {"name": "Chinese", "nativeName": "中文"},
    "pt": {"name": "Portuguese", "nativeName": "Português"},
    "hi": {"name": "Hindi", "nativeName": "हिन्दी"},
    "ar": {"name": "Arabic", "nativeName": "العربية"},
}

# Location -> default currency + language. Keyed by ISO 3166-1 alpha-2 code.
COUNTRY_LOCALES: Dict[str, Dict[str, str]] = {
    "US": {"name": "United States", "currency": "USD", "language": "en"},
    "CA": {"name": "Canada", "currency": "CAD", "language": "en"},
    "GB": {"name": "United Kingdom", "currency": "GBP", "language": "en"},
    "IE": {"name": "Ireland", "currency": "EUR", "language": "en"},
    "DE": {"name": "Germany", "currency": "EUR", "language": "de"},
    "AT": {"name": "Austria", "currency": "EUR", "language": "de"},
    "CH": {"name": "Switzerland", "currency": "CHF", "language": "de"},
    "FR": {"name": "France", "currency": "EUR", "language": "fr"},
    "ES": {"name": "Spain", "currency": "EUR", "language": "es"},
    "MX": {"name": "Mexico", "currency": "MXN", "language": "es"},
    "IT": {"name": "Italy", "currency": "EUR", "language": "en"},
    "PT": {"name": "Portugal", "currency": "EUR", "language": "pt"},
    "BR": {"name": "Brazil", "currency": "BRL", "language": "pt"},
    "JP": {"name": "Japan", "currency": "JPY", "language": "ja"},
    "CN": {"name": "China", "currency": "CNY", "language": "zh"},
    "IN": {"name": "India", "currency": "INR", "language": "hi"},
    "AU": {"name": "Australia", "currency": "AUD", "language": "en"},
    "SG": {"name": "Singapore", "currency": "SGD", "language": "en"},
    "ZA": {"name": "South Africa", "currency": "ZAR", "language": "en"},
    "AE": {"name": "United Arab Emirates", "currency": "AED", "language": "ar"},
}

# Translation catalog for commonly surfaced, machine-driven strings (record
# statuses and a handful of module labels). Falls back to the key itself when a
# translation is missing so callers never receive an empty string.
TRANSLATIONS: Dict[str, Dict[str, str]] = {
    "en": {
        "active": "Active", "inactive": "Inactive", "pending": "Pending",
        "approved": "Approved", "paid": "Paid", "unpaid": "Unpaid",
        "draft": "Draft", "sent": "Sent", "cancelled": "Cancelled",
        "shipped": "Shipped", "delivered": "Delivered", "in_transit": "In Transit",
        "overdue": "Overdue", "completed": "Completed", "processing": "Processing",
    },
    "es": {
        "active": "Activo", "inactive": "Inactivo", "pending": "Pendiente",
        "approved": "Aprobado", "paid": "Pagado", "unpaid": "No pagado",
        "draft": "Borrador", "sent": "Enviado", "cancelled": "Cancelado",
        "shipped": "Enviado", "delivered": "Entregado", "in_transit": "En tránsito",
        "overdue": "Vencido", "completed": "Completado", "processing": "Procesando",
    },
    "fr": {
        "active": "Actif", "inactive": "Inactif", "pending": "En attente",
        "approved": "Approuvé", "paid": "Payé", "unpaid": "Impayé",
        "draft": "Brouillon", "sent": "Envoyé", "cancelled": "Annulé",
        "shipped": "Expédié", "delivered": "Livré", "in_transit": "En transit",
        "overdue": "En retard", "completed": "Terminé", "processing": "En cours",
    },
    "de": {
        "active": "Aktiv", "inactive": "Inaktiv", "pending": "Ausstehend",
        "approved": "Genehmigt", "paid": "Bezahlt", "unpaid": "Unbezahlt",
        "draft": "Entwurf", "sent": "Gesendet", "cancelled": "Storniert",
        "shipped": "Versandt", "delivered": "Geliefert", "in_transit": "Unterwegs",
        "overdue": "Überfällig", "completed": "Abgeschlossen", "processing": "In Bearbeitung",
    },
    "ja": {
        "active": "有効", "inactive": "無効", "pending": "保留中",
        "approved": "承認済み", "paid": "支払済み", "unpaid": "未払い",
        "draft": "下書き", "sent": "送信済み", "cancelled": "キャンセル済み",
        "shipped": "発送済み", "delivered": "配達済み", "in_transit": "配送中",
        "overdue": "期限超過", "completed": "完了", "processing": "処理中",
    },
    "pt": {
        "active": "Ativo", "inactive": "Inativo", "pending": "Pendente",
        "approved": "Aprovado", "paid": "Pago", "unpaid": "Não pago",
        "draft": "Rascunho", "sent": "Enviado", "cancelled": "Cancelado",
        "shipped": "Enviado", "delivered": "Entregue", "in_transit": "Em trânsito",
        "overdue": "Atrasado", "completed": "Concluído", "processing": "Processando",
    },
}


# Fall back to hard defaults if an env override names an unsupported locale.
if DEFAULT_CURRENCY not in SUPPORTED_CURRENCIES:
    DEFAULT_CURRENCY = "USD"
if DEFAULT_LANGUAGE not in SUPPORTED_LANGUAGES:
    DEFAULT_LANGUAGE = "en"


def is_supported_currency(code: Optional[str]) -> bool:
    return bool(code) and code.upper() in SUPPORTED_CURRENCIES


def is_supported_language(code: Optional[str]) -> bool:
    return bool(code) and code.lower() in SUPPORTED_LANGUAGES


def currency_for_country(country: Optional[str]) -> Optional[str]:
    entry = COUNTRY_LOCALES.get((country or "").upper())
    return entry["currency"] if entry else None


def language_for_country(country: Optional[str]) -> Optional[str]:
    entry = COUNTRY_LOCALES.get((country or "").upper())
    return entry["language"] if entry else None


def _parse_accept_language(header: Optional[str]) -> Optional[str]:
    """Return the first supported language from an Accept-Language header."""
    if not header:
        return None
    for part in header.split(","):
        token = part.split(";")[0].strip().lower()
        if not token:
            continue
        primary = token.split("-")[0]
        if primary in SUPPORTED_LANGUAGES:
            return primary
    return None


def resolve_locale(
    country: Optional[str] = None,
    currency: Optional[str] = None,
    language: Optional[str] = None,
    accept_language: Optional[str] = None,
) -> Dict[str, Any]:
    """Resolve an effective locale from the available signals.

    Returns a dict with ``country``, ``currency``, ``language`` plus the
    resolved currency metadata under ``currencyInfo``.
    """
    country_code = (country or "").upper() or None
    country_entry = COUNTRY_LOCALES.get(country_code) if country_code else None

    # Currency: explicit > country default > system default.
    if is_supported_currency(currency):
        resolved_currency = currency.upper()
    elif country_entry:
        resolved_currency = country_entry["currency"]
    else:
        resolved_currency = DEFAULT_CURRENCY

    # Language: explicit > country default > Accept-Language > system default.
    if is_supported_language(language):
        resolved_language = language.lower()
    elif country_entry:
        resolved_language = country_entry["language"]
    else:
        resolved_language = _parse_accept_language(accept_language) or DEFAULT_LANGUAGE

    return {
        "country": country_code or (DEFAULT_COUNTRY if country_entry else None),
        "currency": resolved_currency,
        "language": resolved_language,
        "currencyInfo": {"code": resolved_currency, **SUPPORTED_CURRENCIES[resolved_currency]},
    }


def convert_amount(amount: Any, to_currency: str, from_currency: str = BASE_CURRENCY) -> float:
    """Convert ``amount`` between currencies via the USD base rate."""
    if amount is None:
        return 0.0
    to_code = (to_currency or BASE_CURRENCY).upper()
    from_code = (from_currency or BASE_CURRENCY).upper()
    if to_code not in SUPPORTED_CURRENCIES or from_code not in SUPPORTED_CURRENCIES:
        return float(amount)
    value = Decimal(str(amount))
    base = value / Decimal(str(SUPPORTED_CURRENCIES[from_code]["rate"]))
    converted = base * Decimal(str(SUPPORTED_CURRENCIES[to_code]["rate"]))
    decimals = SUPPORTED_CURRENCIES[to_code]["decimals"]
    quant = Decimal(1).scaleb(-decimals)
    return float(converted.quantize(quant, rounding=ROUND_HALF_UP))


def format_currency(amount: Any, currency: str = DEFAULT_CURRENCY) -> str:
    """Format an amount (already in ``currency``) as a display string."""
    code = (currency or DEFAULT_CURRENCY).upper()
    info = SUPPORTED_CURRENCIES.get(code, SUPPORTED_CURRENCIES[DEFAULT_CURRENCY])
    decimals = info["decimals"]
    number = f"{float(amount or 0):,.{decimals}f}"
    return f"{info['symbol']}{number}"


def translate(key: Optional[str], language: str = DEFAULT_LANGUAGE) -> Optional[str]:
    """Translate a status/label key, falling back to English then the key."""
    if key is None:
        return None
    lang = (language or DEFAULT_LANGUAGE).lower()
    catalog = TRANSLATIONS.get(lang, {})
    if key in catalog:
        return catalog[key]
    return TRANSLATIONS[DEFAULT_LANGUAGE].get(key, key)


def list_currencies() -> list:
    return [{"code": code, **meta} for code, meta in SUPPORTED_CURRENCIES.items()]


def list_languages() -> list:
    return [{"code": code, **meta} for code, meta in SUPPORTED_LANGUAGES.items()]


def list_countries() -> list:
    return [{"code": code, **meta} for code, meta in COUNTRY_LOCALES.items()]

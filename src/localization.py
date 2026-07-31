"""Locale resolution: currency and language based on request location.

Resolves the caller's country from an explicit header/query param (or,
failing that, the `Accept-Language` header) and maps it to a currency and
language. Downstream service calls forward the resolved country so locale
stays consistent across service hops.
"""
from flask import Blueprint, g, jsonify, request

LOCALE_HEADER = "X-Country-Code"

# Minimal country -> {language, locale, currency} table. Extend as new
# regions are onboarded.
COUNTRY_LOCALES = {
    "US": {"language": "en", "locale": "en-US", "currency": "USD"},
    "GB": {"language": "en", "locale": "en-GB", "currency": "GBP"},
    "DE": {"language": "de", "locale": "de-DE", "currency": "EUR"},
    "FR": {"language": "fr", "locale": "fr-FR", "currency": "EUR"},
    "ES": {"language": "es", "locale": "es-ES", "currency": "EUR"},
    "IT": {"language": "it", "locale": "it-IT", "currency": "EUR"},
    "IN": {"language": "en", "locale": "en-IN", "currency": "INR"},
    "JP": {"language": "ja", "locale": "ja-JP", "currency": "JPY"},
    "CN": {"language": "zh", "locale": "zh-CN", "currency": "CNY"},
    "BR": {"language": "pt", "locale": "pt-BR", "currency": "BRL"},
    "MX": {"language": "es", "locale": "es-MX", "currency": "MXN"},
    "CA": {"language": "en", "locale": "en-CA", "currency": "CAD"},
    "AU": {"language": "en", "locale": "en-AU", "currency": "AUD"},
}

DEFAULT_COUNTRY = "US"
DEFAULT_LOCALE = COUNTRY_LOCALES[DEFAULT_COUNTRY]


def resolve_locale(country_code):
    """Map a country code to {country, language, locale, currency}."""
    if country_code:
        entry = COUNTRY_LOCALES.get(country_code.strip().upper())
        if entry:
            return {"country": country_code.strip().upper(), **entry}
    return {"country": DEFAULT_COUNTRY, **DEFAULT_LOCALE}


def locale_from_request():
    """Resolve locale for the current request.

    `X-Country-Code` header or `country` query param take precedence,
    falling back to `Accept-Language`, then the service default.
    """
    country = request.headers.get(LOCALE_HEADER) or request.args.get("country")
    if not country:
        accept_language = request.headers.get("Accept-Language", "")
        primary = accept_language.split(",")[0].strip()
        if "-" in primary:
            country = primary.split("-")[-1]
    return resolve_locale(country)


def apply_locale_middleware(app):
    """Resolve the caller's locale per-request and reflect it in responses."""

    @app.before_request
    def _set_locale():
        g.locale = locale_from_request()

    @app.after_request
    def _set_content_language(response):
        locale = getattr(g, "locale", None)
        if locale:
            response.headers.setdefault("Content-Language", locale["language"])
        return response


def current_locale():
    """Return the locale resolved for the in-flight request (or the default)."""
    return getattr(g, "locale", None) or locale_from_request()


def forward_locale_headers(headers=None):
    """Propagate the resolved country to a downstream service call."""
    headers = dict(headers or {})
    locale = getattr(g, "locale", None)
    if locale and locale.get("country"):
        headers[LOCALE_HEADER] = locale["country"]
    return headers


def make_localization_blueprint():
    """Blueprint exposing supported locales and the caller's resolved locale."""
    bp = Blueprint("localization", __name__)

    @bp.get("/api/localization")
    def list_locales():
        return jsonify({
            "supported": [
                {"country": code, **entry} for code, entry in sorted(COUNTRY_LOCALES.items())
            ],
            "default": {"country": DEFAULT_COUNTRY, **DEFAULT_LOCALE},
        })

    @bp.get("/api/localization/current")
    def get_current_locale():
        return jsonify(current_locale())

    return bp

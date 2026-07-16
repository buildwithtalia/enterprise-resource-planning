"""Localization module routes.

Exposes location-aware currency/language metadata and helper endpoints so
clients can discover supported locales and localize monetary values without
re-implementing the tables held in :mod:`localization`.

Mounted at ``/api/localization`` by the main application.
"""
from flask import Blueprint, jsonify, request

from . import localization as l10n

bp = Blueprint("localization", __name__)


@bp.route("/locales", methods=["GET"])
def list_locales():
    """List every supported locale (country + language + currency)."""
    return jsonify({"locales": l10n.supported_locales(), "default": l10n.DEFAULT_LOCALE})


@bp.route("/currencies", methods=["GET"])
def list_currencies():
    """List every supported currency."""
    return jsonify({"currencies": l10n.supported_currencies()})


@bp.route("/languages", methods=["GET"])
def list_languages():
    """List every supported language."""
    return jsonify({"languages": l10n.supported_languages()})


@bp.route("/resolve", methods=["GET"])
def resolve():
    """Resolve a locale from ``?locale=``, ``?country=`` or ``Accept-Language``.

    Returns the resolved locale descriptor so callers can learn which currency
    and language apply for a given location.
    """
    resolved = l10n.resolve_locale_from_request(request)
    return jsonify(l10n.locale_info(resolved))


@bp.route("/format", methods=["POST"])
def format_amount():
    """Format a base (USD) amount for a resolved locale.

    Body: ``{"amount": <number>, "locale"|"country": <optional>}``.
    """
    data = request.get_json(silent=True) or {}
    amount = data.get("amount", 0)
    resolved = l10n.resolve_locale(
        locale=data.get("locale") or request.args.get("locale"),
        country=data.get("country") or request.args.get("country"),
        accept_language=request.headers.get("Accept-Language"),
    )
    return jsonify({"locale": resolved, **l10n.localize_money(amount, resolved)})


@bp.route("/convert", methods=["POST"])
def convert():
    """Convert an amount between two currencies.

    Body: ``{"amount": <number>, "from": "USD", "to": "EUR"}``.
    """
    data = request.get_json(silent=True) or {}
    amount = data.get("amount", 0)
    from_currency = (data.get("from") or "USD").upper()
    to_currency = (data.get("to") or "USD").upper()
    converted = l10n.convert_amount(amount, to_currency, from_currency=from_currency)
    return jsonify({
        "amount": float(amount) if amount is not None else 0.0,
        "from": from_currency,
        "to": to_currency,
        "convertedAmount": converted,
        "formatted": l10n.format_money(converted, to_currency),
    })

# src/contactkit/normalize.py
"""
Contact normalization helpers:
- normalize_name
- normalize_email
- normalize_phone
- normalize_address (lightweight placeholder)
"""

import re

import phonenumbers
from email_validator import EmailNotValidError, validate_email

from contactkit.constants import (
    DEFAULT_REGION,
    GEN_SUFFIXES,
    PRO_SUFFIXES,
    PUNCT_TO_STRIP,
)


# ---------------------------------------------------------------------
# Name normalization
# ---------------------------------------------------------------------
def normalize_name(full_name: str) -> dict:
    """
    Cleans a full name string:
    - strips punctuation and extra whitespace
    - splits into given/family parts
    - removes professional suffixes (CPA, PhD, etc.)
    - preserves generational suffixes (Jr, Sr, II, III)
    Returns a dict with components and a normalization key.
    """
    if not full_name:
        return dict(
            name_full=None,
            name_given=None,
            name_family=None,
            name_generation=None,
            name_norm_key=None,
        )

    # clean punctuation, multiple spaces
    name = full_name.strip()
    for ch in PUNCT_TO_STRIP:
        name = name.replace(ch, " ")
    name = re.sub(r"\s+", " ", name).strip()

    parts = name.split(" ")
    generation = None

    # check last token for suffix
    if parts and parts[-1].lower().rstrip(".") in PRO_SUFFIXES:
        parts = parts[:-1]
    elif parts and parts[-1].lower().rstrip(".") in GEN_SUFFIXES:
        generation = parts[-1].rstrip(".")
        parts = parts[:-1]

    if not parts:
        return dict(
            name_full=full_name.strip(),
            name_given=None,
            name_family=None,
            name_generation=generation,
            name_norm_key=None,
        )

    given = parts[0]
    family = parts[-1] if len(parts) > 1 else None
    norm_key = f"{given.lower()}_{family.lower()}" if family else given.lower()

    return dict(
        name_full=full_name.strip(),
        name_given=given,
        name_family=family,
        name_generation=generation,
        name_norm_key=norm_key,
    )


# ---------------------------------------------------------------------
# Email normalization
# ---------------------------------------------------------------------
def normalize_email(email_str: str) -> dict:
    """
    Lowercases and validates email; extracts domain.
    Returns dict(value, domain, mx_valid)
    """
    if not email_str:
        return dict(value=None, domain=None, mx_valid=False)

    e = email_str.strip().lower()
    try:
        parsed = validate_email(e, check_deliverability=False)
        value = parsed.normalized
        domain = parsed.domain
        return dict(value=value, domain=domain, mx_valid=True)
    except EmailNotValidError:
        return dict(value=e, domain=None, mx_valid=False)


# ---------------------------------------------------------------------
# Phone normalization
# ---------------------------------------------------------------------
def normalize_phone(phone_str: str) -> dict:
    """
    Parses and normalizes phone number to E.164.
    Returns dict(raw, e164, kind)
    """
    if not phone_str:
        return dict(raw=None, e164=None, kind=None)

    s = re.sub(r"[^\d+]", "", phone_str)
    try:
        parsed = phonenumbers.parse(s, DEFAULT_REGION)
        e164 = phonenumbers.format_number(parsed, phonenumbers.PhoneNumberFormat.E164)
        kind = (
            "mobile"
            if phonenumbers.number_type(parsed) == phonenumbers.PhoneNumberType.MOBILE
            else "unknown"
        )
        return dict(raw=phone_str, e164=e164, kind=kind)
    except phonenumbers.NumberParseException:
        return dict(raw=phone_str, e164=None, kind=None)


# ---------------------------------------------------------------------
# Address normalization (lightweight)
# ---------------------------------------------------------------------
def normalize_address(raw_address: str) -> dict:
    """
    Placeholder: minimal cleanup of address string.
    Future: integrate with usaddress for structured fields.
    """
    if not raw_address:
        return dict(raw=None, addr1=None, city=None, state=None, postal_code=None, country=None)

    raw = " ".join(raw_address.split())
    return dict(raw=raw, addr1=raw, city=None, state=None, postal_code=None, country=None)

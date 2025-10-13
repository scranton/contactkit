"""
ContactKit — helpers for ingesting, normalizing, and deduping contacts
from Mac vCard, Gmail CSV, and LinkedIn CSV exports.
"""

__all__ = [
    "normalize_name",
    "normalize_email",
    "normalize_phone",
    "normalize_address",
]

# Semantic version for your package; bump as you add stages
__version__ = "0.1.0"

# Re-export common helpers for convenient imports:
#   from contactkit import normalize_name
from .normalize import (
    normalize_address,
    normalize_email,
    normalize_name,
    normalize_phone,
)

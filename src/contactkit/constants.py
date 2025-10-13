# src/contactkit/constants.py
"""
Normalization constants for ContactKit
"""

# Professional suffixes or certifications to strip from names
PRO_SUFFIXES = {
    "cpa",
    "phd",
    "md",
    "mba",
    "jd",
    "esq",
    "esquire",
    "pe",
    "p.e.",
    "rn",
    "dmd",
    "dds",
    "do",
    "m.d.",
    "d.o.",
    "ms",
    "msc",
    "m.s.",
}

# Generational suffixes to keep (these distinguish people)
GEN_SUFFIXES = {"jr", "sr", "ii", "iii", "iv", "v"}

# Default country for phone normalization
DEFAULT_REGION = "US"

# Regex-safe punctuation characters to drop in name normalization
PUNCT_TO_STRIP = ",.;:-"

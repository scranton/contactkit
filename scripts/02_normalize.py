#!/usr/bin/env python3
import os
import sys

sys.path.append(os.path.join(os.path.dirname(__file__), "..", "src"))

import polars as pl

from contactkit.normalize import (
    normalize_address,
    normalize_email,
    normalize_name,
    normalize_phone,
)
from contactkit.schemas import validate_contacts

INP = "data/interim/01_ingested.parquet"
OUT = "data/interim/02_normalized.parquet"


def main():
    df = pl.read_parquet(INP)

    # ---- names ----
    names = [normalize_name(n) for n in df["name_full"].to_list()]
    names_schema = {
        "name_full": pl.Utf8,
        "name_given": pl.Utf8,
        "name_family": pl.Utf8,
        "name_generation": pl.Utf8,
        "name_norm_key": pl.Utf8,
    }
    names_df = pl.DataFrame(names, schema=names_schema, infer_schema_length=0).drop("name_full")

    # ---- first email/phone/address ----
    emails = [normalize_email(e[0] if e else None) for e in df["emails_raw"].to_list()]
    phones = [normalize_phone(p[0] if p else None) for p in df["phones_raw"].to_list()]
    addrs = [normalize_address(a[0] if a else None) for a in df["addresses_raw"].to_list()]

    # EXPLICIT SCHEMAS to prevent Null-type inference
    email_schema = {"value": pl.Utf8, "domain": pl.Utf8, "mx_valid": pl.Boolean}
    phone_schema = {"raw": pl.Utf8, "e164": pl.Utf8, "kind": pl.Utf8}
    addr_schema = {
        "raw": pl.Utf8,
        "addr1": pl.Utf8,
        "city": pl.Utf8,
        "state": pl.Utf8,
        "postal_code": pl.Utf8,
        "country": pl.Utf8,
    }

    emails_df = pl.DataFrame(emails, schema=email_schema, infer_schema_length=0).rename(
        {"value": "email_value", "domain": "email_domain", "mx_valid": "email_mx_valid"}
    )
    phones_df = pl.DataFrame(phones, schema=phone_schema, infer_schema_length=0).rename(
        {"raw": "phone_raw", "e164": "phone_e164", "kind": "phone_kind"}
    )
    addrs_df = pl.DataFrame(addrs, schema=addr_schema, infer_schema_length=0).rename(
        {
            "raw": "addr_raw",
            "addr1": "addr1",
            "city": "addr_city",
            "state": "addr_state",
            "postal_code": "addr_postal",
            "country": "addr_country",
        }
    )

    # Define struct dtypes for list-of-struct columns
    email_struct = pl.Struct({"value": pl.Utf8, "domain": pl.Utf8, "mx_valid": pl.Boolean})
    phone_struct = pl.Struct({"raw": pl.Utf8, "e164": pl.Utf8, "kind": pl.Utf8})
    addr_struct = pl.Struct(
        {
            "raw": pl.Utf8,
            "addr1": pl.Utf8,
            "city": pl.Utf8,
            "state": pl.Utf8,
            "postal_code": pl.Utf8,
            "country": pl.Utf8,
        }
    )

    # Coerce dicts -> tuples matching struct field order
    def as_email_tuple(e):
        if not e or (e.get("value") is None and e.get("domain") is None):
            return None
        return (
            e.get("value"),
            e.get("domain"),
            bool(e.get("mx_valid")) if e.get("mx_valid") is not None else None,
        )

    def as_phone_tuple(p):
        if not p or (p.get("raw") is None and p.get("e164") is None):
            return None
        return p.get("raw"), p.get("e164"), p.get("kind")

    def as_addr_tuple(a):
        if not a or (a.get("raw") is None and a.get("addr1") is None):
            return None
        return (
            a.get("raw"),
            a.get("addr1"),
            a.get("city"),
            a.get("state"),
            a.get("postal_code"),
            a.get("country"),
        )

    emails_norm_col = [[t] if (t := as_email_tuple(e)) else [] for e in emails]
    phones_norm_col = [[t] if (t := as_phone_tuple(p)) else [] for p in phones]
    addresses_norm_col = [[t] if (t := as_addr_tuple(a)) else [] for a in addrs]

    # Build list-of-struct columns explicitly (avoid Object)
    schema_cols_df = pl.DataFrame(
        {
            "emails_norm": pl.Series("emails_norm", emails_norm_col, dtype=pl.List(email_struct)),
            "phones_norm": pl.Series("phones_norm", phones_norm_col, dtype=pl.List(phone_struct)),
            "addresses_norm": pl.Series(
                "addresses_norm", addresses_norm_col, dtype=pl.List(addr_struct)
            ),
            "notes": [""] * len(emails_norm_col),
        }
    )

    # guard: all frames must have the same number of rows
    assert df.height == names_df.height == emails_df.height == phones_df.height == addrs_df.height

    # horizontally join DataFrames
    df = pl.concat([df, names_df, emails_df, phones_df, addrs_df, schema_cols_df], how="horizontal")
    validate_contacts(df)
    df.write_parquet(OUT)
    print(f"✅ Normalized {df.height} rows → {OUT}")


if __name__ == "__main__":
    main()

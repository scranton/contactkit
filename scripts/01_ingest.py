#!/usr/bin/env python3
import csv
from pathlib import Path
from uuid import UUID, uuid5

import polars as pl

NAMESPACE = UUID("12345678-1234-5678-1234-567812345678")
RAW = Path("data/raw")
OUT = Path("data/interim/01_ingested.parquet")


def _norm(s):
    return (s or "").strip().lower()


def canonical_source_string(source_name, raw):
    emails = "|".join(sorted({_norm(x) for x in raw.get("emails_raw", []) if x}))
    phones = "|".join(sorted({_norm(x) for x in raw.get("phones_raw", []) if x}))
    addrs = "|".join(sorted({_norm(x) for x in raw.get("addresses_raw", []) if x}))
    return "§".join([source_name, _norm(raw.get("name_full")), emails, phones, addrs])


def make_source_record_id(source_name, native_id, raw):
    if native_id and native_id.strip():
        return str(uuid5(NAMESPACE, f"{source_name}:{native_id.strip()}"))
    return str(uuid5(NAMESPACE, canonical_source_string(source_name, raw)))


def ingest_gmail_csv(p: Path):
    rows = []
    if not p.exists():
        return rows
    with p.open(newline="", encoding="utf-8") as f:
        r = csv.DictReader(f)
        for row in r:
            name = row.get("Name") or " ".join(
                filter(None, [row.get("Given Name"), row.get("Family Name")])
            )
            emails = [v for k, v in row.items() if k.startswith("E-mail") and v]
            phones = [v for k, v in row.items() if k.startswith("Phone") and v]
            addrs = [
                v for k, v in row.items() if k.startswith("Address") and "Formatted" in k and v
            ]
            native = row.get("ID") or row.get("Contact ID")
            raw = dict(
                name_full=name,
                emails_raw=emails,
                phones_raw=phones,
                addresses_raw=addrs,
            )
            rows.append(
                dict(
                    source_name="gmail",
                    native_id=native,
                    source_record_id=make_source_record_id("gmail", native, raw),
                    **raw,
                )
            )
    return rows


def ingest_linkedin_csv(p: Path):
    rows = []
    if not p.exists():
        return rows
    with p.open(newline="", encoding="utf-8") as f:
        r = csv.DictReader(f)
        for row in r:
            name = " ".join(filter(None, [row.get("First Name"), row.get("Last Name")])) or row.get(
                "Name", ""
            )
            emails = [row.get("Email Address")] if row.get("Email Address") else []
            raw = dict(name_full=name, emails_raw=emails, phones_raw=[], addresses_raw=[])
            rows.append(
                dict(
                    source_name="linkedin",
                    native_id=None,
                    source_record_id=make_source_record_id("linkedin", None, raw),
                    **raw,
                )
            )
    return rows


def ingest_vcard_mac(p: Path):
    rows = []
    if not p.exists():
        return rows
    card = {
        "name_full": "",
        "emails_raw": [],
        "phones_raw": [],
        "addresses_raw": [],
        "uid": None,
    }

    def flush():
        if card["name_full"] or card["emails_raw"] or card["phones_raw"] or card["addresses_raw"]:
            raw = {k: card[k] for k in ("name_full", "emails_raw", "phones_raw", "addresses_raw")}
            rows.append(
                dict(
                    source_name="mac",
                    native_id=card.get("uid"),
                    source_record_id=make_source_record_id("mac", card.get("uid"), raw),
                    **raw,
                )
            )

    with p.open(encoding="utf-8", errors="ignore") as f:
        for line in f:
            line = line.strip()
            if line == "BEGIN:VCARD":
                card = {
                    "name_full": "",
                    "emails_raw": [],
                    "phones_raw": [],
                    "addresses_raw": [],
                    "uid": None,
                }
            elif line.startswith("FN:"):
                card["name_full"] = line[3:].strip()
            elif line.startswith("UID:"):
                card["uid"] = line[4:].strip()
            elif line.startswith("EMAIL"):
                parts = line.split(":", 1)
                if len(parts) == 2 and parts[1].strip():
                    card["emails_raw"].append(parts[1].strip())
            elif line.startswith("TEL"):
                parts = line.split(":", 1)
                if len(parts) == 2 and parts[1].strip():
                    card["phones_raw"].append(parts[1].strip())
            elif line.startswith("ADR"):
                parts = line.split(":", 1)
                if len(parts) == 2 and parts[1].strip():
                    card["addresses_raw"].append(parts[1].strip().replace(";", " "))
            elif line == "END:VCARD":
                flush()
    return rows


def main():
    mac = ingest_vcard_mac(RAW / "mac.vcf")
    gm = ingest_gmail_csv(RAW / "gmail.csv")
    li = ingest_linkedin_csv(RAW / "linkedin.csv")
    df = pl.DataFrame(mac + gm + li)
    if df.is_empty():
        print("⚠️  No source files found under data/raw/.")
        return
    df = df.with_columns(
        [
            pl.col("emails_raw").cast(pl.List(pl.Utf8)).fill_null([]),
            pl.col("phones_raw").cast(pl.List(pl.Utf8)).fill_null([]),
            pl.col("addresses_raw").cast(pl.List(pl.Utf8)).fill_null([]),
        ]
    )
    OUT.parent.mkdir(parents=True, exist_ok=True)
    df.write_parquet(OUT)
    print(f"✅ Ingested {df.height} rows → {OUT}")


if __name__ == "__main__":
    main()

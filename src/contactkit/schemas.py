from enum import Enum
from typing import Optional

import pandas as pd
import pandera as pa
import polars as pl
from pandera import Field, SchemaModel
from pandera.typing import Series
from pydantic import BaseModel, EmailStr
from pydantic import Field as PydanticField


# --- Pydantic models for normalized types ---
class SourceName(str, Enum):
    mac = "mac"
    gmail = "gmail"
    linkedin = "linkedin"


class Email(BaseModel):
    value: Optional[EmailStr] = None
    domain: Optional[str] = None
    mx_valid: bool = False


class Phone(BaseModel):
    raw: Optional[str] = None
    e164: Optional[str] = None
    kind: Optional[str] = None  # "mobile","work","home","unknown"


class Address(BaseModel):
    raw: Optional[str] = None
    addr1: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    postal_code: Optional[str] = None
    country: Optional[str] = None


class ContactNormalized(BaseModel):
    source_name: SourceName
    source_record_id: str
    name_full: Optional[str] = None
    name_given: Optional[str] = None
    name_family: Optional[str] = None
    name_generation: Optional[str] = None
    name_norm_key: Optional[str] = None
    email: Email = PydanticField(default_factory=Email)
    phone: Phone = PydanticField(default_factory=Phone)
    address: Address = PydanticField(default_factory=Address)
    notes: Optional[str] = None


# --- Pandera schema for DataFrame validation ---
class ContactSchema(SchemaModel):
    source_name: Series[object] = Field(nullable=False)
    source_record_id: Series[str] = Field(nullable=False)
    name_full: Series[object] = Field(nullable=True)
    name_given: Series[object] = Field(nullable=True)
    name_family: Series[object] = Field(nullable=True)
    name_generation: Series[object] = Field(nullable=True)
    name_norm_key: Series[object] = Field(nullable=True)
    email: Series[object] = Field(nullable=True)  # Should be dict or Email
    phone: Series[object] = Field(nullable=True)  # Should be dict or Phone
    address: Series[object] = Field(nullable=True)  # Should be dict or Address
    notes: Series[object] = Field(nullable=True)

    class Config:
        coerce = True
        strict = False
        add_missing_columns = True


# Simple helper for polars -> pandas validation
def validate_contacts(df) -> None:
    """
    Validate contacts using Pandera's pandas backend.
    Accepts a pandas.DataFrame or polars.DataFrame. Polars inputs are converted.
    """
    if isinstance(df, pl.DataFrame):
        df = df.to_pandas(use_pyarrow_extension_array=True)
    elif not isinstance(df, pd.DataFrame):
        raise TypeError("validate_contacts expects a pandas or polars DataFrame")
    try:
        ContactSchema.validate(df, lazy=True)
    except pa.errors.SchemaError as e:
        print(f"Schema validation failed: {e}")
        raise


# Helper: validate a list of ContactNormalized dicts
def validate_normalized_contacts_dicts(records: list[dict]) -> None:
    """
    Validate a list of ContactNormalized dicts as a DataFrame.
    """
    df = pd.DataFrame(records)
    validate_contacts(df)

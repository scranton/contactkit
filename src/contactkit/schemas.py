import pandera as pa
from pandera.typing import Series
import polars as pl
from typing import Optional
from pandera import SchemaModel, Field


class ContactSchema(SchemaModel):
    source_name: Series[object] = Field(nullable=False)
    name_full: Series[object] = Field(nullable=False)
    name_norm_key: Series[object] = Field(nullable=True)  # Allow nulls, use str
    # Do not set list defaults here: pandas fillna(value=[]) is invalid
    emails_norm: Series[object] = Field(nullable=True)
    phones_norm: Series[object] = Field(nullable=True)
    addresses_norm: Series[object] = Field(nullable=True)
    # notes is provided by the pipeline; keep it nullable without default
    notes: Series[object] = Field(nullable=True)

    class Config:
        coerce = True
        strict = False
        add_missing_columns = True

# Simple helper for polars -> pandas validation
def validate_contacts(df: pl.DataFrame) -> None:
    try:
        ContactSchema.validate(df.to_pandas(), lazy=True)
    except pa.errors.SchemaError as e:
        print(f"Schema validation failed: {e}")
        raise
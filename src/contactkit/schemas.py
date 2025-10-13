import pandas as pd  # add pandas for conversion
import pandera as pa
import polars as pl
from pandera import Field, SchemaModel
from pandera.typing import Series


class ContactSchema(SchemaModel):
    source_name: Series[object] = Field(nullable=False)
    name_full: Series[object] = Field(nullable=False)
    name_norm_key: Series[object] = Field(nullable=True)  # Allow nulls, use str
    # Do not set list defaults here: pandas fillna(value=[]) is invalid
    emails_norm: Series[object] = Field(nullable=True)
    phones_norm: Series[object] = Field(nullable=True)
    addresses_norm: Series[object] = Field(nullable=True)
    # notes are provided by the pipeline; keep it nullable without a default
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
    # Normalize to pandas for Pandera validation
    if isinstance(df, pl.DataFrame):
        # Polars -> pandas conversion preserves column names/dtypes adequately for schema checks
        df = df.to_pandas(use_pyarrow_extension_array=True)
    elif not isinstance(df, pd.DataFrame):
        raise TypeError("validate_contacts expects a pandas or polars DataFrame")

    try:
        ContactSchema.validate(df, lazy=True)
    except pa.errors.SchemaError as e:
        print(f"Schema validation failed: {e}")
        raise

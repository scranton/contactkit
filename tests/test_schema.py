# tests/test_schema.py
import pandas as pd

from contactkit.schemas import validate_contacts


def test_validate_contacts():
    df = pd.DataFrame(
        [
            {
                "source_name": "mac",
                "source_record_id": "1",
                "name_full": "Jane Public Jr, CPA",
                "name_norm_key": "jane public jr",
                "name_given": None,
                "name_family": None,
                "name_generation": None,
                "email": {},
                "phone": {},
                "address": {},
                "notes": ["CPA"],
            }
        ]
    )
    # Should not raise
    validate_contacts(df)

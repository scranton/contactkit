# tests/test_schema.py
import pandas as pd

from contactkit.schemas import validate_contacts


def test_validate_contacts():
    df = pd.DataFrame(
        [
            {
                "source_name": "Mac",
                "name_full": "Jane Public Jr, CPA",
                "name_norm_key": "jane public jr",
                "emails_norm": ["jane.public@example.com"],
                "phones_norm": ["+15551234567"],
                "addresses_norm": ["123 Main St"],
                "notes": ["CPA"],
            }
        ]
    )
    # Should not raise
    validate_contacts(df)

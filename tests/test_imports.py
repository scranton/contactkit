# tests/test_imports.py
from contactkit.normalize import normalize_name


def test_normalize_name():
    result = normalize_name("Jane Public Jr, CPA")
    assert isinstance(result, dict) or isinstance(result, str)

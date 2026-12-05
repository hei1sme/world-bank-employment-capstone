import pytest

from src.ingestion import normalize_world_bank_payload


def test_normalizes_world_bank_payload():
    payload = [
        {"page": 1},
        [
            {"countryiso3code": "USA", "country": {"value": "United States"},
             "date": "2022", "value": 60.1},
            {"countryiso3code": "USA", "country": {"value": "United States"},
             "date": "2021", "value": None},
        ],
    ]

    frame = normalize_world_bank_payload(payload)

    assert frame.columns.tolist() == ["country_code", "country", "year", "value"]
    assert frame.to_dict("records") == [{
        "country_code": "USA", "country": "United States", "year": 2022, "value": 60.1
    }]


def test_rejects_malformed_world_bank_payload():
    with pytest.raises(ValueError, match="unexpected World Bank payload"):
        normalize_world_bank_payload({"error": "bad response"})

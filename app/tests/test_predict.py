import pytest

from predict import estimate_price

house = {"bedrooms": 4, "bathrooms": 4, "toilets": 5, "parking_space": 4,
         "title": "Detached Duplex", "town": "Lekki", "state": "Lagos"}


def test_valid_house():
    result = estimate_price(house)
    assert result["price"] > 0
    assert result["similar_count"] >= 10


@pytest.mark.parametrize("key, value", [
    ("bedrooms", 0),
    ("toilets", 12),
    ("town", "Lome"),
    ("title", "Castle"),
])
def test_invalid_input(key, value):
    with pytest.raises(ValueError):
        estimate_price({**house, key: value})
"""Property-based checks for the Lab 7 pet walking processor."""

import math
import re

from hypothesis import given, strategies as st
import pytest

from processor import (
    compute_pace_per_pet,
    lookup_temperament_surcharge,
    parse_walk_schedule,
)


@given(st.text() | st.none())
def test_parse_walk_schedule_arbitrary_input_is_safe(value):
    try:
        result = parse_walk_schedule(value)
    except ValueError:
        return
    assert isinstance(result, str)
    assert re.fullmatch(r"Walk: [1-9]\d* pets, [1-9]\d* mins - Total \$\d+\.\d{2}", result)


@given(
    pets=st.integers(min_value=1, max_value=1000),
    minutes=st.integers(min_value=1, max_value=10000),
    weekend=st.sampled_from(["YES", "NO"]),
)
def test_parse_walk_schedule_valid_quotes(pets, minutes, weekend):
    base_fee = 20.0 if minutes <= 30 else 35.0
    surcharge = 15.0 if weekend == "YES" else 0.0
    expected = f"Walk: {pets} pets, {minutes} mins - Total ${base_fee + pets * 5.0 + surcharge:.2f}"
    assert parse_walk_schedule(f"{pets}-{minutes}-{weekend}") == expected


@given(st.text() | st.none())
def test_compute_pace_per_pet_arbitrary_input_is_safe(value):
    try:
        result = compute_pace_per_pet(value)
    except ValueError:
        return
    assert isinstance(result, float)
    assert math.isfinite(result)
    assert result > 0


@given(
    minutes=st.floats(min_value=0.01, max_value=1_000_000, allow_nan=False, allow_infinity=False),
    pets=st.floats(min_value=0.01, max_value=1000, allow_nan=False, allow_infinity=False),
)
def test_compute_pace_per_pet_valid_metrics(minutes, pets):
    result = compute_pace_per_pet(f"{minutes}/{pets}")
    assert result == round(minutes / pets, 2)


@given(st.text() | st.none())
def test_lookup_temperament_surcharge_arbitrary_input_is_safe(value):
    try:
        result = lookup_temperament_surcharge(value)
    except ValueError:
        return
    assert result in {0.0, 5.0, 12.0, 20.0}


@given(
    code=st.sampled_from([
        "CAL", "CALM", "PLY", "PLAYFUL", "REA", "REACTIVE", "AGG", "AGGRESSIVE"
    ]),
    whitespace=st.text(alphabet=" \t", max_size=3),
)
def test_lookup_temperament_surcharge_known_codes_and_names(code, whitespace):
    expected = {
        "CAL": 0.0, "CALM": 0.0,
        "PLY": 5.0, "PLAYFUL": 5.0,
        "REA": 12.0, "REACTIVE": 12.0,
        "AGG": 20.0, "AGGRESSIVE": 20.0,
    }[code]
    assert lookup_temperament_surcharge(f"{whitespace}{code.lower()}{whitespace}") == expected


@pytest.mark.parametrize("value", [None, "", "   ", "2-0-YES", "0-30-NO", "2-30-MAYBE"])
def test_rejects_invalid_domain_values(value):
    with pytest.raises(ValueError):
        parse_walk_schedule(value)


@pytest.mark.parametrize("value", [None, "", "0/2", "2/0", "nan/2", "2/inf"])
def test_rejects_invalid_pace_values(value):
    with pytest.raises(ValueError):
        compute_pace_per_pet(value)


@pytest.mark.parametrize("value", [None, "", "UNKNOWN"])
def test_rejects_unknown_temperaments(value):
    with pytest.raises(ValueError):
        lookup_temperament_surcharge(value)

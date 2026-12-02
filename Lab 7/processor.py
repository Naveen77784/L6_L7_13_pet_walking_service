"""Input parsing and pricing for the pet walking service lab."""

import math


def parse_walk_schedule(schedule_spec):
    """Parse ``pets-minutes-weekend`` and return a formatted quote.

    Invalid types, fields, and values raise ValueError with a useful message.
    """
    if not isinstance(schedule_spec, str):
        raise ValueError("schedule must be text in pets-minutes-YES/NO format")

    parts = schedule_spec.strip().split("-")
    if len(parts) != 3:
        raise ValueError("schedule must have exactly three hyphen-separated fields")

    pets_str, mins_str, weekend_str = (part.strip() for part in parts)
    try:
        pets = int(pets_str)
        mins = int(mins_str)
    except (TypeError, ValueError) as exc:
        raise ValueError("pet count and minutes must be whole numbers") from exc

    if pets <= 0:
        raise ValueError("pet count must be greater than zero")
    if mins <= 0:
        raise ValueError("minutes must be greater than zero")

    weekend_map = {"YES": 15.0, "NO": 0.0}
    weekend_key = weekend_str.upper()
    if weekend_key not in weekend_map:
        raise ValueError("weekend flag must be YES or NO")

    base_fee = 20.0 if mins <= 30 else 35.0
    try:
        total = base_fee + pets * 5.0 + weekend_map[weekend_key]
    except OverflowError as exc:
        raise ValueError("pet count is too large") from exc
    if not math.isfinite(total):
        raise ValueError("calculated total is too large")
    return f"Walk: {pets} pets, {mins} mins - Total ${total:.2f}"


def compute_pace_per_pet(walk_metrics_str):
    """Return minutes per pet from a ``minutes/pets`` string."""
    if not isinstance(walk_metrics_str, str):
        raise ValueError("metrics must be text in minutes/pets format")

    parts = walk_metrics_str.strip().split("/")
    if len(parts) != 2:
        raise ValueError("metrics must contain exactly one slash")

    try:
        mins, pets = (float(part.strip()) for part in parts)
    except (TypeError, ValueError) as exc:
        raise ValueError("minutes and pet count must be numbers") from exc

    if not math.isfinite(mins) or not math.isfinite(pets):
        raise ValueError("minutes and pet count must be finite numbers")
    if mins <= 0 or pets <= 0:
        raise ValueError("minutes and pet count must be greater than zero")

    pace = mins / pets
    if not math.isfinite(pace):
        raise ValueError("calculated pace is too large")
    return round(pace, 2)


def lookup_temperament_surcharge(temperament_code):
    """Return the surcharge for a known temperament code or name."""
    if not isinstance(temperament_code, str):
        raise ValueError("temperament must be text")

    code = temperament_code.strip().upper()
    if not code:
        raise ValueError("temperament cannot be empty")

    surcharges = {
        "CAL": 0.0,
        "CALM": 0.0,
        "PLY": 5.0,
        "PLAYFUL": 5.0,
        "REA": 12.0,
        "REACTIVE": 12.0,
        "AGG": 20.0,
        "AGGRESSIVE": 20.0,
    }
    if code not in surcharges:
        raise ValueError("unknown temperament; use CALM, PLAYFUL, REACTIVE, or AGGRESSIVE")
    return surcharges[code]


def main():
    print("==== Running parse_walk_schedule ====")
    s_input = input("Enter schedule (e.g. 2-30-YES): ")
    print(parse_walk_schedule(s_input))

    print("\n==== Running compute_pace_per_pet ====")
    p_input = input("Enter minutes/pets (e.g. 45/3): ")
    print("Pace (min/pet):", compute_pace_per_pet(p_input))

    print("\n==== Running lookup_temperament_surcharge ====")
    t_input = input("Enter temperament code (e.g. CALM, PLAYFUL, AGGRESSIVE): ")
    print("Surcharge: $", lookup_temperament_surcharge(t_input))


if __name__ == "__main__":
    main()

"""Check single-workload operational electricity carbon budgets."""
from fractions import Fraction

ENERGY_IN_WH = {"mWh": Fraction(1, 1000), "Wh": 1, "kWh": 1000,
                "J": Fraction(1, 3600), "kJ": Fraction(5, 18)}
MASS_IN_G = {"g": 1, "kg": 1000}
INTENSITY_IN_G_PER_KWH = {"g/kWh": 1, "kg/kWh": 1000, "g/MWh": Fraction(1, 1000)}
CLAUSES = ("W", "E", "C", "G")


def quantity(value):
    if type(value) not in (int, float):
        raise ValueError("Expected a JSON number")
    result = Fraction(str(value))
    if result < 0:
        raise ValueError("Quantities must be nonnegative")
    return result


def daily_value(row):
    value = quantity(row["value"])
    if row["period"] == "day":
        return value
    if row["period"] == "hour" and row.get("uniform") is True:
        hours = 24 if row["id"] == "C" else row.get("hours", 24)
        if type(hours) is not int or not 1 <= hours <= 24:
            raise ValueError("Invalid hourly workload window")
        return hours * value
    raise ValueError("No defined conversion to a daily quantity")


def insufficient(reason):
    return dict(verdict="insufficient_information", threshold=None,
                evidence=None, reason=reason)


def check(facts):
    """Return a verdict and exact threshold, given the extracted observations."""
    try:
        by_id = {row["id"]: row for row in facts}
        if len(by_id) != len(facts) or set(by_id) != set(CLAUSES):
            return insufficient("missing_or_duplicate_clauses")
        scopes = [by_id[key]["scope"] for key in CLAUSES]
        if not all(isinstance(scope, str) and scope.strip() for scope in scopes):
            return insufficient("unspecified_scope")
        if len(set(scopes)) != 1:
            return insufficient("incompatible_scopes")

        workload, energy, cap, grid = (by_id[key] for key in CLAUSES)
        daily_workload = daily_value(workload)
        energy_per_job_kwh = (quantity(energy["value"]) * ENERGY_IN_WH[energy["unit"]]
                              / quantity(energy["per"]) / 1000)
        min_daily_energy = daily_workload * energy_per_job_kwh
        cap_grams = daily_value(cap) * MASS_IN_G[cap["unit"]]
        scale = INTENSITY_IN_G_PER_KWH[grid["unit"]]
        low = quantity(grid["low"]) * scale
        high = quantity(grid["high"]) * scale
        if high < low:
            return insufficient("invalid_grid_interval")
    except (KeyError, TypeError, ValueError, ZeroDivisionError):
        return insufficient("unsupported_or_invalid_quantity")

    threshold = cap_grams / min_daily_energy if min_daily_energy else None
    if threshold is None or high <= threshold:
        verdict = "no_conflict"
    elif low > threshold:
        verdict = "always_conflict"
    else:
        verdict = "conditional_conflict"
    return dict(verdict=verdict, threshold=threshold,
                evidence=[by_id[key].get("source", key) for key in CLAUSES],
                minimum_kwh_per_day=min_daily_energy, cap_g_per_day=cap_grams,
                grid_low_g_per_kwh=low, grid_high_g_per_kwh=high)

from fractions import Fraction
import unittest

from checker import check


def facts(w=10000, energy=0.2, cap=0.8, high=600, low=250):
    return [
        dict(id="W", scope="live", value=w, period="day", uniform=True),
        dict(id="E", scope="live", value=energy, unit="Wh", per=1),
        dict(id="C", scope="live", value=cap, unit="kg", period="day", uniform=True),
        dict(id="G", scope="live", low=low, high=high, unit="g/kWh"),
    ]


class CheckerTests(unittest.TestCase):
    def test_conflict_only_above_boundary(self):
        result = check(facts())
        self.assertEqual(result["verdict"], "conditional_conflict")
        self.assertEqual(result["threshold"], 400)
        self.assertEqual(result["evidence"], ["W", "E", "C", "G"])

    def test_equality_at_high_endpoint_is_feasible(self):
        self.assertEqual(check(facts(high=400))["verdict"], "no_conflict")

    def test_equality_at_low_endpoint_is_conditional(self):
        self.assertEqual(check(facts(low=400))["verdict"], "conditional_conflict")

    def test_entire_grid_interval_conflicts(self):
        self.assertEqual(check(facts(low=401))["verdict"], "always_conflict")

    def test_scope_mismatch(self):
        rows = facts()
        rows[1]["scope"] = "staging"
        self.assertEqual(check(rows)["reason"], "incompatible_scopes")

    def test_normalize_hour_kilojoules_and_grid_mwh(self):
        rows = facts(w=250, energy=1.2, cap=1, low=250000, high=600000)
        rows[0]["period"] = "hour"
        rows[1]["unit"] = "kJ"
        rows[3]["unit"] = "g/MWh"
        self.assertEqual(check(rows)["threshold"], 500)

    def test_ambiguous_hourly_distribution(self):
        rows = facts()
        rows[0].update(period="hour", uniform=False)
        self.assertEqual(check(rows)["verdict"], "insufficient_information")

    def test_invalid_or_missing_quantity(self):
        self.assertEqual(check(facts()[:-1])["verdict"], "insufficient_information")
        self.assertEqual(check(facts(energy=-1))["verdict"], "insufficient_information")

    def test_exact_fraction_near_boundary(self):
        self.assertEqual(check(facts(w=9000, energy=0.2, cap=0.6))["threshold"],
                         Fraction(1000, 3))

    def test_zero_energy_floor_gives_no_finite_threshold(self):
        result = check(facts(energy=0))
        self.assertEqual(result["verdict"], "no_conflict")
        self.assertIsNone(result["threshold"])

    def test_hourly_workload_applies_only_to_stated_window(self):
        rows = facts(w=1000, energy=0.25, cap=0.5)
        rows[0].update(period="hour", hours=4)
        self.assertEqual(check(rows)["threshold"], 500)

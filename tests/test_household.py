"""Tests for the wv_tax_cut.household module."""

import pytest

from wv_tax_cut.household import build_household_situation
from wv_tax_cut.reforms import create_wv_reverted_reform


class TestBuildHouseholdSituation:
    def test_default_state_is_west_virginia(self):
        situation = build_household_situation(
            age_head=30,
            age_spouse=None,
            dependent_ages=[],
            income=40000,
            year=2026,
            max_earnings=500000,
            include_axes=False,
        )
        assert situation["households"]["your household"]["state_code"]["2026"] == "WV"

    def test_single_parent_with_one_child(self):
        situation = build_household_situation(
            age_head=30,
            age_spouse=None,
            dependent_ages=[2],
            income=20000,
            year=2026,
            max_earnings=500000,
            state_code="WV",
            include_axes=False,
        )

        assert "you" in situation["people"]
        assert situation["people"]["you"]["age"]["2026"] == 30
        assert "your first dependent" in situation["people"]
        assert situation["people"]["your first dependent"]["age"]["2026"] == 2
        assert "your partner" not in situation["people"]
        assert situation["households"]["your household"]["state_code"]["2026"] == "WV"

    def test_married_couple_with_two_children(self):
        situation = build_household_situation(
            age_head=32,
            age_spouse=30,
            dependent_ages=[1, 3],
            income=30000,
            year=2026,
            max_earnings=500000,
            state_code="WV",
            include_axes=False,
        )

        assert "you" in situation["people"]
        assert "your partner" in situation["people"]
        assert situation["people"]["your partner"]["age"]["2026"] == 30
        assert "your first dependent" in situation["people"]
        assert "your second dependent" in situation["people"]

        members = situation["tax_units"]["your tax unit"]["members"]
        assert "you" in members
        assert "your partner" in members
        assert "your first dependent" in members
        assert "your second dependent" in members

    def test_three_plus_children(self):
        situation = build_household_situation(
            age_head=35,
            age_spouse=33,
            dependent_ages=[0, 1, 2, 3],
            income=35000,
            year=2026,
            max_earnings=500000,
            state_code="WV",
            include_axes=False,
        )

        assert "your first dependent" in situation["people"]
        assert "your second dependent" in situation["people"]
        assert "dependent_3" in situation["people"]
        assert "dependent_4" in situation["people"]

    def test_no_children(self):
        situation = build_household_situation(
            age_head=45,
            age_spouse=None,
            dependent_ages=[],
            income=30000,
            year=2026,
            max_earnings=500000,
            state_code="WV",
            include_axes=False,
        )

        assert len(situation["people"]) == 1
        assert "you" in situation["people"]

    def test_axes_included(self):
        situation = build_household_situation(
            age_head=30,
            age_spouse=None,
            dependent_ages=[2],
            income=20000,
            year=2026,
            max_earnings=500000,
            state_code="WV",
            include_axes=True,
        )

        assert "axes" in situation
        axis = situation["axes"][0][0]
        assert axis["name"] == "employment_income"
        assert axis["min"] == 0
        assert axis["max"] == 500000
        assert axis["period"] == "2026"

    def test_axes_excluded(self):
        situation = build_household_situation(
            age_head=30,
            age_spouse=None,
            dependent_ages=[2],
            income=20000,
            year=2026,
            max_earnings=500000,
            state_code="WV",
            include_axes=False,
        )
        assert "axes" not in situation

    def test_axis_max_uses_higher_of_income_or_max_earnings(self):
        situation_high_income = build_household_situation(
            age_head=30,
            age_spouse=None,
            dependent_ages=[],
            income=1000000,
            year=2026,
            max_earnings=500000,
            state_code="WV",
            include_axes=True,
        )
        assert situation_high_income["axes"][0][0]["max"] == 1000000

        situation_high_max = build_household_situation(
            age_head=30,
            age_spouse=None,
            dependent_ages=[],
            income=100000,
            year=2026,
            max_earnings=500000,
            state_code="WV",
            include_axes=True,
        )
        assert situation_high_max["axes"][0][0]["max"] == 500000

    def test_marital_units_created_correctly(self):
        situation = build_household_situation(
            age_head=35,
            age_spouse=None,
            dependent_ages=[5, 10],
            income=50000,
            year=2026,
            max_earnings=500000,
            state_code="WV",
            include_axes=False,
        )

        assert "your marital unit" in situation["marital_units"]
        assert "you" in situation["marital_units"]["your marital unit"]["members"]
        assert "your first dependent's marital unit" in situation["marital_units"]
        assert "your second dependent's marital unit" in situation["marital_units"]


@pytest.mark.parametrize(
    "spouse, children, earnings, expected_pre, expected_current, expected_gain",
    [
        (None, [], 144_882, 104_244.44, 104_546.35, 301.91),
        (None, [7], 146_618, 111_386.72, 111_688.00, 301.28),
        # Both levels include the same $18,981.05 ACA premium tax credit.
        (39, [4, 10], 79_704, 89_165.58, 89_296.67, 131.09),
    ],
    ids=["single", "single-parent", "married"],
)
def test_wv_net_income_and_cut(
    spouse, children, earnings, expected_pre, expected_current, expected_gain
):
    from policyengine_us import Simulation

    def net_income(reform=None):
        situation = build_household_situation(
            age_head=41,
            age_spouse=spouse,
            dependent_ages=children,
            income=earnings,
            year=2026,
            max_earnings=500_000,
            include_axes=False,
        )
        simulation = Simulation(situation=situation, reform=reform)
        return float(simulation.calculate("household_net_income", 2026)[0])

    pre_cut = net_income(create_wv_reverted_reform())
    current = net_income()
    assert round(pre_cut, 2) == expected_pre
    assert round(current, 2) == expected_current
    assert round(current - pre_cut, 2) == expected_gain

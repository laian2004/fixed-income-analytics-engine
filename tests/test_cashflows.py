from __future__ import annotations

from fixed_income_analytics_engine.cashflows import accrued_interest, cashflow_schedule
from fixed_income_analytics_engine.models import CouponBondSpec


def sample_bond() -> CouponBondSpec:
    return CouponBondSpec(face_value=100, coupon_rate=0.05, maturity_years=2.0, coupon_frequency=2)


def test_accrued_interest_matches_coupon_fraction() -> None:
    bond = sample_bond()
    assert abs(accrued_interest(bond, settlement_fraction=0.5) - 1.25) < 1e-12


def test_cashflow_schedule_has_expected_last_principal() -> None:
    schedule = cashflow_schedule(sample_bond(), settlement_fraction=0.0)
    assert len(schedule) == 4
    assert schedule.iloc[-1]["principal_cashflow"] == 100
    assert schedule.iloc[-1]["total_cashflow"] == 102.5

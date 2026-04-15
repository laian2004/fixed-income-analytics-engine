from __future__ import annotations

import pytest

from fixed_income_analytics_engine.analytics import (
    convexity,
    dv01,
    modified_duration,
    parallel_shift_analysis,
    yield_to_maturity_from_clean_price,
)
from fixed_income_analytics_engine.models import CouponBondSpec
from fixed_income_analytics_engine.pricing import clean_price_from_ytm


def sample_bond() -> CouponBondSpec:
    return CouponBondSpec(face_value=100, coupon_rate=0.045, maturity_years=5.0, coupon_frequency=2)


def test_recovered_ytm_matches_input_yield() -> None:
    bond = sample_bond()
    clean_price = clean_price_from_ytm(bond, ytm=0.0475, settlement_fraction=0.30)
    recovered = yield_to_maturity_from_clean_price(bond, clean_price=clean_price, settlement_fraction=0.30)
    assert abs(recovered - 0.0475) < 1e-8


def test_duration_convexity_and_dv01_are_positive() -> None:
    bond = sample_bond()
    assert modified_duration(bond, ytm=0.0475) > 0
    assert convexity(bond, ytm=0.0475) > 0
    assert dv01(bond, ytm=0.0475) > 0


def test_parallel_shift_analysis_has_expected_direction() -> None:
    bond = sample_bond()
    frame = parallel_shift_analysis(bond, ytm=0.0475, shifts_bps=[-100, 100])
    down_shift_price = frame.loc[frame["shift_bps"] == -100, "dirty_price"].iloc[0]
    up_shift_price = frame.loc[frame["shift_bps"] == 100, "dirty_price"].iloc[0]
    assert down_shift_price > up_shift_price


def test_modified_duration_requires_positive_bump() -> None:
    bond = sample_bond()
    with pytest.raises(ValueError, match="bump must be positive"):
        modified_duration(bond, ytm=0.0475, bump=0)


def test_parallel_shift_analysis_requires_non_empty_shifts() -> None:
    bond = sample_bond()
    with pytest.raises(ValueError, match="must not be empty"):
        parallel_shift_analysis(bond, ytm=0.0475, shifts_bps=[])

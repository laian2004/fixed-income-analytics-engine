from __future__ import annotations

import pandas as pd

from fixed_income_analytics_engine.curve import bootstrap_zero_curve, interpolate_zero_rate


def test_bootstrap_flat_par_curve_returns_flat_zero_curve() -> None:
    par_curve = pd.Series({step / 2: 0.05 for step in range(1, 7)})
    zero_curve = bootstrap_zero_curve(par_curve, coupon_frequency=2)
    assert max(abs(zero_curve - 0.05)) < 1e-8


def test_interpolated_zero_rate_lies_between_neighbor_nodes() -> None:
    curve = pd.Series({1.0: 0.04, 2.0: 0.05, 3.0: 0.06})
    interpolated = interpolate_zero_rate(curve, maturity=1.5)
    assert 0.04 < interpolated < 0.05

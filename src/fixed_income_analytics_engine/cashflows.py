from __future__ import annotations

import numpy as np
import pandas as pd

from .models import CouponBondSpec


def _validate_settlement_fraction(settlement_fraction: float) -> None:
    if not 0 <= settlement_fraction < 1:
        raise ValueError("settlement_fraction must be in [0, 1).")


def accrued_interest(bond: CouponBondSpec, settlement_fraction: float = 0.0) -> float:
    bond.validate()
    _validate_settlement_fraction(settlement_fraction)
    return bond.coupon_payment * settlement_fraction


def cashflow_schedule(bond: CouponBondSpec, settlement_fraction: float = 0.0) -> pd.DataFrame:
    bond.validate()
    _validate_settlement_fraction(settlement_fraction)

    periods = np.arange(1, bond.total_periods + 1, dtype=float)
    payment_times = (periods - settlement_fraction) / bond.coupon_frequency
    coupon_cashflows = np.full(bond.total_periods, bond.coupon_payment, dtype=float)
    principal_cashflows = np.zeros(bond.total_periods, dtype=float)
    principal_cashflows[-1] = bond.face_value

    frame = pd.DataFrame(
        {
            "period": periods.astype(int),
            "time_years": payment_times,
            "coupon_cashflow": coupon_cashflows,
            "principal_cashflow": principal_cashflows,
        }
    )
    frame["total_cashflow"] = frame["coupon_cashflow"] + frame["principal_cashflow"]
    return frame

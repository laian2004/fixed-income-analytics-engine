from __future__ import annotations

from dataclasses import dataclass
from math import isclose


@dataclass(frozen=True)
class CouponBondSpec:
    face_value: float
    coupon_rate: float
    maturity_years: float
    coupon_frequency: int = 2

    def validate(self) -> None:
        if self.face_value <= 0:
            raise ValueError("face_value must be positive.")
        if self.coupon_rate < 0:
            raise ValueError("coupon_rate cannot be negative.")
        if self.maturity_years <= 0:
            raise ValueError("maturity_years must be positive.")
        if self.coupon_frequency < 1:
            raise ValueError("coupon_frequency must be at least 1.")
        periods = self.maturity_years * self.coupon_frequency
        if not isclose(periods, round(periods), rel_tol=0, abs_tol=1e-9):
            raise ValueError("maturity_years must align with coupon_frequency.")

    @property
    def coupon_payment(self) -> float:
        return self.face_value * self.coupon_rate / self.coupon_frequency

    @property
    def total_periods(self) -> int:
        self.validate()
        return int(round(self.maturity_years * self.coupon_frequency))

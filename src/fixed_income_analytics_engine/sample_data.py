from __future__ import annotations

from pathlib import Path

import pandas as pd


def load_sample_par_curve(path: str | Path) -> pd.Series:
    frame = pd.read_csv(path)
    return pd.Series(frame["par_yield"].to_numpy(dtype=float), index=frame["maturity"].to_numpy(dtype=float))

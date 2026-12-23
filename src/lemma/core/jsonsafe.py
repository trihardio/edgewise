"""Make computed values safe for strict JSON.

NaN and ±infinity become null, pandas Timestamps become unix seconds, numpy scalars become
plain Python numbers. Dict keys become strings.
"""

from __future__ import annotations

import math
from typing import Any

import numpy as np
import pandas as pd


def sanitize(x: Any) -> Any:
    if isinstance(x, dict):
        return {str(k): sanitize(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [sanitize(v) for v in x]
    if x is None or x is pd.NaT:
        return None
    if isinstance(x, pd.Timestamp):
        return int(x.timestamp())
    if isinstance(x, np.generic):
        x = x.item()
    if isinstance(x, float) and not math.isfinite(x):
        return None
    return x

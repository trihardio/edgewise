"""Scheduled FOMC decision days from the saved Federal Reserve history pages."""
import re
from pathlib import Path

import pandas as pd

M = "Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|June?|July?|Aug(?:ust)?|Sep(?:tember)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?"


def fomc(years):
    out = []
    for y in years:
        t = (Path(__file__).parent / f"cache/fed/{y}.htm").read_text(errors="ignore")
        got = {m.group(1) for m in re.finditer(rf"((?:{M})(?:/(?:{M}))?\s+\d{{1,2}}(?:-(?:(?:{M})\s+)?\d{{1,2}})?)\s+Meeting\s+-\s+{y}", t)}
        days = {pd.Timestamp(f"{re.findall(M, g)[-1][:3]} {re.findall(r'[0-9]+', g)[-1]} {y}") for g in got}
        assert len(days) == 8, (y, len(days))
        out += days
    return pd.DatetimeIndex(sorted(out))

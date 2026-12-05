"""Fill the ALFRED cache: every month-end vintage of the four CPI/PPI series and every CPI release date since 2007.
Run once (about 2,600 small requests, 8 at a time); a rerun only asks for what is missing."""

import sys
import warnings
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import alfred

warnings.filterwarnings("ignore")
from edgewise.quant.data import closes

SERIES = ("CPIAUCSL", "CPILFESL", "PPIFIS", "PPIACO")


def month_ends() -> list[pd.Timestamp]:
    idx = closes("^GSPC").loc["2007-01-01":].index
    me = list(pd.Series(idx, index=idx).groupby([idx.year, idx.month]).last())
    today = pd.Timestamp.today()
    return [t for t in me if (t.year, t.month) != (today.year, today.month)]


if __name__ == "__main__":
    me = month_ends()
    for sid in SERIES:
        alfred.vintages(sid, me)
        print(sid, "vintages", len(me), flush=True)
    latest = alfred.vintage("CPIAUCSL", pd.Timestamp.today().normalize())
    # CPI for October 2025 was never published (shutdown): only months the series holds have a release date
    months = [m for m in pd.date_range("2006-12-01", latest.index[-1], freq="MS") if m in latest.index]
    rel = alfred.release_dates("CPIAUCSL", months)
    for sid in ("CPILFESL",):
        alfred.vintages(sid, list(rel.unique()))
    alfred.vintages("CPIAUCSL", list(rel.unique()))
    out = Path(__file__).resolve().parents[4] / "data" / "results" / "research" / "round9" / "sentiment"
    out.mkdir(parents=True, exist_ok=True)
    rel.rename("release_date").to_csv(out / "cpi_release_dates.csv", index_label="ref_month")
    print("release dates", len(rel), rel.index[0].date(), rel.iloc[0].date(), rel.index[-1].date(), rel.iloc[-1].date())

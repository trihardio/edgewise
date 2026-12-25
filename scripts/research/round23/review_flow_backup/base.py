"""Round 22's reviewer panel and account (built from raw files, no lab code), plus the numbers this review prints."""
import sys
from pathlib import Path
D = Path(__file__).resolve().parent; sys.path.insert(0, str(D.parents[1] / "round22/review_coin_books_2"))
from lib import *  # noqa: F403
ann = 365
def gain(a, b, vol=None):
    """b minus a at equal swings (both scaled to a's), points a year, with a Newey-West t (10 lags)"""
    j = pd.concat([a, b], axis=1).dropna(); x = j.iloc[:, 1] * j.iloc[:, 0].std() / j.iloc[:, 1].std() - j.iloc[:, 0]; e = (x - x.mean()).to_numpy(); m = len(e)
    v = e @ e / m + 2 * sum((1 - q / 11) * (e[q:] @ e[:-q]) / m for q in range(1, 11)); return round(100 * ann * x.mean(), 1), round(float(x.mean() / (v / m) ** .5), 1)
def save(x, name): x.rename("ret").rename_axis("date").to_csv(D / f"{name}.csv")

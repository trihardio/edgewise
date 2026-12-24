"""The day the LSE futures series changes contract, and the size of that change.

Read off sanity.py: until September 2022 the change sits at the Sunday open of the expiry week, from December 2022 on the Tuesday or Wednesday
open. The later ones are the 17:00-18:00 jump of that week closest to the carry a quarter costs (bill rate less dividends, over 4)."""
import numpy as np
import pandas as pd

from lib import D, ROOT, expiry_weeks

DIV = {"NQ": .007, "ES": .015, "RTY": .013, "DOW": .019}
_f = pd.read_parquet(ROOT / "scripts/research/round19/us_leverage/data/fred.parquet", columns=["DTB3"]).DTB3.dropna()
_f.index = pd.DatetimeIndex(_f.index).tz_localize(None).normalize()


def factor(tag: str, days: pd.DatetimeIndex, jump: np.ndarray) -> np.ndarray:
    """1 on every day, 1 + the contract gap on the first session of the new contract. jump = first open / last close - 1."""
    ew = expiry_weeks()
    out = np.ones(len(days))
    wk = pd.Series([d in ew for d in days], days)
    for _, idx in pd.Series(np.arange(len(days)), days)[wk.to_numpy()].groupby([days[wk.to_numpy()].year, days[wk.to_numpy()].month]):
        i = idx.to_numpy()
        carry = (_f.asof(days[i[0]]) / 100 - DIV[tag]) / 4
        if days[i[0]] < pd.Timestamp("2022-10-01"):
            k = i[0]
        else:
            c = i[(days[i].weekday >= 1) & (days[i].weekday <= 2)]
            if not len(c):
                continue
            k = c[np.argmin(np.abs(jump[c] - carry))]
        out[k] = 1 + carry
    return out


if __name__ == "__main__":
    import warnings; warnings.filterwarnings("ignore")
    from lib import G
    for t in ("NQ", "ES", "RTY", "DOW"):
        g = G(t)
        last = pd.DataFrame(g.close).ffill(axis=1).iloc[:, -1].to_numpy(); first = pd.DataFrame(g.open).bfill(axis=1).iloc[:, 0].to_numpy()
        j = np.r_[0, first[1:] / last[:-1] - 1]; f = factor(t, g.days, j); m = f != 1
        print(t, " ".join(f"{d:%y%m%d}:{a * 1e4:.0f}/{(b - 1) * 1e4:.0f}" for d, a, b in zip(g.days[m], j[m], f[m])))

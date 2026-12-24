"""Clock of each source: the all-accounts ratio falls on the day the price rises. Rank correlation of its log change, as stored, with the return of the same UTC day,
the day before and the day after; and of each source with Binance (close-of-day stamps known from the 5-minute archive)."""
from pathlib import Path
import numpy as np, pandas as pd
H = Path(__file__).resolve().parent; Z = np.load(H / "data/panel.npz"); days, C, grid = pd.DatetimeIndex(Z["days"]), list(Z["coins"]), pd.DatetimeIndex(Z["grid"])
O = pd.DataFrame(Z["O"], grid, C); M = pd.DataFrame(Z["M"], days, C); o0 = O[O.index.hour == 0].reindex(days); r = np.log(o0.shift(-1) / o0)
r = r.sub(r.median(axis=1), axis=0)
def cc(a, b): return a.where(M).rank(axis=1).corrwith(b.where(M).rank(axis=1), axis=1)
dl = lambda k: np.log(pd.DataFrame(Z[k].astype(float), days, C)).diff()
for k in ("B_ls", "G_ls", "O_ls", "Oraw_ls", "Yraw_ls", "Y_ls"):
    x = dl(k); print(k, "with the return of day s-1, s, s+1:")
    for a, b in ((2022, "2022"), (2023, "2023"), (2024, "2024"), (2025, "2025"), (2026, "2026-08-12")):
        s = slice(f"{a}-01-01", b if len(b) > 4 else f"{b}-12-31"); print("  ", a, [round(float(cc(x.loc[s], r.shift(j).loc[s]).mean()), 3) for j in (1, 0, -1)], end="")
    s = slice("2026-08-15", "2026-12-21"); print("  after 15 Aug 2026", [round(float(cc(x.loc[s], r.shift(j).loc[s]).mean()), 3) for j in (1, 0, -1)])
b = dl("B_ls")
for k in ("G_ls", "O_ls", "Y_ls"):
    x = dl(k); print(k, "against Binance, source moved -1, 0, +1 days", {p: [round(float(cc(x.shift(j).loc[p], b.loc[p]).mean()), 3) for j in (-1, 0, 1)] for p in ("2023", "2024", "2025", "2026")})
L = pd.read_parquet(H.parents[3] / "data/cache/lean_okx/ratios.parquet"); L["day"] = L.day.dt.tz_localize(None) if L.day.dt.tz is None else L.day.dt.tz_convert(None)
for v, e in (("binance", "B"), ("gate", "G"), ("okx", "O")):
    for k in ("ttp", "tta", "ls"):
        y = L[L.venue == v].pivot_table(index="day", columns="sym", values=k); m = pd.DataFrame(Z[f"{e}_{k}"], days, C); q = [((y.shift(j, freq="D") / m) - 1).abs().stack().dropna() for j in (-1, 0, 1)]
        print("live store", v, k, "gap to my panel, moved -1/0/+1 days", [(len(i), round(float(i.median()), 4)) for i in q], "days", y.index[0].date(), y.index[-1].date())

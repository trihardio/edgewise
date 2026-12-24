"""One panel of daily dollar returns of every reviewed book of rounds 19 to 21, at 1x and 2x costs. Calendar days, NaN outside a book's own dates.

Differs from mix21.load in two ways that matter when days are counted: the yearly charges (dividend tax, second costs) fall on days the book moved, not on closed days,
and bills added back to physical books (4% a year on every calendar day, green every day) are left out.
"""
import sys
from pathlib import Path
import numpy as np, pandas as pd
H = Path(__file__).resolve().parent; RES = H.parents[1]; sys.path.insert(0, str(RES / "round21/portfolio"))
import mix21 as X
M = X.M; BILLS = {"phys", "grain", "farm"}
LIST = {"flowv": ("flowc", "flow2"), "leanv": ("leanc", "lean")}                  # corrected by round 21's portfolio reviewer
NO1 = {"six"}                                                                     # reviewer gives no 2x figure


def raw(n):
    v = X.ALL[n]; f = v[0]
    if f.startswith("R18:"): d = pd.read_parquet(M.L19.R18 / f"{f[4:]}.parquet")[["ret"]].reset_index()
    else: d = pd.read_csv(RES / "round19" / f)
    s = pd.Series(d.iloc[:, 1].to_numpy(float), pd.DatetimeIndex(pd.to_datetime(d.iloc[:, 0], utc=True, format="mixed")).tz_localize(None).normalize().as_unit("ns"))
    s = (1 + s.fillna(0)).groupby(level=0).prod() - 1; return s.reindex(pd.date_range(s.index[0], s.index[-1])).fillna(0.)


def load(cost):
    rc = pd.read_parquet(RES / "round21/review_portfolio/Rc.parquet"); e = pd.read_csv(M.L19.H / "data/ecb.csv", usecols=["CURRENCY", "TIME_PERIOD", "OBS_VALUE"]).pivot(index="TIME_PERIOD", columns="CURRENCY", values="OBS_VALUE"); e.index = pd.to_datetime(e.index)
    f = {"IDR": M.fx().pct_change(), "TWD": M.twd().pct_change()} | {c: (e.USD / e[c]).reindex(pd.date_range(e.index[0], "2026-12-23")).ffill().pct_change() for c in ("MYR", "HKD", "SGD") if c in e}; o = {}
    for n, v in X.ALL.items():
        if n in LIST or n == "pickerv": continue                                   # pickerv glues two simulators; picker stays
        s = raw(n); drag = 0 if n in BILLS else v[5]
        if cost == 2: g = np.log1p(s).mean() * 365; drag += max(0, g - (np.log1p(v[4] / 100) if v[4] is not None else g * .7), .01 if v[4] is None else 0)
        live = s != 0; s = s - live * drag / 365 / live.mean(); c = f.get(v[7]); o[n] = s if c is None else (1 + s) * (1 + c.reindex(s.index).fillna(0)) - 1
    for n, (new, old) in LIST.items():
        s = rc[new].dropna()
        if cost == 2: a = raw(old); g = np.log1p(a).mean() * 365; s = s - max(0, g - np.log1p(X.ALL[old][4] / 100)) / 365
        o[n] = s
    return pd.DataFrame(o).sort_index()["2004":]


if __name__ == "__main__":
    R1, R2 = load(1), load(2)
    for c, R in ((1, R1), (2, R2)): R.astype(np.float32).to_parquet(H / f"data/R{c}.parquet")
    r = R1[:"2026-11-30"]; q = R2[:"2026-11-30"]; k = "2022-01-01"; a = r[k:]
    T = pd.DataFrame(dict(place=X.PL, start=r.apply(lambda s: str(s.first_valid_index())[:7]), mean=100 * a.mean() * 365, mean2=100 * q[k:].mean() * 365, sr=a.mean() / a.std() * 365 ** .5, sr2=q[k:].mean() / q[k:].std() * 365 ** .5,
        vol=100 * a.std() * 365 ** .5, ac1=a.apply(lambda s: s.autocorr(1)), vr=a.apply(lambda s: s.rolling(21).sum().var() / (21 * s.var())), flat=100 * (a == 0).sum() / a.notna().sum(), tiny=100 * ((a > 0) & (a < 2e-4)).sum() / a.notna().sum(),
        green=100 * (a > 0).sum() / (a != 0).where(a.notna()).sum(), worst=100 * R1[k:].min(), dec=100 * ((1 + R1["2026-12-01":]).prod() - 1), end=R1.apply(lambda s: str(s.last_valid_index())[5:10])))
    T = T.loc[R1.columns].sort_values("sr2", ascending=False); T.to_csv(H / "data/books.csv", float_format="%.3f"); print(R1.shape, R1.index[0], R1.index[-1])
    print(T.round(2).drop(columns=["sr"]).to_string())
    for n in ("carry", "carry3"): s = R1[n]; print(n, {y: (round(float(g.autocorr(1)), 2), round(100 * float((g > 0).mean()), 0), round(float(g.mean() / g.std() * 365 ** .5), 1), round(100 * float(g.min()), 2)) for y, g in s.dropna().groupby(s.dropna().index.year)})
    print(R1.loc["2026-12-01":"2026-12-08", ["carry", "carry3"]].mul(100).round(2).T.to_string())

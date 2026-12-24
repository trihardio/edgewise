"""Reviewer's panel of book returns, built from the reviewed files with my own code. Takes only the table of file names (books_table.csv) from round 21.
Saves P1 (normal costs), P2 (double costs), and F1/F2: the same with ringgit, Hong Kong and Singapore dollars turned into US dollars, which the lab's currency file cannot do."""
from pathlib import Path
import numpy as np, pandas as pd
H = Path(__file__).resolve().parent; RS = H.parents[1]; D = H / "data"
T = pd.read_csv(H / "books_table.csv", index_col=0)


def one(f):
    if f.startswith("R18:"): d = pd.read_parquet(RS / f"round18/portfolio/cache/{f[4:]}.parquet")[["ret"]].reset_index()
    else: d = pd.read_csv(RS / "round19" / f)
    s = pd.Series(d.iloc[:, 1].to_numpy(float), pd.DatetimeIndex(pd.to_datetime(d.iloc[:, 0], utc=True, format="mixed")).tz_localize(None).normalize()).fillna(0.)
    s = np.expm1(np.log1p(s.clip(lower=-.9999)).groupby(level=0).sum()); return s.reindex(pd.date_range(s.index[0], s.index[-1])).fillna(0.)


def fx():
    e = pd.read_csv(RS / "round19/portfolio/data/ecb.csv", usecols=["CURRENCY", "TIME_PERIOD", "OBS_VALUE"]); o = {"IDR": e[e.CURRENCY == "IDR"].set_index("TIME_PERIOD").OBS_VALUE, "USD": e[e.CURRENCY == "USD"].set_index("TIME_PERIOD").OBS_VALUE}
    for c in ("MYR", "HKD", "SGD"): x = pd.read_csv(D / f"ecb_{c}.csv"); o[c] = x.set_index("TIME_PERIOD").OBS_VALUE
    p = pd.DataFrame(o); p.index = pd.to_datetime(p.index); p = p.sort_index(); return {c: (p.USD / p[c]).dropna().reindex(pd.date_range("2008-01-02", "2026-12-23")).ffill().pct_change().fillna(0) for c in ("IDR", "MYR", "HKD", "SGD")}


def build(cost, asia):
    F = fx(); rc = pd.read_parquet(RS / "round21/review_portfolio/Rc.parquet"); o = {}
    for n, v in T.iterrows():
        if v.file.startswith("SPLICE"):
            if n == "pickerv": continue
            s = rc[{"flowv": "flowc", "leanv": "leanc"}[n]].dropna(); old = {"flowv": "flow2", "leanv": "lean"}[n]
            if cost == 2: a = one(T.file[old]); s = s - max(0., np.log1p(a).mean() * 365 - np.log1p(T.c2[old] / 100)) / 365
            o[n] = s; continue
        s = one(v.file); drag = max(v["drag"], 0)
        if cost == 2: g = np.log1p(s).mean() * 365; drag += max(0., g - np.log1p(v.c2 / 100)) if pd.notna(v.c2) else max(0., .3 * g, .01)
        on = s != 0; s = s - np.where(on, drag / 365 / on.mean(), 0)
        if v.cur in F and (v.cur == "IDR" or asia): s = (1 + s) * (1 + F[v.cur].reindex(s.index).fillna(0)) - 1
        o[n] = s
    return pd.DataFrame(o).sort_index()["2004":]


if __name__ == "__main__":
    for c in (1, 2):
        for a, k in ((0, "P"), (1, "F")): build(c, a).to_parquet(D / f"{k}{c}.parquet")
    for c in (1, 2):
        P = pd.read_parquet(D / f"P{c}.parquet"); L = pd.read_parquet(RS / f"round22/green_days/data/R{c}.parquet"); print(c, "shape", P.shape, L.shape, "only lab", set(L) - set(P), "only mine", set(P) - set(L))
        ix = pd.date_range("2016", "2026-11-30"); d = (P.reindex(ix)[[x for x in L if x in P]] - L.reindex(ix)).abs(); x = d.max(); print("max daily gap", x[x > 1e-6].round(5).to_dict()); print("days with NaN mismatch", {n: int((P[n].reindex(ix).isna() != L[n].reindex(ix).isna()).sum()) for n in L if n in P and (P[n].reindex(ix).isna() != L[n].reindex(ix).isna()).any()})
    P, F = pd.read_parquet(D / "P1.parquet"), pd.read_parquet(D / "F1.parquet")
    for n in ("myq", "hkq", "sgq"): print(n, "local", {y: round(100 * v, 1) for y, v in ((1 + P[n].dropna()["2021":]).groupby(P[n].dropna()["2021":].index.year).prod() - 1).items()}, "in dollars", {y: round(100 * v, 1) for y, v in ((1 + F[n].dropna()["2021":]).groupby(F[n].dropna()["2021":].index.year).prod() - 1).items()})

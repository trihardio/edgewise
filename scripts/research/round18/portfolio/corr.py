"""Aligned table and correlations -> daily.csv, out_corr.txt"""
import numpy as np, pandas as pd
from pathlib import Path
H = Path(__file__).resolve().parent; S6 = ["flow", "gapA", "listing", "v10", "altv4", "hitB"]; ALL = S6 + ["hitA", "v36"]
A, Z = "2021-01-01", "2026-11-27"


def load(col="ret", names=ALL, a="2020-06-01"):
    ix = pd.date_range(a, Z, tz="UTC"); out = {}
    for n in names:
        s = pd.read_parquet(H / f"cache/{n}.parquet")[col]; s.index = s.index.tz_localize("UTC") if s.index.tz is None else s.index; out[n] = s.reindex(ix)
    d = pd.DataFrame(out); return d


def stat(x):
    e = (1 + x).cumprod(); return dict(yr=100 * (e.iloc[-1] ** (365 / len(x)) - 1), vol=100 * x.std() * 365 ** .5, sr=x.mean() / x.std() * 365 ** .5 if x.std() > 0 else np.nan, dd=-100 * (e / e.cummax()).sub(1).min())


if __name__ == "__main__":
    d = load().fillna(0)[A:]; d.round(7).to_csv(H / "daily.csv"); f5 = d.rolling(5).sum().dropna(); m = d.resample("ME").sum(); o = []
    p = lambda t, x: o.append(f"\n{t}\n" + x.to_string())
    for t, q in (("all", slice(None)), ("2021-23", slice("2021", "2023")), ("2024-26", slice("2024", "2026"))): p(f"single sleeves, one unit, {t}", pd.DataFrame({n: stat(d[n][q]) for n in ALL}).T.round(2))
    p("by year, %", ((1 + d).groupby(d.index.year).prod() - 1).mul(100).round(1).T)
    p("daily corr", d.corr().round(2)); p("5-day corr", f5.corr().round(2)); p("monthly corr", m.corr().round(2))
    b = pd.read_parquet(H / "cache/ihsg.parquet").ret; b.index = b.index.tz_localize("UTC"); b = b.reindex(d.index).fillna(0).resample("ME").sum()
    eq = d[S6].div(d[S6].std()).sum(axis=1).resample("ME").sum()
    p(f"5-day corr in months the equal-vol sum fell ({(eq < 0).sum()} of {len(eq)})", d.rolling(5).sum()[pd.Series(d.index.to_period('M'), d.index).isin(eq.index[eq < 0].to_period('M')).to_numpy()].corr().round(2))
    p(f"5-day corr in IHSG down months ({(b < 0).sum()})", d.rolling(5).sum()[pd.Series(d.index.to_period('M'), d.index).isin(b.index[b < 0].to_period('M')).to_numpy()].corr().round(2))
    z = d / d.std(); w3 = d.rolling(3, center=True).sum(); w3 = w3 / w3.std(); r = {}; r3 = {}
    for n in ALL: k = d[n].nsmallest(20).index; r[n] = z.loc[k].mean(); r3[n] = w3.loc[k].mean()
    p("worst 20 days of the ROW sleeve: mean of the others in their own daily sds", pd.DataFrame(r).T.round(2)); p("same, 3 days around", pd.DataFrame(r3).T.round(2))
    wk = d.resample("W").sum(); q = wk <= wk.quantile(.1); p("P(column week in its worst tenth | row week in its worst tenth), 0.10 = independent", pd.DataFrame({a: {c: (q[a] & q[c]).sum() / q[a].sum() for c in ALL} for a in ALL}).T.round(2))
    p("worst days", pd.DataFrame({n: [f"{t.date()} {v*100:.1f}" for t, v in d[n].nsmallest(4).items()] for n in ALL}).T)
    (H / "out_corr.txt").write_text("\n".join(o)); print("\n".join(o[:4]))

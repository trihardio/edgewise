"""Kick-off Short on the perpetual instead of borrowed spot: AS Roma, Santos and Alpine (F1) have Binance perps since 2024-25, which need no borrow. Chiliz on the nights with several Champions League matches."""
import sys; sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[2] / "round20/wildcard")); from fan_lib import matches
import pandas as pd, numpy as np
from pathlib import Path
F = Path(__file__).parent / "data/fp"; o, f = {}, {}
for s in ("ASR", "SANTOS", "ALPINE", "OG", "CHZ", "BTC", "ETH"):
    d = pd.read_csv(F / f"{s}.csv", header=None).drop_duplicates(0).set_index(0); d.index = pd.to_datetime(d.index, unit="ms", utc=True); o[s] = d[1]; q = pd.read_csv(F / f"f_{s}.csv", header=None).drop_duplicates(0); q.index = pd.to_datetime(q[0], unit="ms", utc=True).dt.round("h"); f[s] = q[1].groupby(level=0).sum()
    if s in ("ASR", "SANTOS", "ALPINE"): print(s, d.index[0], "median dollar volume an hour", round(d[5].median()), "flat hours", round((d[2] == d[3]).mean(), 3))
P = pd.DataFrame(o).sort_index(); P = P.reindex(pd.date_range(P.index[0], P.index[-1], freq="h")).ffill(limit=2); U = pd.DataFrame(f).reindex(P.index).fillna(0); m = matches(); E = m[["club", "h0"]].rename(columns={"club": "tok"}); W = Path(__file__).resolve().parents[2] / "round20/wildcard/data/f1"
r = [pd.read_csv(x, sep="\t", header=None) for x in sorted(W.glob("*.tsv"))]; r = pd.concat(r); g = pd.DataFrame(dict(tok="ALPINE", h0=pd.to_datetime(r[0] + " " + r[1].astype(str).str.rstrip("Z"), utc=True, errors="coerce"))).dropna(); E = pd.concat([E[E.tok.isin(["ASR", "SANTOS"])], g]); print(E.groupby("tok").h0.max().to_dict())
def sim(E, H, hedge, late=0, c=.0015):
    out = []
    for x in E.itertuples():
        a = x.h0 + pd.Timedelta(hours=late); b = a + pd.Timedelta(hours=H)
        if a not in P.index or b not in P.index or not np.isfinite(P.at[a, x.tok]): continue
        w = -(P.at[b, x.tok] / P.at[a, x.tok] - 1) + U.loc[a:b - pd.Timedelta(hours=1), x.tok].iloc[0 if a.hour % 4 else 1:].sum() - 2 * c
        for k in hedge: w += (P.at[b, k] / P.at[a, k] - 1) / len(hedge) - .0014 / len(hedge)
        out.append((a, x.tok, w))
    return pd.DataFrame(out, columns=["a", "tok", "w"])
def show(z, t): g = z.groupby(z.a.dt.floor("D")).w.mean(); print(f"{t:34s} n {len(z):4d} days {len(g):4d} net {100*z.w.mean():+.2f}% t {g.mean()/g.std()*len(g)**.5:+.1f} win {100*(z.w>0).mean():.0f}% by year", (100 * z.groupby(z.a.dt.year).w.mean()).round(2).to_dict())
for H in (3, 6, 12, 24):
    for hd in ((), ("BTC",), ("CHZ",)): show(sim(E, H, hd), f"{H}h hedge {hd}")
z = sim(E, 6, ("BTC",)); [show(q, "  6h " + k) for k, q in z.groupby("tok")]; show(sim(E, 6, ("BTC",), 1), "  6h one hour late")
rng = np.random.default_rng(3); q = []
for _ in range(200): e = E.copy(); e["h0"] = e.h0 + pd.to_timedelta(rng.choice([-1, 1], len(e)) * rng.integers(30, 200, len(e)), unit="h"); q.append(sim(e, 6, ("BTC",)).w.mean() if _ < 60 else np.nan)
print("random hours: mean net", np.nanmean(q).round(5), "95th", np.nanquantile(q, .95).round(5))
u = m[m.ucl].groupby(m.h0.dt.floor("D")).agg(h0=("h0", "max"), n=("club", "size")); C2 = pd.DataFrame(dict(tok="CHZ", h0=u.h0[u.n >= 2]))
for H in (6, 24, 72): show(sim(C2, H, ("BTC", "ETH"), c=.0012), f"CHZ after nights of 2+ clubs {H}h")
T = pd.DataFrame(dict(tok="CHZ", h0=pd.to_datetime(["2022-11-20 16:00", "2024-06-14 19:00", "2024-06-21 00:00", "2025-06-15 00:00", "2026-06-11 19:00"], utc=True)))
for H in (24, 72, 168, 336): print("CHZ after a tournament opens", H, sim(T, H, ("BTC", "ETH")).w.round(3).tolist())
a = pd.Timedelta(hours=336); print("CHZ two weeks before", [(round(P.at[t, "CHZ"] / P.at[t - a, "CHZ"] - P.at[t, "BTC"] / P.at[t - a, "BTC"], 3)) for t in T.h0 if t in P.index])

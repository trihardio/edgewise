"""Trend with a busy chain: does a rising number of active addresses (or transactions) mark the coin trends worth holding, beyond the coin's own volume and price speed? All thresholds, controls, a pooled regression and a rolling choice."""
import numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
import pyarrow.parquet as pq
from lib import st, yr, log, ex_best
from coins import spot, rets, chain, L, T
have = set(pq.ParquetFile(T / "spotx_close.parquet").schema_arrow.names); F = chain(have); U = sorted(F); o, c, q = spot(U); r = rets(o, c); liq = q.rolling(30, min_periods=20).median().shift(1); live = (liq > 1e6) & r.notna() & (c.rolling(120).count().shift(1) >= 110)
g = lambda m: pd.DataFrame({k: f[m].where(f[m] > 0) for k, f in F.items() if m in f and f[m].notna().sum() > 300}).reindex(index=c.index, columns=U)  # noqa: E731
x = lambda z, a, b: L(z.rolling(a, min_periods=a * 2 // 3).mean() / z.rolling(b, min_periods=b * 2 // 3).mean())  # noqa: E731
M = {"adr": g("AdrActCnt"), "tx": g("TxCnt"), "tfr": g("TxTfrCnt"), "nb": g("AdrBalCnt")}; btc = c["BTCUSDT"]; lc = L(c); G = {}
for m in ("adr", "tx", "tfr"):
    for a, b in ((7, 30), (7, 90), (14, 90), (30, 90), (30, 365)): G[f"{m}_{a}_{b}"] = x(M[m], a, b).shift(2)
G["nb_acc"] = (L(M["nb"]).diff(30) - L(M["nb"]).diff(90) / 3).shift(2); G["adr_all"] = sum(np.sign(G[f"adr_{a}_{b}"]) for a, b in ((7, 30), (7, 90), (30, 90), (30, 365)))
K = {}                                                                                                                                                      # controls: price and volume only
for a, b in ((7, 30), (7, 90), (14, 90), (30, 90), (30, 365)): K[f"vol_{a}_{b}"] = x(q, a, b).shift(1)
for n in (7, 14, 30, 60, 90): K[f"mom_{n}"] = lc.diff(n).shift(1)
K["ma20"] = (lc - L(c.rolling(20).mean())).shift(1); K["beats_btc30"] = lc.diff(30).sub(lc["BTCUSDT"].diff(30), axis=0).shift(1)
tr = {n: ((c > c.rolling(n, min_periods=n).mean()) & pd.DataFrame(np.repeat((btc > btc.rolling(100).mean()).to_numpy()[:, None], len(U), 1), c.index, U)).shift(1).fillna(False).astype(bool) & live for n in (50, 100, 200)}
print("coins", len(U), "with addresses", M["adr"].notna().any().sum(), "in trend a day", tr[100].sum(axis=1).groupby(c.index.year).mean().round(0).to_dict())
def eq(gate, cap=10, cost=.0024):
    w = gate * 1.; w = w.div(w.sum(axis=1).clip(lower=cap), axis=0); return ((w * r.fillna(0)).sum(axis=1) - cost * w.diff().abs().sum(axis=1))["2019-01-01":]
rows, Z = [], {}
for n in tr:
    z = eq(tr[n]); print(f"trend {n} no gate", st(z), yr(z), "| from 2022", st(z["2022":])); rows.append(dict(name=f"trend{n}", **st(z)))
    for k, s in list(G.items()) + list(K.items()):
        hi, lo = tr[n] & (s > 0), tr[n] & (s <= 0) & s.notna(); a, b = eq(hi), eq(lo); d = r.where(hi).mean(axis=1) - r.where(lo).mean(axis=1); d = d[(hi.sum(axis=1) > 0) & (lo.sum(axis=1) > 0)]["2019-01-01":]; wk = d.resample("W").sum(); h = "2022-06"
        rows.append(dict(name=f"trend{n}+{k}", **st(a), q=st(b)["sh"], from22=st(a["2022":])["sh"], q22=st(b["2022":])["sh"], gap_t=round(wk.mean() / wk.std() * len(wk) ** .5, 1), t1=round(wk[:h].mean() / wk[:h].std() * len(wk[:h]) ** .5, 1), t2=round(wk[h:].mean() / wk[h:].std() * len(wk[h:]) ** .5, 1), note=yr(a))); Z[f"trend{n}+{k}"] = a
t = pd.DataFrame(rows); log("trend confirmed by chain", rows); print(t[t.name.str.startswith("trend100")].drop(columns="note").to_string(index=False)); t["kind"] = np.where(t.name.str.contains("vol_|mom_|ma20|beats"), "price", np.where(t.name.str.contains(r"\+"), "chain", "none")); print(t.groupby("kind")[["cagr", "sh", "dd", "from22", "q22", "gap_t", "t1", "t2"]].median().round(2).to_string())
Z = pd.DataFrame(Z)
for lab, cols in (("chain", [k for k in Z if k.split("+")[1] in G]), ("price", [k for k in Z if k.split("+")[1] in K])):
    for kk in (1, 5): z = pd.concat([Z.loc[Z.index.year == Y, (Z.loc[Z.index.year < Y, cols].mean() / Z.loc[Z.index.year < Y, cols].std()).nlargest(kk).index].mean(axis=1) for Y in range(2021, 2027)]); print("rolling 2021 on", lab, kk, st(z), yr(z), "| from 2022", st(z["2022":]), "ex best", ex_best(z))
y = r.rolling(7).sum().shift(-6); m = tr[100]; R = pd.concat({"y": y.sub(y.where(m).mean(axis=1), axis=0).where(m), **{k: (s.where(m).rank(axis=1, pct=True) - .5) for k, s in {**{k: G[k] for k in ("adr_7_90", "tx_7_90", "adr_30_365")}, **{k: K[k] for k in ("vol_7_90", "mom_7", "mom_30", "mom_90")}}.items()}}, axis=1).stack(future_stack=True).dropna(); R = R[R.index.get_level_values(0) >= "2019-01-01"]
def fm(cols):
    b = {d: np.linalg.lstsq(np.c_[np.ones(len(f)), f[cols]], f.y, rcond=None)[0][1:] for d, f in R.groupby(level=0) if len(f) >= len(cols) + 6}; b = pd.DataFrame(b, cols).T.resample("W").mean().dropna(); return {k: (round(b[k].mean() * 1e4), round(b[k].mean() / b[k].std() * len(b) ** .5, 1), round(b[k]["2022":].mean() / b[k]["2022":].std() * len(b["2022":]) ** .5, 1)) for k in cols}, len(b)
for cols in (["adr_7_90"], ["tx_7_90"], ["adr_30_365"], ["vol_7_90"], ["adr_7_90", "vol_7_90", "mom_7", "mom_30", "mom_90"]): print("inside the trend, 7-day return in bp from lowest to highest rank, t, t from 2022:", *fm(cols))

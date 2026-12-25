"""Two harder questions about the Flow Machine gain: does it survive another pick day, and other base books? And the base rebuilt."""
from fm import *
tr = trend(); H = layers(old_live(), tr); past = {k: account([w], [BAND[k]], "2020-09-01").ret for k, w in H.items()}
FB = ROOT / "scripts/research/round19/flowbook/data"
def load(n): T = pd.read_parquet(FB / n); T.columns = [c[8:] for c in T]; return T.reindex(index=idx, columns=cols).fillna(0).astype(float)
def picks(month):
    """[(from, to, order)]: the layers ranked on the 1st of `month` of every year on all days before it."""
    cuts = [pd.Timestamp(f"{y}-{month:02d}-01", tz="UTC") for y in range(2021, 2027)]; out = []
    for i, c in enumerate(cuts):
        s = {k: v[v.index < c] for k, v in past.items()}; s = {k: v.mean() / v.std() for k, v in s.items()}; out.append((c, cuts[i + 1] if i < 5 else None, sorted(s, key=s.get, reverse=True)))
    return out
def chained(L, pk, j):
    """Weights with the band rule folded in: a list whose layer has no band keeps band 0 on its days."""
    w = np.zeros((len(idx), len(cols))); b = np.zeros(len(idx))
    for a, z, o in pk:
        i = max(idx.searchsorted(a) - 1, 0); q = None if z is None else idx.searchsorted(z) - 1; w[i:q] = L[o[j]].to_numpy()[i:q]; b[i:q] = BAND[o[j]]
    return w, b
def sim(ws, bs, start="2022-01-01"):
    k = len(ws); i0 = idx.get_loc(pd.Timestamp(start, tz="UTC")); sh = np.zeros((k, len(cols))); o = np.zeros(len(idx))
    for t in range(i0, len(idx)):
        old = sh.sum(0); g = np.stack([np.nan_to_num(w[t - 1]) * ALIVE[t] / k for w in ws]); b = np.array([x[t - 1] for x in bs])[:, None] / k
        new = np.where((np.abs(g - sh) > b) | (g == 0), g, sh); h = new.sum(0); r = h @ (RET[t] - FUND[t]) - (np.abs(h - old) * SIDE).sum(); o[t] = r; sh = new * (1 + RET[t]) / (1 + r)
    return pd.Series(o, idx).iloc[i0:]
base = load("T_blind_t2.parquet"); L = layers(base, tr); g = []
for m in range(1, 13):
    pk = picks(m); one, two = sim(*[[x] for x in chained(L, pk, 0)]), sim(*zip(*(chained(L, pk, j) for j in (0, 1)))); g.append((two - one).mean() * 36500)
    print("ranked on the 1st of month", m, "| gain a year", round(g[-1], 2), "| one", stats(one)["cagr"], stats(one)["sharpe"], stats(one)["dd"], "two", stats(two)["cagr"], stats(two)["sharpe"], stats(two)["dd"], "|", [o[:2] for *_, o in pk], flush=True)
print("mean over the 12 pick days", round(np.mean(g), 2)); pk = picks(1)
for n in ("T_blind_t1.5", "T_blind_top10", "T_blind_top20", "T_blind_allsigns", "T_grid10", "T_v2"):
    X = layers(load(n + ".parquet"), tr) ; one, two = sim(*[[x] for x in chained(X, pk, 0)]), sim(*zip(*(chained(X, pk, j) for j in (0, 1)))); d = two - one
    print(n, "gain a year", round(d.mean() * 36500, 2), "t", weekly_t(d), "one", stats(one)["cagr"], "two", stats(two)["cagr"], stats(two)["sharpe"], stats(two)["dd"], flush=True)
# the base list again, from the coin-day table of facts and each fact's own past book
Z = pd.read_parquet(FB / "zoo_gross.parquet"); Q = pd.read_parquet(FB / "long.parquet"); q17 = pd.read_parquet(ROOT / "scripts/research/round17/data/close.parquet", columns=["binance:BTCUSDT"]).index
import pyarrow.parquet as pq
names = [c[8:] for c in pq.read_schema(ROOT / "scripts/research/round17/data/close.parquet").names if c.startswith("binance:")]
day_, coin = q17[Q.d.to_numpy()], np.array(names)[Q.s.to_numpy()]; T = pd.DataFrame(0., idx, cols)
for y in range(2022, 2027):
    p = Z["2020-09-01":f"{y - 1}-12-31"].replace(0, np.nan); n = p.count(); t = (p.mean() / p.std() * n ** .5)[n > 180]; t = t[t.abs() > 2]
    c = pd.Timestamp(f"{y}-01-01", tz="UTC"); m = (day_ >= c - pd.Timedelta(days=25)) & (day_ < c + pd.Timedelta(days=366)); s = Q.loc[m, t.index].fillna(0).to_numpy() @ np.sign(t.to_numpy())
    S = pd.Series(s, pd.MultiIndex.from_arrays([day_[m], coin[m]])).unstack().reindex(index=idx, columns=cols); w = sum(legs(S.where(uni(u)), a) for a in (.1, .2, .3) for u in (40, 80, 100)) / 9
    w = sum(v * w[c - pd.Timedelta(days=25):].rolling(h, min_periods=1).mean() for h, v in {7: 1/4, 14: 1/4, 5: 1/6, 10: 1/6, 20: 1/6}.items()); a = c - pd.Timedelta(days=1); z = c + pd.DateOffset(years=1) - pd.Timedelta(days=2)
    T.loc[a:z] = w.loc[a:z]; print(y, len(t), "facts kept")
print("rebuilt base against the lab's list: mean daily gross difference", round(float((T - base)["2022":].abs().sum(axis=1).mean()), 4)); X = layers(T, tr)
for j, nm in ((1, "one"), (2, "two")): print("rebuilt base,", nm, stats(sim(*zip(*(chained(X, pk, i) for i in range(j))))))

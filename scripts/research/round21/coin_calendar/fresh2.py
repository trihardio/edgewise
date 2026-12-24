"""Control for fresh1: the same small coins 60 and 120 days after their event, spot, against half BTC half ETH. And the difference per coin."""
from cc import *
z = pd.read_parquet(D / "fresh_res.parquet"); z = z[z.lag == 0]; b, et = arr(BT)[0], arr(ET)[0]; K = (72, 168, 336); r = []
for x in z.itertuples():
    for off in (60, 120):
        a = x.ms + off * 86400000; p = None
        for v in ("bn", "kc"):
            f = D / f"ctrl/{v}_{x.cs}_{a}.csv"
            if f.exists() and f.stat().st_size: q = pd.read_csv(f, header=None).drop_duplicates(0).set_index(0).sort_index(); p = q[1] if len(q) > 60 and q[2].sum() > 20000 else None
            if p is not None: break
        if p is None or p.index[0] != a: continue
        h = int(a / 3600000 - T0.timestamp() / 3600)
        if h < 0 or h + 340 >= NH: continue
        o = dict(cs=x.cs, ms=x.ms, off=off)
        for k in K: t = p[p.index <= a + k * 3600000]; o[f"c{k}"] = np.nan if t.index[-1] < a + (k - 13) * 3600000 else t.iloc[-1] / t.iloc[0] - 1 - .5 * (b[h + k] / b[h] - 1) - .5 * (et[h + k] / et[h] - 1)
        r.append(o)
c = pd.DataFrame(r); m = c.groupby(["cs", "ms"])[[f"c{k}" for k in K]].mean().reset_index(); j = z.merge(m, on=["cs", "ms"]); t = lambda s: f"{100*s.mean():+.1f}% (median {100*s.median():+.1f}, t {s.mean()/s.std()*s.notna().sum()**.5:+.1f}, n {s.notna().sum()})"
for k in K: print(f"{k}h event", t(z[f"r{k}"]), "| other days", t(c[f"c{k}"]), "| difference per event", t(j[f"r{k}"] - j[f"c{k}"]))

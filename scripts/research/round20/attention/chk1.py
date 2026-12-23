"""Checks on the IDX engine: direction of the raw/adjusted ratio (lots), and the trades behind the big years."""
from idx3 import *
for s, d in (("BBCA", "2021-06-01"), ("BBRI", "2017-06-01"), ("UNVR", "2019-06-03")): j, t = cols.index(s), idx.searchsorted(pd.Timestamp(d)); print(s, d, "raw", RF[t, j], "adj", round(Cf[t, j], 2), "ratio", round(ratio[t, j], 3), "tick/adj", tick[t, j], flush=True)
q = np.isfinite(ratio) & un & has; print("ratio quantiles where traded", np.round(np.quantile(ratio[q], [.01, .1, .5, .9, .99]), 3))
for ev, at, th, ex, H, S in (("new250", "a3", .8, "ma20", 0, 5), ("new250", "yoy28", .8, "ma20", 0, 10)):
    x, tr, _ = sim(EV[ev] & (A[at] > th), A[at], H, S, ex, detail=True); d = pd.DataFrame(tr, columns=["a", "b", "j", "r"]); d["s"] = [cols[k] for k in d.j]; d["buy"], d["sell"] = idx[d.a], idx[d.b]; print(ev, at, len(d), "trades, win", round((d.r > 0).mean(), 2), "avg", round(d.r.mean() * 100, 2), "median", round(d.r.median() * 100, 2)); print(d.sort_values("r", ascending=False).head(10)[["s", "buy", "sell", "r"]].to_string())
    for _, z in d.sort_values("r", ascending=False).head(3).iterrows(): print(z.s, "raw path", np.round(RF[z.a:z.b + 1:max(1, (z.b - z.a) // 8), z.j]).tolist())

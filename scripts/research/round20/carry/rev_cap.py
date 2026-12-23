"""Was a loan to be had at the hour of entry? Lending rate at 00:00 and 01:00 UTC on the entry day against OKX's ceilings (100%, 200%, 365%) and its floor. Splits the replayed profit."""
import numpy as np, pandas as pd, eng as E, rev_check as C
t = pd.read_parquet(E.D / "rev_check.parquet"); a = []
for _, r in t.iterrows():
    p = {int(x["ts"]): float(x["lendingRate"]) for x in C.page("rate", r.coin, r.a)}; z = [p.get(C.ms(r.a + k * C.H), np.nan) for k in (-0, 1)]; h = np.array(list(p.values()))
    a.append((z[0], min(abs(z[1] - c) for c in (1.0, 2.0, 3.65)) < .003 or min(abs(z[0] - c) for c in (1.0, 2.0, 3.65)) < .003, np.mean(np.min(np.abs(h[:, None] - np.array([1.0, 2.0, 3.65])), 1) < .003)))
t["lend"], t["cap0"], t["capshare"] = zip(*a); t["pnl"] = t.real * t.w * 100
t["kind"] = np.where(t.cap0, "pool empty", np.where(t.lend < .05, "floor", "open")); print(t.groupby(["kind", t.a.dt.year]).agg(n=("pnl", "size"), pnl=("pnl", "sum"), net=("real", "mean"), engine=("engine", "mean")).round(3).to_string())
print("rate at entry quantiles %", t.lend.quantile([.1, .5, .9]).mul(100).round().tolist()); t.to_parquet(E.D / "rev_cap.parquet")
o = t[t.kind == "open"]; print("open only: by coin", (o.groupby("coin").pnl.sum() / o.pnl.sum()).sort_values(ascending=False).head(6).round(2).to_dict(), "best trades", o.nlargest(5, "pnl")[["coin", "a", "pnl"]].assign(a=lambda d: d.a.dt.date).round(1).values.tolist())

"""data/panel_repaired.pkl: round 19's IDX table (round19/idx52w/data/panel.pkl, same keys, days and columns) with the history before 2020 of 114 names it lacked. Checks it by year.
dead.csv: every company that left the exchange after 1 January 2020 or has not traded for 60 sessions, with dates."""
import pathlib, numpy as np, pandas as pd
D = pathlib.Path("scripts/research/round22/idx_dead/data"); W = D / "mirror/new/scripts/research/round14/w1_idx_bear/cache/panel.parquet"; CUT = pd.Timestamp("2020-01-02")
p = pd.read_pickle("scripts/research/round19/idx52w/data/panel.pkl"); idx = p["C"].index; o = pd.read_parquet(D / "names.parquet"); need = pd.read_parquet(D / "need.parquet")
k = pd.read_parquet(W, filters=[("sym", "in", ["IDX:" + c for c in need.index[need.kaggle]]), ("day", "<", CUT)]); off = pd.read_parquet(D / "official.parquet", columns=["date", "code", "prev", "close", "volume"])
k = k[(k.volume > 0) & (k.close > 0) & k.day.isin(idx)]; new = {q: p[q].copy() for q in "OHLCRV"}; ks = []; before = p["C"].notna()
for s, q in k.groupby("sym"):
    q = q.set_index("day").sort_index(); x = off[(off.code == s[4:])].sort_values("date").iloc[0]; c1 = p["C"][s].first_valid_index()
    if c1 is None: a = 1.; g = 1.                                                                     # never traded after 2019: its own level
    else: a = p["C"][s][c1] / p["R"][s][c1]; g = x.prev / q.close.iloc[-1]                            # table price per quoted rupiah; exchange reference price over the last old close
    ks.append((s[4:], round(g, 3)));
    for z, n in (("O", "open"), ("H", "high"), ("L", "low"), ("C", "close")): new[z].loc[q.index, s] = (q[n] * a * g).astype("float32")
    new["R"].loc[q.index, s] = (q.close * g).astype("float32"); new["V"].loc[q.index, s] = (q.volume / g).astype("float32")
g = pd.Series(dict(ks)); print("names added", len(g), "| old close equals the exchange's reference price", int(((g - 1).abs() < .02).sum()), "| others", g[(g - 1).abs() >= .02].to_dict())
out = {**p, **new}; assert out["C"].shape == p["C"].shape and out["C"][idx >= CUT].equals(p["C"][idx >= CUT]); pd.to_pickle(out, D / "panel.tmp"); (D / "panel.tmp").rename(D / "panel_repaired.pkl")
v = lambda m: (m["R"] * m["V"]).rolling(20, min_periods=15).mean(); lo, ln = ((v(m) >= 1e9) & (m["R"] >= 60) & m["C"].notna() for m in (p, out)); y = idx.year
t = pd.DataFrame({"names old": before.groupby(y).any().sum(axis=1), "names new": out["C"].notna().groupby(y).any().sum(axis=1), "tradable old/day": lo.sum(axis=1).groupby(y).mean().round(1), "tradable new/day": ln.sum(axis=1).groupby(y).mean().round(1)})
r = out["C"].ffill().pct_change(); add = ["IDX:" + c for c in g.index]; t["jumps>40% in new"] = (r[add].abs() > .4).groupby(y).sum().sum(axis=1); f = (out["H"] == out["L"]) & out["C"].notna(); t["flat share new"] = (f[add].sum(axis=1).groupby(y).sum() / out["C"][add].notna().sum(axis=1).groupby(y).sum()).round(2); t["flat share old"] = (((p["H"] == p["L"]) & before).sum(axis=1).groupby(y).sum() / before.sum(axis=1).groupby(y).sum()).round(2)
print(t["2004":].to_string() if isinstance(t.index[0], str) else t[t.index >= 2004].to_string()); t.to_csv(D.parent / "coverage_by_year.csv")

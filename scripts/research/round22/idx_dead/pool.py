"""The bias for somebody who picks at random: equal money in every tradable stock (Rp 1 bn a day, price 60 or more), old against repaired table, no costs; and by later fate in 2020-26."""
import numpy as np, pandas as pd, pathlib
D = pathlib.Path("scripts/research/round22/idx_dead/data"); o = pd.read_parquet(D / "names.parquet"); end = o["last"].max(); gone = set(o.index[(o["last"] < end) | (o["lt"] < end - pd.Timedelta(days=90))]); need = pd.read_parquet(D / "need.parquet"); rep = set(need.index[need.kaggle]); out = {}
for v, f in (("old", "scripts/research/round19/idx52w/data/panel.pkl"), ("repaired", D / "panel_repaired.pkl")):
    p = pd.read_pickle(f); C = p["C"]; val = (p["R"] * p["V"]).fillna(0).rolling(20, min_periods=15).mean(); u = ((val >= 1e9) & (p["R"] >= 60) & C.notna()).shift(1, fill_value=False).to_numpy(); r = C.ffill(limit=60).pct_change(fill_method=None).clip(-.5, 1).to_numpy(); ok = u & np.isfinite(r); cols = [c[4:] for c in C.columns]; y = C.index
    s = {"all": np.ones(len(cols), bool), "never died": ~np.isin(cols, list(gone)), "later died or froze": np.isin(cols, list(gone)), "repaired names": np.isin(cols, list(rep))}
    for n, m in s.items(): w = ok & m; out[f"{v} | {n}"] = pd.Series(np.where(w, r, 0).sum(1) / np.maximum(w.sum(1), 1), y)
t = pd.DataFrame(out); X = pd.read_pickle("scripts/research/round19/idx52w/data/panel.pkl")["X"].pct_change(); t["IHSG, no dividends"] = X; g = lambda a, b: (100 * ((1 + t[a:b].fillna(0)).prod() ** (242 / len(t[a:b])) - 1)).round(1)
z = pd.DataFrame({"2011-19": g("2011", "2019"), "2020-26": g("2020", "2026"), "2011-26": g("2011", "2026")}); print(z.to_string()); z.to_csv(D.parent / "pool.csv")

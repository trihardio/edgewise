"""How often would each account's own stop rule (percent under the peak, then closed for good) end a book that earns its plan, and one that earns nothing, within a year?"""
import env, numpy as np, pandas as pd
import pass_drop as pd_, accounts as ac
H = {"crypto-flow-book-v2": 20., "crypto-flow-machine": 20., "crypto-ml-book": 20., "crypto-winner-picker": 20.}
u = pd_.block_days(np.random.default_rng(5))[:3000]; rows = []
B = pd_.prepare(); R = ac.load()
for k, r in R.items():
    if k == "crypto-hlp-vault": r = r["2025":]
    r = r[(r.index >= "2016") & (r.index <= "2026-12-21")].asfreq("D").fillna(0).to_numpy()[-pd_.HIST:]; h = H.get(k) or pd_.T[k]["halt"]; out = []
    for m in (B[k]["plan"], 0.0):
        v = np.log1p(np.clip(r - r.mean() + m / 365.25, -.95, None))[::-1]; e = np.cumsum(v[u % len(v)], axis=1); e = np.c_[np.zeros(len(e)), e]
        out.append(100 * (1 - np.exp((e - np.maximum.accumulate(e, axis=1)).min(axis=1)) >= h / 100).mean())
    rows.append((k, h, pd_.T[k]["dd"], *out))
t = pd.DataFrame(rows, columns=["account", "stop", "tested_fall", "planned_hit_pct", "no_edge_hit_pct"]).sort_values("planned_hit_pct", ascending=False); t.round(1).to_csv(env.HERE / "stops.csv", index=False); print(t.head(26).round(1).to_csv(sep=" ", index=False)); print("over 10%:", (t.planned_hit_pct > 10).sum(), "never (under 1% even without an edge):", (t.no_edge_hit_pct < 1).sum())

"""Map 1: who trades. Foreign flow by horizon and size, nego blocks, share issuance, ticket size."""
import numpy as np, pandas as pd, panel, lib
m = panel.load(); val = m["value"].fillna(0); net = ((m["fbuy"] - m["fsell"]) * m["close"]).where(m["traded"]).fillna(0); mc = m["listed"] * m["close"].ffill(); S = {}
for n in (5, 20, 60, 120): S[f"fnet_val{n}"] = net.rolling(n).sum() / val.rolling(n).sum(); S[f"fnet_mc{n}"] = net.rolling(n).sum() / mc
fsh = (m["fbuy"] + m["fsell"]) * m["close"] / 2; S["fshare60"] = fsh.fillna(0).rolling(60).sum() / val.rolling(60).sum()
S["fshare_chg"] = S["fshare60"] - S["fshare60"].shift(60)
tk = (val.rolling(20).sum() / m["freq"].fillna(0).rolling(20).sum()).replace(np.inf, np.nan); S["ticket"] = tk; S["ticket_chg"] = tk / tk.shift(60)
nr = m["nr_value"].fillna(0); S["nego20_mc"] = nr.rolling(20).sum() / mc; S["nego60_val"] = nr.rolling(60).sum() / val.rolling(60).sum()
npx = (m["nr_value"] / m["nr_volume"]).where(m["nr_volume"] > 0) / m["close"] - 1; big = nr / mc > .002; S["negoprem20"] = npx.where(big).clip(-.5, .5).ffill(limit=20)
S["issue244"] = -np.log(m["listed"].ffill() / m["listed"].ffill().shift(244)); S["mom120"] = m["C"] / m["C"].shift(120) - 1; S["rev20"] = m["C"] / m["C"].shift(20) - 1
S["fprice_div20"] = S["fnet_val20"].rank(axis=1, pct=True) - S["rev20"].rank(axis=1, pct=True)
out = []
for i, (k, s) in enumerate(S.items()): out.append(lib.smap(m, s, k, pr=False))
d = pd.concat(out); d.to_csv(lib.panel.D / "s1.csv", index=False); print(d.drop(columns=["q2", "q3", "q4", "days"]).round(1).to_string(index=False))

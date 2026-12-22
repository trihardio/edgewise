"""N7: rights ex-dates (the exchange cuts its reference price without a split) and later listings of new shares, 2020-2024.
Buy the close of the session after the event. Excess over the equal-weight Rp 1 bn+ tier. Odd and even quarters apart."""
from xlib import *
m = load(); TR, idx, fac, lst = m["TR"], m["TR"].index, m["fac"], m["listed"]
act = m["v20"].shift(1) >= 1e9; u = m["all"]
base = {h: 100 * (TR.shift(-1 - h) / TR.shift(-1) - 1).where(u).mean(axis=1) for h in (5, 20, 40, 60)}
ls = lst.ffill(limit=5)
E = []
for i, j in zip(*np.where(((fac < .985) & act).to_numpy())):
    if i < 21: continue
    k = float(fac.iat[i, j]); inv = 1 / k; g = float(ls.iloc[min(i + 5, len(idx) - 1), j] / ls.iloc[i - 1, j]) if ls.iloc[i - 1, j] > 0 else np.nan
    if abs(g - inv) / inv < .03 or abs(inv - round(inv)) < .02 and inv > 1.5: continue            # split or bonus: shares grow by the same ratio at once
    later = ls.iloc[min(i + 45, len(idx) - 1), j] / ls.iloc[i - 1, j]
    E.append(("ex_rights", i, j, k, later))
gr = (ls / ls.shift(1)) * fac                                                                      # share growth beyond the split ratio
for i, j in zip(*np.where(((gr > 1.05) & act).to_numpy())):
    if i > 21 and abs(fac.iat[i, j] - 1) < .01: E.append(("new_shares", i, j, 1.0, float(gr.iat[i, j])))
rows = []
for kind, i, j, k, g in E:
    r = dict(kind=kind, day=idx[i], code=TR.columns[j], factor=round(k, 3), growth=round(float(g), 3), pre20=100 * (TR.iat[i - 1, j] / TR.iat[i - 21, j] - 1))
    for h in base:
        if i + 1 + h < len(idx): a = 100 * (TR.iat[i + 1 + h, j] / TR.iat[i + 1, j] - 1); r[f"a{h}"] = a; r[f"x{h}"] = a - base[h].iloc[i]
    rows.append(r)
D = pd.DataFrame(rows).sort_values("day"); D.to_csv("out/n7_rights.csv", index=False)
for kind, g in D.groupby("kind"):
    o = odd(g.day)
    for h in base: z = g[f"x{h}"].dropna(); print(f"{kind:10s} h{h:2d} n {len(z):3d} abs {g[f'a{h}'].mean():+.2f} excess {z.mean():+.2f} t {z.mean() / z.std() * len(z) ** .5:+.1f} med {z.median():+.2f} odd {g[f'x{h}'][o].mean():+.2f} even {g[f'x{h}'][~o].mean():+.2f} win {(g[f'a{h}'] > 1.4).mean():.2f}")
print(D[D.kind == "ex_rights"].tail(8)[["day", "code", "factor", "growth"]].to_string(index=False))

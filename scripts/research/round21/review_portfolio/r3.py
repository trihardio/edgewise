"""Corrected list books (paper book + what the list itself added), then the accounts: step by step, costs, monthly resets, leave-one-out, crash weeks."""
from panel import *
R = pd.read_parquet(H / "R.parquet"); d = R21 / "vetoes/data"; X2 = {}
for a, l, b, new, sh in (("flow", "flowlist", "flow2", "flowc", 0), ("lean", "leanlist", "lean", "leanc", 1)):
    x = pd.read_parquet(d / f"coinf_{a}.parquet"); x.index = pd.DatetimeIndex(x.index).tz_localize(None).normalize() + pd.Timedelta(days=sh); q = x["base|1"].reindex(R.index)
    g = (R[l] - q)["2024":].dropna(); print(a, "corr list/no list after the shift", round(R[l].corr(q), 4), "gain points by year", (100 * g.groupby(g.index.year).sum()).round(1).tolist())
    R[new] = R[b].add(g, fill_value=0).where(R[b].notna()); PLACE[new] = "cr"; X2[new] = float((x["base|1"] - x["base|2"]).loc["2024":].mean() * 365); print("  corrected", stats(R[new]["2024":END]), "lab", stats(R[l]["2024":END]), "extra a year at 2x costs", round(100 * X2[new], 1))
R.to_parquet(H / "Rc.parquet")
import panel; W0 = weights
def wt(R, y, menu, cap, fc, fu):                                         # round 18 stand-in for Flow Book in January 2022
    r = R.copy() if "flowc" not in menu else R.assign(flow2=R.flowc); n = ["flow2" if k == "flowc" else k for k in menu]; w, m = W0(r, y, n, cap, fc, fu); return w.rename({"flow2": "flowc"} if "flowc" in menu else {}), m
C6 = ["flowc", "leanc", "vote", "nthree", "engineA", "fasth"]; f = lambda s: (float(s["yr"]), float(s["sr"]), float(s["dd"]), s["years"])
def monthly(R, menu, cap, fc, fu):
    cur, prev, out = 1., None, []
    for y in range(2022, 2027):
        w, m = wt(R, y, menu, cap, fc, fu); r = R.loc[f"{y}-01-01":min(pd.Timestamp(f"{y}-12-31"), END), w.index].fillna(0); tot = 0.
        for p in m.index:
            b = [n for n in w.index if PLACE[n] == p]; pot, v, st = m[p], [], None
            for _, q in r[b].groupby(r.index.month):
                s = w[b] / m[p] * pot; cost = 0 if st is None else (s - st).abs().sum() * {"cr": .0015, "id": .005, "us": .002}[p]; e = (1 + q).cumprod(); u = pot - cost + ((e - 1) * s).sum(axis=1) - (pot * (fu - 1) * .055 / 365 * np.arange(1, len(q) + 1) if p == "us" else 0); v.append(u); pot = max(u.iloc[-1], 0); st = e.iloc[-1] * s
            tot = tot + pd.concat(v)
        t = tot + 1 - m.sum(); out.append(cur * t); cur = out[-1].iloc[-1]
    v = pd.concat(out); return v / v.shift(1).fillna(1.) - 1
drag = dict(X2)
for n, k in (("vote", .284), ("nthree", .30), ("engineA", .206), ("fasth", .173)): s = one(F[n]); drag[n] = np.log1p(s).mean() * 365 - np.log1p(k)
print("drag at 2x", {k: round(100 * v, 1) for k, v in drag.items()}); R2 = R.copy()
for n, v in drag.items(): R2[n] = R2[n] - v / 365
for a, (_, cap, fc, fu) in ACC.items():
    print("\n==", a); go = lambda mn, r=R: f(stats(run(r, mn, cap, fc, fu, W=wt))); print(" round 20 books", go(O6)); print(" lab's lists, old filing", go(["flowv", "leanv", "vote", "nthree", "engineA", "filing"])); print(" corrected lists, old filing", go(C6[:5] + ["filing"])); print(" lab, all", go(F6)); x = run(R, C6, cap, fc, fu, W=wt); print(" CORRECTED, all", f(stats(x)))
    w, m = wt(R, 2027, C6, cap, fc, fu); print(" units 2027", w.round(3).to_dict(), m.round(3).to_dict()); print(" fast without hedge", go(C6[:5] + ["fast"])); print(" 2x costs", go(C6, R2)); print(" monthly paid resets", f(stats(monthly(R, C6, cap, fc, fu)))); k = x.index.year != 2025; print(" without 2025", round(100 * ((1 + x[k]).prod() ** (365 / k.sum()) - 1), 1))
    print(" leave one out", {q: go([z for z in C6 if z != q])[:3] for q in C6}); x.rename("ret").rename_axis("date").to_csv(H / f"returns_{a}_corrected.csv", float_format="%.8f")
Y = R[C6].rolling(5).sum().iloc[::5]["2022":END]; print("\nweekly corr 2022-26\n", Y.corr().round(2).to_string()); print("worst tenth of weeks of each book, mean % of the others"); print(pd.DataFrame({n: 100 * Y[Y[n] <= Y[n].quantile(.1)].mean() for n in C6}).T.round(1).to_string())
print("20 Feb-31 Mar 2020", (100 * ((1 + R.loc["2020-02-20":"2020-03-31", ["vote", "nthree", "engineA", "fasth", "fast"]]).prod() - 1)).round(0).to_dict()); print("10-13 Oct 2025", (100 * ((1 + R.loc["2025-10-10":"2025-10-13", C6]).prod() - 1)).round(1).to_dict())

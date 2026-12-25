"""Final figures of the claim: many random draws, calendar years, green days, return files (the account at 1x and at 2x crypto size)."""
import port; from port import *; H = Path(__file__).resolve().parent; K = dict(net=.866, keep=.5, cash=.036); o = []
for fc in (1., 2., 2.5):
    g = []
    for s in range(11, 31, 2): b, r = account(fc=min(fc, 2.), seeds=(s, s + 1)), account(fc=fc, seeds=(s, s + 1), **K); n = account(fc=fc, seeds=(s, s + 1), net=.866, keep=.5); g.append((added(r, b), added(n, b), r["plan"], r["bad"], b["plan"], b["bad"], added(r, b, "plan2")))
    g = np.array(g); print(f"{fc}x, 10 pairs of draws: added mean {g[:,0].mean():.1f} ({g[:,0].min():.1f} to {g[:,0].max():.1f}), without the bills {g[:,1].mean():.1f}, with double costs in the plan {g[:,6].mean():.1f} | plan {g[:,4].mean():.1f} to {g[:,2].mean():.1f}, bad case {g[:,5].mean():.1f} to {g[:,3].mean():.1f}")
    w, mm = alloc(port._R, 2027, N6, C40, fc, 1.); add = .036 * .5 * mm["cr"]; x, x2 = r["x"] + add / 365 - .0002 * mm["cr"] / 365, r["x2s"] + add / 365 - .0004 * mm["cr"] / 365; pd.DataFrame(dict(date=x.index.date, ret=x)).to_csv(H / f"returns_half_off_{fc:g}x.csv", index=False); print(fc, "tested", summ(x), "2x costs", summ(x2), colours(x)); print("without the rule", summ(b["x"])); print("largest coin money moved", round(float(mm["cr"]), 2))

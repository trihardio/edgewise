"""R-D clock premium: BTC/ETH equal weight, entry hour x hold, and weekday x hold. Design only. Kill: < 0.28% in either half."""
import hx
import pandas as pd

P = {k: v[list(hx.MAJ)] for k, v in hx.load(fields=("open", "close", "fund")).items()}
rows = []
for h in (1, 2, 4, 8, 12, 24, 48):
    y = hx.fwd(P, h).mean(axis=1)[hx.START:].dropna() * 100
    ent = y.index + pd.Timedelta(hours=1)          # entry time = open of the next bar
    o = hx.odd(y.index)
    cells = {f"hour{k:02d}": ent.hour == k for k in range(24)}
    cells |= {f"dow{k}_00h": (ent.dayofweek == k) & (ent.hour == 0) for k in range(7)}
    for nm, m in cells.items():
        a, b = y[m & o], y[m & ~o]
        rows.append((nm, h, len(a) + len(b), a.mean(), b.mean(), hx.tw(y[m]), y[o].mean(), y[~o].mean(),
                     " ".join(f"{v:+.2f}" for v in y[m].groupby(y[m].index.year).mean())))
t = pd.DataFrame(rows, columns="cell hold n odd even t base_odd base_even by_year".split())
t.to_csv(hx.HERE / "out/clock.csv", index=False)
s = t[(t.odd * t.even > 0)].assign(worst=lambda d: d[["odd", "even"]].abs().min(axis=1))
print("cells", len(t), "pass 0.28% both halves:", int((s.worst >= .28).sum()))
print(s.sort_values("worst", ascending=False).head(18).round(2).to_csv(index=False, sep=" "))

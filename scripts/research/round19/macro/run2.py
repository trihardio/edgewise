import numpy as np, pandas as pd, lib as L, rules, roll, pickle, warnings; warnings.filterwarnings("ignore")
m, p = L.load(); b = L.Book(m, p); R = rules.build(b)
R.pop("trend_lowvol")
F = {n: (b.norm(f) if n != "long" else f).astype("float32") for n, f in R.items()}
Y = pd.DataFrame({n: b.run(f) for n, f in F.items()}); Y.to_parquet(L.D / "Y2.parquet")
print(f"{'':22s} " + " ".join(f"{a[0]:>6s}" for a in L.PER) + "  00-24   2x")
eq = [c for c in Y if c.startswith(("ewmac8","ewmac16","ewmac32","ewmac64","brk40","brk80","brk160","brk320","tsm252","carry"))]
keep = {}
for how in ("equal_pos", "sharpe", "best5", "best1", "mv"):
    f, h = roll.combine(b, F, Y, how); w = b.weights(f.notna()); pos = f * w
    if how in ("mv", "sharpe"): print(how, 2010, h[2010].round(2).sort_values(ascending=False).head(7).to_dict())
    for nm, q in (("plain", pos), ("smooth5", pos.ewm(span=5).mean()), ("smooth20", pos.ewm(span=20).mean()), ("arp", roll.decorrelate(b, pos).ewm(span=5).mean())):
        y = roll.runpos(b, q); y2 = roll.runpos(b, q, k=2); keep[how + "_" + nm] = y
        print(f"{how+' '+nm:22s} {L.row(y)} {L.sr(y['2000':]):6.2f} {L.sr(y2['2000':]):5.2f}")
pd.DataFrame(keep).to_parquet(L.D / "Yroll2.parquet")

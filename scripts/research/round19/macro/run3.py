import numpy as np, pandas as pd, lib as L, rules, roll, warnings; warnings.filterwarnings("ignore")
m, p = L.load(); b = L.Book(m, p); R = rules.build(b); R.pop("trend_lowvol")
F = {n: (b.norm(f) if n != "long" else f).astype("float32") for n, f in R.items()}
Y = pd.read_parquet(L.D / "Y2.parquet")
L.log([L.trial("rule", n, Y[n]) for n in Y] + [L.trial("spread", n, y) for n, y in pd.read_parquet(L.D / "Yspr.parquet").items()] + [L.trial("roll", n, y) for n, y in pd.read_parquet(L.D / "Yroll2.parquet").items()])
rows = []; keep = {}
def show(n, q, lag=2):
    y = roll.runpos(b, q, lag=lag); keep[n] = y; rows.append(L.trial("roll3", n, y))
    print(f"{n:26s} {L.row(y)} {L.sr(y['2000':]):6.2f} {L.sr(roll.runpos(b, q, k=2, lag=lag)['2000':]):5.2f}", flush=True)
f, h = roll.combine(b, F, Y, "mv"); w = b.weights(f.notna()); pos = f * w
f.to_parquet(L.D / "f_mv.parquet")
for look in (250, 1000):
    for sh in (.3, .7): show(f"arp look{look} sh{sh}", roll.decorrelate(b, pos, shrink=sh, look=look).ewm(span=5).mean())
show("arp full inverse", roll.decorrelate(b, pos, power=1.0).ewm(span=5).mean())
# equal weight per market instead of per class, letting C handle it
pe = f.div(f.notna().sum(axis=1), axis=0); show("market-equal", pe.ewm(span=5).mean()); show("market-equal arp", roll.decorrelate(b, pe).ewm(span=5).mean())
base = roll.decorrelate(b, pos).ewm(span=5).mean(); show("base arp lag1", base, lag=1); show("base arp lag3", base, lag=3)
# per class rule weights, half pooled
f2 = f * np.nan
for c in m.cls.unique():
    i = m.index[m.cls == c]; one = pd.DataFrame(0.0, b.px.index, m.index); one[i] = 1.0
    Yc = pd.DataFrame({n: b.run(x.where(one > 0)) for n, x in F.items()}); fc, _ = roll.combine(b, F, Yc.replace(0, np.nan), "mv"); f2[i] = fc[i]
fb = (f.fillna(0) + f2.fillna(0)) / 2; fb = fb.where(f.notna())
for n, x in (("per-class rules", f2.where(f.notna()).fillna(0)), ("half pooled half class", fb)):
    show(n, (x * w).ewm(span=5).mean()); show(n + " arp", roll.decorrelate(b, x * w).ewm(span=5).mean())
fb.to_parquet(L.D / "f_half.parquet")
# vol attenuation: smaller when own vol is high against its history
vr = (b.vol / b.vol.rolling(2520, min_periods=500).mean()); q = vr.expanding(500).rank(pct=True); att = (1.5 - q).fillna(1).ewm(span=10).mean()
show("vol attenuation arp", roll.decorrelate(b, pos * att).ewm(span=5).mean())
L.log(rows); pd.DataFrame(keep).to_parquet(L.D / "Yroll3.parquet")

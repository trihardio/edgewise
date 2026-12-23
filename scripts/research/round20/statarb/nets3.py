from nets import *
for m in (14, 20, 28):
    for H in (4, 16, 48): line("net deep", f"m{m} H{H/4}h top100", *net(1, m, H, ret=True))
q = E0[(E0.sd == -1) & ~E0.meme & (E0.move >= 7)]; print("sells m7 by market state: share of fills in bars with n>5, mean 1h/4h")
from s1 import pnl
a = pick(-1, 7, 100); e = E0.iloc[a]; p = P0[a]; x1, x4 = pnl(e, p, 7, 3, -1), pnl(e, p, 7, 15, -1)
for f in ("alt4", "alt96", "alt1"):
    c = [-.1, -.05, -.02, 0, .02, .05, .1] if f == "alt96" else [-.03, -.015, -.005, 0, .005, .015, .03]; b = np.digitize(e[f], c)
    print(f, " | ".join(f"{(['<']+c)[j]}: n{(b == j).sum()} n>5 {(e.n[b == j] > 5).mean()*100:.0f}% {x1[b == j].mean()*1e4:.0f}/{x4[b == j].mean()*1e4:.0f}" for j in range(8) if (b == j).sum() > 30))
A = np.load(D/"alt15.npy"); va = np.sqrt(pd.Series(A**2).rolling(96).mean()).to_numpy(); vb = pd.Series(va).rolling(96*30, min_periods=2000).median().to_numpy(); calm = va/vb; cc = calm[e.t-1]
b = np.digitize(cc, [.7, 1, 1.3, 1.7, 2.5]); print("market vol 24h / 30d median", " | ".join(f"{([0,.7,1,1.3,1.7,2.5])[j]}: n{(b == j).sum()} n>5 {(e.n[b == j] > 5).mean()*100:.0f}% {x1[b == j].mean()*1e4:.0f}/{x4[b == j].mean()*1e4:.0f}" for j in range(6)))
np.save(D/"calm15.npy", calm)
C0 = np.nan_to_num(calm[E0.t-1], nan=9)
for lab, k in (("all", np.ones(len(E0), bool)), ("calm<1", C0 < 1), ("calm<1.3", C0 < 1.3), ("calm<1.3 & alt96>-2%", (C0 < 1.3) & (E0.alt96 > -.02).to_numpy()), ("|alt4|<1% calm<1.3", (C0 < 1.3) & (E0.alt4.abs() < .01).to_numpy())):
    for m, H in ((5, 4), (7, 4), (7, 16), (10, 4), (10, 16)): line("net sell", f"{lab} m{m} H{H/4}h", *net(-1, m, H, q=k, ret=True))

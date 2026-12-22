"""192 versions, yearly best 20 by net Sharpe since 2021-07-15, rescaled to gross 1."""
import sys
from sim import *
SL = [(1,100),(1,150),(21,100),(41,120),(41,150),(61,150),(61,200),(81,200)]
tag = sys.argv[1] if len(sys.argv) > 1 else ""
i0 = days.get_loc(pd.Timestamp("2021-07-15", tz="UTC")); y0 = days.get_loc(pd.Timestamp("2022-01-01", tz="UTC"))
names, nets = [], []
for s in SL:
    A = np.load(f"{D}W_{s[0]}_{s[1]}{tag}.npy", mmap_mode="r")
    for j in range(24):
        nets.append(run(A[j])); names.append(f"{s[0]}-{s[1]}|{(7,14,28)[j//8]}|{['mean','soft2','ridge3','ridge10','ridge30','rff10','rff100','rff1000'][j%8]}")
N = np.array(nets); sh = lambda a: a.mean(1) / a.std(1) * 365 ** .5
print("version Sharpe 2022+: median %.2f min %.2f max %.2f" % tuple(np.percentile(sh(N[:, y0:]), [50, 0, 100])))
Wc = np.zeros(RET.shape, "float32"); Wa = np.zeros_like(Wc); picks = {}
for y in range(2022, 2027):
    a = days.get_loc(pd.Timestamp(f"{y}-01-01", tz="UTC")); b = min(len(days), a + (366 if y % 4 == 0 else 365))
    best = np.argsort(-sh(N[:, i0:a]))[:20]; picks[y] = [names[k] for k in best]
    print(y, "best past Sharpe %.2f"%np.nanmax(sh(N[:, i0:a])), pd.Series([n.split('|')[2] for n in picks[y]]).value_counts().to_dict(), pd.Series([n.split('|')[0] for n in picks[y]]).value_counts().to_dict())
    for si, s in enumerate(SL):
        A = np.load(f"{D}W_{s[0]}_{s[1]}{tag}.npy", mmap_mode="r")
        for k in best:
            if k // 24 == si: Wc[a:b] += A[k % 24, a:b]
        for j in range(24): Wa[a:b] += A[j, a:b]
g = lambda w: w / (np.abs(w).sum(1, keepdims=True) + 1e-12)
ix = days[y0:]
for nm, w in (("chooser", g(Wc)), ("average", g(Wa))):
    np.save(f"{D}F_{nm}{tag}.npy", w); r = run(w)[y0:]
    pd.Series(r, ix.strftime("%Y-%m-%d"), name="ret").rename_axis("date").to_csv(f"{chr(100)}ata/ext/" * (D != "data/") + f"rebuilt_book_{nm}{tag}.csv")
    px, fu, c = (z[y0:] for z in run(w, parts=True)); pos = w[y0:]
    print(nm, stat(r, ix), "2x", stat(run(w, 2)[y0:], ix)["cagr"], "| price %.1f fund %.1f cost %.1f %%/yr" % tuple(100*z.mean()*365 for z in (px,fu,c)))
    if len(days) > 2526:
        d = run(w)[2526:]; k = RET.where(RANK.shift(1) <= 100).mean(axis=1).to_numpy()[2526:]; z = pd.Series(run(w)[y0:2526]).rolling(21).sum()
        px, fu, c = (q[2526:].sum() * 100 for q in run(w, parts=True))
        print(f"   DECEMBER 1-21 {nm}: {100*(np.prod(1+d)-1):+.2f}% (price {px:+.2f} fund {fu:+.2f} cost {c:+.2f}), market {100*(np.prod(1+k)-1):+.1f}%, share of old 21-day windows worse {(z < d.sum()).mean():.2f}")

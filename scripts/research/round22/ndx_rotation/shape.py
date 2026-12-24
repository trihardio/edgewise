"""Other shapes of the lead. (1) own a member only while its strength is extraordinary, the rest in QQQ; (2) what the night and the day earn in the strongest names; (3) half size over earnings; (4) QQQ core."""
from book import *
from final import atleast
W = np.load(D / "final_D.npz")["W"]; r, _, _ = trade(W); line("QQQ", qqq); line("Strongest Few", r); QX = np.cumsum(np.log1p(qqq)); q126 = np.r_[np.zeros(126), QX[126:] - QX[:-126]]
def lin(nm, r): a, b, s = (stats(r, *span(*k)) for k in ((2011, 2018), (2019, 2026), (2011, 2026))); print(f"{nm:44s} {s['cagr']:5.1f}% sh {s['sh']:.2f} dd {s['dd']:.0f} al {s['alpha']:.1f} t {s['t']:.1f} over {s['over']:.1f} | a {a['over']:.1f} b {b['over']:.1f}", flush=True); return s
print("(1) from 2011"); lin("QQQ", qqq); out = []
for nm, S, ths in (("6 months over QQQ", F("r126") - q126[:, None], (.2, .3, .4, .5, .7)), ("5 months, last month left out, over QQQ", F("r126_21") - np.r_[np.zeros(21), q126[:-21]][:, None], (.2, .3, .4, .5, .7)), ("own swings (r126 / swing)", F("sr126"), (1., 1.5, 2., 2.5))):
    for th in ths:
        for ex in (1., .5):          # leave when strength falls under half the entry level
            on = np.zeros((T, K), bool); cur = np.zeros(K, bool)
            for t in range(T): s = np.nan_to_num(S[t], nan=-9); cur = M[t] & ((s > th) | (cur & (s > th * ex))); on[t] = cur
            for cap in (.2,):
                n = on.sum(1); w = np.where(on, np.minimum(cap, 1 / np.maximum(n, 1))[:, None], 0); H5 = np.zeros((T, K))
                for o in range(5): ix = np.maximum(o + (np.arange(T) - o) // 5 * 5, 0); H5 += w[ix] / 5          # one weekday a tranche, weights reset weekly
                rest = 1 - H5.sum(1); hh = np.vstack([np.zeros((2, K)), H5[:-2]]); rr = np.r_[0, 0, rest[:-2]]; ret = (hh * R).sum(1) + rr * qqq - COST * (np.abs(np.diff(hh, axis=0, prepend=0)).sum(1) + np.abs(np.diff(rr, prepend=0))); s = lin(f"{nm} > {th} leave {ex:.1f}, names {n[252:].mean():.1f}", ret); out.append(s["t"])
log("extraordinary strength only", len(out), "3 measures, 4 to 5 levels, 2 exits, rest in QQQ", "see NOTES")
print("(2) night and day"); h = np.vstack([np.zeros((1, K)), W[:-1]]); a, b = span(2014, 2026); opn = z["O"].astype("f8"); ok = np.isfinite(opn) & (opn > .5) & (opn < 2); on = np.where(ok, (1 + R) * np.where(ok, opn, 1) - 1, 0); dy = np.where(ok, 1 / np.where(ok, opn, 1) - 1, 0); hh = np.vstack([np.zeros((2, K)), W[:-2]])
for nm, x in (("night", on), ("day", dy)): s = (hh * x).sum(1)[a:b]; print(nm, f"{25200 * s.mean():.1f} points a year, sharpe {s.mean() / s.std() * 252 ** .5:.2f}, first half {25200 * s[:len(s) // 2].mean():.1f}, second {25200 * s[len(s) // 2:].mean():.1f}")
print("(3) earnings"); age = F("eage"); near = np.nan_to_num(age, nan=99) <= 0; e_day = (hh * np.where(near, R - qqq[:, None], 0)).sum(1)[a:b]; oth = (hh * np.where(near, 0, R - qqq[:, None])).sum(1)[a:b]; print(f"first session after the notice: {25200 * e_day.mean():.1f} points a year over QQQ (sd {100 * e_day.std() * 252 ** .5:.0f}), all other days {25200 * oth.mean():.1f} (sd {100 * oth.std() * 252 ** .5:.0f})")
print("(4) core"); 
for c in (.3, .5, .7): line(f"{100 * c:.0f}% Strongest Few, rest QQQ", c * r + (1 - c) * qqq)

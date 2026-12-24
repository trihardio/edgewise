"""Step 7: which moonshot fits the margin rules. Rule written before the run: most planned growth with a chance of losing half of 2% or less, crypto positions 3x or less at the peak, US margin (3x funds 90%, small caps 50%, short 30%) over 100% on 5% of days or fewer."""
from mix22 import *
R, R2, T, D = data(); fd = np.load(R22 / "review_us_books_2/data/fd1.npz"); v = fd["l_vL"][-len(pd.read_csv(R22 / "review_us_books_2/returns_filing_drift_fresh_hedged_rebuilt.csv")):][-1244:]; rows = []
def us(w, m): q = w.get("engineA", 0.) / m["us"] * .9 + w.get(FN, 0.) / m["us"] * v * .8 if m["us"] > 0 else 0 * v; return round(100 * float((q > 1).mean()), 1)
sw = lambda a, *b: [x for x in N6 if x not in a] + list(b); C60 = dict(cr=.6, id=.4, us=.4)
for n, mn in (("six", N6), ("no Vote", sw(["vote_new1"])), ("Leaders Five for Vote", sw(["vote_new1"], "pyramid_r")), ("no engine A", sw(["engineA"])), ("no Vote, no engine A", sw(["vote_new1", "engineA"])), ("no Neural Three", sw(["three_new"]))):
    for cap, c in ((C40, "50/40/40"), (C60, "60/40/40")):
        for fc in (2., 2.25, 2.5):
            for fu in (1., 1.25, 1.5):
                w, m = alloc(R, 2027, mn, cap, fc, fu); g, u = gross(w, m), us(w, m)
                if g > 3 or u > 5: continue
                if cap is C60 and m["cr"] < .5: continue                                    # same as the first cap
                r = row(R, R2, D, T, n, mn, cap, fc, fu); rows.append({k: r[k] for k in ("name", "fc", "fu", "money", "gross", "yr", "sr", "dd", "wm", "x2", "plan", "bad", "wmbad", "half", "h_yr", "h_half")} | dict(caps=c, us_over=u))
q = pd.DataFrame(rows).sort_values("plan", ascending=False); q.to_csv(P / "moonshot.csv", index=False); print(q.to_string(index=False))

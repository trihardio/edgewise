"""Split run-up with what was known: first split title (plan), buy N sessions later, sell at the last cum-date close (the schedule is published 4-5 sessions ahead)."""
import ix, pandas as pd, numpy as np
from ix_ann_map import x
m = ix.load(); D = m["C"].index; T = x["T"]; cols = {c: j for j, c in enumerate(m["C"].columns)}; O, C, tr, lu, V, A = (m[k].values for k in ("O", "C", "traded", "lock_up", "val20", "adj")); mk = np.concatenate([[1], np.cumprod(1 + m["mkt"].values)])
f = m["fac"].stack(); f = f[f <= .67].reset_index(); f.columns = ["d", "code", "fac"]; ex = {c: D.get_indexer(g.d) for c, g in f.groupby("code")}
q = x[T.str.contains(r"stock ?split|pemecahan (nilai nominal )?saham|pemecahan nilai nominal|perubahan nominal saham") & ~T.str.contains("reverse|penggabungan")].sort_values("t"); q = q[~(q.groupby("code").t.diff() < pd.Timedelta("120D"))]
def ev(wait, minval=5e8, cap=60, use_ex=True):
    R = []
    for r in q.itertuples():
        if r.code not in cols: continue
        j = cols[r.code]; i0 = D.searchsorted(r.t.normalize(), "right"); i = i0 + wait
        if i >= len(D) - 1: continue
        e = [k for k in ex.get(r.code, []) if k > i0 - 1]; e = e[0] if len(e) else 10 ** 6
        if e <= i + 1 or V[i - 1, j] < minval: continue                                   # already split or the split date is tomorrow
        while i < len(D) - 1 and not tr[i, j]: i += 1
        if lu[i, j]: continue
        out = min(e - 1 if use_ex else 10 ** 6, i + cap - wait, len(D) - 1)
        if out <= i: continue
        while out < len(D) - 1 and not tr[out, j]: out += 1
        tk = lambda p, k: ix.tick(p / A[k, j]) * A[k, j]; b = (O[i, j] + tk(O[i, j], i)) * 1.0015; s = (C[out, j] - tk(C[out, j], out)) * .9975
        R.append((r.code, D[i], out - i, e - i0 if e < 10 ** 6 else np.nan, s / b - 1, mk[out + 1] / mk[i] - 1))
    return pd.DataFrame(R, columns=["code", "d", "held", "lead", "ret", "mkt"])
if __name__ == "__main__":
    print("titles", len(q)); z = ev(0); print("sessions from first title to ex-date:", z.lead.describe().round(0).to_dict(), "no split found", z.lead.isna().sum())
    for mv in (2e8, 1e9):
        for w in (0, 5, 10, 15, 20, 25, 30, 33):
            z = ev(w, mv); a = (z.ret - z.mkt); print(f"floor {mv:.0e} wait {w:2d} n{len(z):3d} held {z.held.mean():.0f} ret {z.ret.mean()*100:+.1f}% med {z.ret.median()*100:+.1f}% win {(z.ret>0).mean()*100:.0f}% excess {a.mean()*100:+.1f}% t{a.mean()/a.std()*len(a)**.5:.1f} best {z.ret.max()*100:+.0f}% worst {z.ret.min()*100:+.0f}% yr", (z.ret.groupby(z.d.dt.year).mean() * 100).round(1).to_dict(), z.groupby(z.d.dt.year).size().to_dict())

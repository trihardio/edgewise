"""First five in line at each month-end from 2015 with the day-by-day night and day legs until the next month-end (and 25 sessions). -> data/line_legs.npz, data/line_picks.parquet"""
from wts import *
from wl import cand
OUTX = {"XP", "ZG", "CENN", "MSTR", "NWS", "STNE", "FWONK", "FWONA", "LBRDK", "LBTYK", "FOXA", "NWSA", "Z"}      # XP: bank. Trackers and classes with several listed lines: never named during the year, so not bought
L = 45; k5 = 6; o_q, d_q = [etf_oc("QQQ")[i] for i in (0, 1)] if len(etf_oc("QQQ")) == 2 else (None, None)
def legsof(y, j, a, b):
    n = mem.get(j) if j >= 0 else None; n = n if n is not None else next((i for i, t in enumerate(nm) if t == y), None)
    if n is not None and np.isfinite(ON[a:b, n]).mean() > .8: return np.nan_to_num(ON[a:b, n]), np.nan_to_num(ID[a:b, n]), 1
    if j >= 0: q = ps(a); r, x, d = p.legs(j, q, q + b - a); pad = b - a - len(r); return np.r_[x, np.zeros(pad)], np.r_[d, np.zeros(pad)], 0
    return None
if __name__ == "__main__":
    rows, A, B = [], [], []
    for s in [x for x in me if str(days[x]) >= "2011-12" and x < T - 2]:
        c = [x for x in cand(s, 16) if x[0] not in OUTX][:k5]; b = min(s + 1 + L, T)
        for r, (y, x, j) in enumerate(c):
            g = legsof(y, j, s + 1, b)
            if g is None: print("no price", y, days[s]); g = (np.zeros(b - s - 1), np.zeros(b - s - 1), -1)
            rows.append((s, str(days[s])[:10], r + 1, y, x, j, g[2])); A.append(np.r_[g[0], np.zeros(L - len(g[0]))]); B.append(np.r_[g[1], np.zeros(L - len(g[1]))])
    f = pd.DataFrame(rows, columns=["s", "d", "rank", "t", "bn", "j", "src"]); f.to_parquet(D / "line_picks.parquet"); np.savez(D / "line_legs.npz", N=np.array(A, "f4"), D=np.array(B, "f4")); print(len(f), "largest legs", [(f.t[i], f.d[i], round(float(np.abs(np.array(A[i])).max()), 2), round(float(np.abs(np.array(B[i])).max()), 2)) for i in np.argsort([-max(np.abs(a).max(), np.abs(b).max()) for a, b in zip(A, B)])[:12]])
    print(" ".join(f"{d[2:7]}:{'/'.join(g.t[:3])}" for d, g in f.groupby("d")))

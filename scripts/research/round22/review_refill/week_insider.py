"""Report Week (20 of 180 versions) and Insider Scorecard bought in the evening (all 12 versions) as one account."""
from us_lots import *

idle1, pad = np.r_[TB, np.zeros(PAD)], lambda R: np.ascontiguousarray(np.vstack([R, np.zeros((PAD, R.shape[1]), "f4")]))


def part(f, stop):
    """The reviewer's own script up to the line that starts with `stop`, so that its events, fills and costs are the ones used."""
    p = R22 / "review_us_books_2" / f
    s = p.read_text(encoding="utf-8")
    ns = {"__file__": str(p), "__name__": "part"}
    exec(compile(s[:s.index("\n" + stop)], f, "exec"), ns)
    return ns


def add(sets):
    return {k: np.concatenate([s[k] for s in sets]) for k in sets[0]}


def take(i, j, eo, hc, t, H, n):
    return dict(i=i[t], j=j[t], eo=eo[t], hc=hc[t], H=np.full(len(t), H), w=np.full(len(t), 1 / n))


if __name__ == "__main__":
    q = part("labw.py", "def day(")
    R, L, S, i, j, eo, hs, base = (q[k] for k in ("R", "L", "S", "i", "j", "eo", "hs", "base"))
    ev = np.isfinite(q["b15"]) & np.isfinite(q["op"]) & (q["mn"] < 1050)
    px, R1 = np.where(ev, eo * q["b15"] / q["op"] * (1 + 2 * hs), eo * 1.001), pad(R)
    hedge = lambda r, v: r - np.r_[0, v[:-1]] * (B.spy - TB) - abs(np.diff(np.r_[0, v])) * .0002
    M, V, G = [], [], []
    for sc in "gzs":
        for lo in (5e8, 2e9):
            for c in (.9, .95, .98):
                k = np.flatnonzero(base & (S[sc] > c) & (L["mc"] >= lo))
                k = k[np.lexsort((-S[sc][k], i[k]))]
                for H_ in (1, 3, 5, 10, 21):
                    for n in (10, 20):
                        t, r, v = lots(R1, i[k], j[k], px[k], hs[k] + .0005, H_, n, idle1)
                        M.append(hedge(r, v)); V.append(r); G.append(take(i[k], j[k], px[k], hs[k] + .0005, t, H_, n))
    M, V = np.array(M), np.array(V)
    C = {Y: np.argsort([-B.sh((x - TB)[(yr >= 2014) & (yr < Y)]) for x in M])[:20] for Y in range(2016, 2027)}
    old, year = TB.copy(), january(M, C, C)
    A = []
    for Y, k in C.items():
        old[yr == Y] = M[k][:, yr == Y].mean(0)
        for v in k:
            u = yr[G[v]["i"]] == Y
            A.append({a: b[u] for a, b in G[v].items()} | {"w": G[v]["w"][u] / 20})
    f = read(R22 / "review_us_books_2/returns_report_week_corrected.csv")
    print("Report Week: gap to the reviewer's file", float(np.abs(old[yr >= 2016] - f.to_numpy()).max()))
    r, v = one(add(A), R, TB)
    report("Report Week", old, hedge(r, v), None, year, file="report_week_hedged")

    q = part("ins2.py", "for nm, wh, acct, sl in")
    x, R1 = q["x"], pad(q["R"])
    fill = {n: q["eve"]("last", 1e5, n) for n in (5, 10)}
    s0, M, G = int(np.searchsorted(days, np.datetime64("2013-01-01"))), [], []
    for h, p, n in q["VI"]:
        s = np.nan_to_num(x[f"q{h}"].values, nan=-1)
        k = np.flatnonzero(s >= p)
        k = k[np.lexsort((-s[k], x.i.values[k]))]
        I, J, P, K = x.i.values[k].astype(int), x.j.values[k].astype(int), fill[n][k], x.cM.values[k].astype(float)
        t, r, v = lots(R1, I, J, P, K, h, n, idle1, s0)
        M.append(r); G.append(take(I, J, P, K, t, h, n))
    A = add(G)
    A["w"] = A["w"] / len(G)
    M, m = np.array(M), (days >= np.datetime64("2024-01-01")) & (days < np.datetime64("2026-04-01"))
    old = M.mean(0)
    f = read(R22 / "review_us_books_2/returns_insider_evening_corrected.csv")
    print("Insider evening: gap to the reviewer's file", float(np.abs(old[m] - f.to_numpy()).max()))
    r, v = one(A, q["R"], TB, s0)
    year = january(M, {Y: range(12) for Y in range(2013, 2027)}, range(2013, 2027))
    never = pots(pd.DataFrame(M.T, DAYS)).to_numpy()
    old, year, never = (np.where(m, z_, np.nan) for z_ in (old, year, never))
    r = np.where(m, r, np.nan)
    report("Insider evening", old, r, never, year, a="2024")
    save("insider_evening", pd.Series(r, DAYS)[m])

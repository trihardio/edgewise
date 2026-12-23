"""All filing-only books with a borrow charge set on IBKR's real fees for names with these filings (feecal.py, 2026-12-23): 1.5 x the model fee where it is under 2%, 3 x above; at least 30% a year for stocks younger than 500 sessions in 2021 to 2023.
-> data/all.npz: r|name daily returns 2014-2026 (nan before the book starts), and the same at double trading costs (c2|) and one session later (d1|)."""
from rulebook import *
from evbook import pick, A0
from k8ev import agecol
import sys
CAP = 9.
def fee2():
    f = W / "fee3.npy"
    if not f.exists():
        FE = feemat(); FP = agecol(); X = np.lib.format.open_memmap(W / "fee3.tmp.npy", "w+", "f4", (T, N))
        for a in range(0, T, 250): t_ = np.arange(a, min(a + 250, T)); x = np.array(FE[a:a + 250]); x = np.where(x < .02, 1.5 * x, 3 * x); yng = ((t_[:, None] - FP[None, :]) < 500) & np.isin(yr[t_], (2021, 2022, 2023))[:, None]; X[a:a + 250] = np.clip(np.where(yng, np.maximum(x, .30), x), 0, 3)
        X.flush(); del X; (W / "fee3.tmp.npy").rename(f)
    return np.load(f, mmap_mode="r")
def sets():
    e, t = events(); s = pd.read_parquet(W / "ev_s.parquet", columns=["o", "s_f"]).set_index("o"); e = e.join(s); F2 = fee2(); e["f2"] = F2[e.k.values, e.j.values]; o = {}
    for tm, mm in ((3, .02), (4, .02), (3, .03), (4, .03), (5, .025)): o[f"rules t{tm} m{int(1000 * mm)}"] = picks(e, t, tm, mm)
    for q in (.005, .01, .02): o[f"trees {q}"] = pick(e.reset_index(), "s_f", q)
    x, y = o["rules t3 m30"], o["trees 0.01"].set_index("o"); o["both"] = pd.concat([x, y[~y.index.isin(x.index)]])
    return {k: v[v.f2 < CAP] for k, v in o.items()}, F2
if __name__ == "__main__":
    O, F2 = sets(); Z = {}; a0 = int(np.searchsorted(days, np.datetime64("2014-01-01")))
    for nm, p in O.items():
        for H_ in (21, 42, 63):
            w = wants(p.j.values, p.k.values, H_)
            for lab, kw, ww in (("r", {}, w), ("c2", dict(cost=2., borrow=2.), w)) + ((("d1", {}, wants(p.j.values, p.k.values, H_, 1)),) if H_ == 42 else ()):
                a = max(a0, next(t for t in range(T) if len(ww[t]))); S = run(ww, -1, cap=.05, fee=F2, a0=a, **kw); r = np.full(T, np.nan); r[S["t"]] = S["ret"]; Z[f"{lab}|{nm}|{H_}"] = r
                if lab == "r": print(stats(S["ret"], S["t"], f"{nm}|{H_}")[0], f"| n {S['n'].mean():.0f} g {S['gross'].mean():.2f} b {25200 * S['borrow'].mean():.1f}%", flush=True)
                else: print("    ", lab, stats(S["ret"], S["t"], "")[0][27:64], flush=True)
    np.savez(W / "all.npz", **Z)

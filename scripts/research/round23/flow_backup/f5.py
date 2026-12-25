"""Breadth check of the cleaned taker rank: 4 windows x 4 universes x 3 widths, each raw and cleaned of the coin's move over the same window; and which half of the taker rank pays: the part the price already shows, or the rest."""
from c import *
core, v2, P, G = flow(); di = P.idx.tz_localize(None); lc = np.log(P.c); rows = []
def pn(T): z = core.pnl(P, T); z.index = di; return z
sp = {"20-21": ("2020-12", "2021"), "22-23": ("2022", "2023"), "24-26": ("2024", None)}; Q = []
for a, b in ((0, 40), (0, 80), (0, 150), (100, 200)):
    U = (P.uni(b) & (P.rank > a)).to_numpy() & ~np.isnan(G.R["tk7"])
    for n in (3, 7, 14, 28):
        y = core.rk(np.where(U, G.R[f"tk{n}"], np.nan)); m = core.rk(np.where(U, (lc - lc.shift(n)).to_numpy(), np.nan)); k = np.nansum(y * m, 1) / np.maximum(np.nansum(m * m, 1), 1e-9); fit = np.where(U, k[:, None] * np.nan_to_num(m), np.nan); e = y - np.nan_to_num(fit)
        for q in (.1, .2, .3):
            r = [pn(core.hold(core.fifths(P, pd.DataFrame(np.where(U, s, np.nan), P.idx, P.cols), q, min_names=12), 10)) for s in (y, e, m)]
            Q.append(dict(uni=f"{a+1}-{b}", n=n, q=q, **{f"{nm} {k_}": sh(x[slice(*z)]) for k_, z in sp.items() for nm, x in zip(("raw", "clean", "move"), r)}))
Q = pd.DataFrame(Q); print(Q.groupby("uni", sort=False).mean(numeric_only=True).drop(columns=["n", "q"]).round(2).to_string()); print(Q.groupby("n").mean(numeric_only=True).drop(columns=["q"]).round(2).to_string())
for z in sp: d = Q[f"clean {z}"] - Q[f"raw {z}"]; print(z, "cleaned better in", (d > 0).sum(), "of", len(d), "mean", round(d.mean(), 2))
log([["clean breadth", f"{r.uni}|{r.n}|{r.q}", "", round(r["clean 24-26"], 2), "", round(r["raw 24-26"], 2)] for _, r in Q.iterrows()])

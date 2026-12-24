"""Part 3. Does the lean hold on coins and venues round 20 did not trade? Binance perp prices, all coins (review_insider_crypto/data/full.npz), monthly volume ranks 1-100 and 101-300;
signals from Gate and from all OKX coins (round 20's files plus this lab's). Then coins that Binance never listed, on Gate's own daily prices, one full day later."""
from p3lib import *
import re, sys
R20 = H.parents[1] / "round20"; FULL = np.load(R20 / "review_insider_crypto/data/full.npz", allow_pickle=True)
grid, C = pd.DatetimeIndex(FULL["grid"]), [str(c) for c in FULL["coins"]]; days = rl.days; ix = days + pd.Timedelta(days=1); strip = {c: re.sub(r"^1(?:000)+", "", c[:-4]) for c in C}
Q = pd.DataFrame(FULL["Q"], grid, C); m = Q.resample("MS").sum(min_count=1); rank = m.rank(axis=1, ascending=False).shift(1)
vol30 = m.shift(1); rank = rank.where(vol30 > 0); mi = pd.Series(range(len(m)), m.index).reindex(days.to_period("M").to_timestamp()).to_numpy(); RK = rank.to_numpy()[mi]; VOL = (vol30.to_numpy() / 30)[mi]
have = np.isin(C, rl.C); rl.grid, rl.C, rl.O, rl.F = grid, C, FULL["O"].astype("float64"), FULL["F"].astype("float64"); r, f, can = rl.returns(); r = r.astype("float32"); f = f.astype("float32")


def load(ex):
    T = {k: {} for k in ("ttp", "tta", "ls")}
    for c in C:
        p = next((q for q in ((R20 / f"insider_crypto/data/{ex}/{strip[c]}.parquet"), H / f"data/{'gstat' if ex == 'gate' else 'okx'}/{strip[c]}.parquet") if q.exists()), None)
        if p is None: continue
        x = pd.read_parquet(p)
        if ex == "gate": x = x.set_index("t"); x = x[~x.index.duplicated()].rename(columns=dict(top_lsr_size="ttp", top_lsr_account="tta", lsr_account="ls"))
        else: x = x.drop_duplicates(["col", "t"]).pivot(index="t", columns="col", values="v"); 
        for k in T:
            if k in x: T[k][c] = pd.to_numeric(x[k], errors="coerce").reindex(days)
    return {k: pd.DataFrame(v).reindex(index=days, columns=C).to_numpy("float64") for k, v in T.items()}


G, X = load("gate"), okx(C, days); rl.Z = {f"G_{k}": v for k, v in G.items()} | {f"X_{k}": v for k, v in X.items()}
# clock: does OKX stamp the day with its start, as Gate does? the lean of day D should follow the return of D, not of D+1
g0 = np.log(G["ttp"][1:] / G["ttp"][:-1])
for lag in (-1, 0, 1):
    y = np.log(X["ttp"][1:] / X["ttp"][:-1]); a = np.roll(y, lag, 0); w = np.isfinite(a) & np.isfinite(g0); print("OKX change against Gate change, OKX shifted", lag, round(float(np.corrcoef(a[w], g0[w])[0, 1]), 3))
s1 = len(days) - 1
M = {"1-100": RK <= 100, "101-300": (RK > 100) & (RK <= 300) & (VOL > 5e5), "all": (RK <= 300) & (VOL > 5e5)}
a0 = {"gate": "2023-11-01", "okx": "2024-04-01", "gate+okx": "2024-04-01"}
for un, mk in M.items():
    print(un, "member days", int(mk[400:].sum()), "with Gate", round(float((mk & np.isfinite(G["ttp"]))[400:].sum() / mk[400:].sum()), 2), "with OKX", round(float((mk & np.isfinite(X["ttp"]))[600:].sum() / mk[600:].sum()), 2))
    fg, fx = rl.facts("G", mk), rl.facts("X", mk); sg = {"gate": fg, "okx": fx, "gate+okx": {k: rl.rk(np.where(np.isfinite(fg[k]) & np.isfinite(fx[k]), fg[k] + fx[k], np.nan)) for k in fg}}
    for nm, s in sg.items():
        s0 = int(np.searchsorted(days, pd.Timestamp(a0[nm]))); cost = .0015 if un == "1-100" else .0025; av = np.zeros(r.shape, "float32")

        def add(i, w): av.__iadd__(w / len(VERS))
        R = books(s, r, f, can, s0, cost, each=add); z = slice(s0, s1); x = pd.Series(rl.pnl(av, r, f, cost)[0], ix)[z]; x2 = pd.Series(rl.pnl(av, r, f, 2 * cost)[0], ix)[z]
        wk = (1 + x).resample("W").prod() - 1; c = lambda d: rl.stat(x[x.index < d])["cagr"]
        rng = np.random.default_rng(0); nul = []
        for _ in range(40):                                                        # the same weights given to other coins of the same day's members
            pm = rng.permutation(len(C)); y = av[:, pm]; ok = mk & can; y = np.where(ok, y, 0); nul.append(float((y[z] * (r - f)[z]).sum()) / max(float(np.abs(y[z]).sum()), 1e-9))
        own = float((av[z] * (r - f)[z]).sum()) / float(np.abs(av[z]).sum())
        print(f"{un:8s}{nm:9s}", sm(x), "|2x", rl.stat(x2)["cagr"], "|no26", c("2026-01-01"), "|<Oct25", c("2025-10-01"), "|t", round(wk.mean() / wk.std() * len(wk) ** .5, 1), "|tops", tops(av[z], r[z], f[z]), "| above 0:", int((R[z].sum(0) > 0).sum()), "| luck beats", sum(n >= own for n in nul), "/40", flush=True)
        np.savez_compressed(H / f"data/w_{un}_{nm}.npz", W=av)

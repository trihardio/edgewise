"""IDX watched breakouts, two controls. rivals: the same book with other filters in the place of attention (volume jump, day's return, momentum, size of the stock).
luck SEED N: every stock gets another stock's attention history, N times; the mean of 36 versions and the rolling choice among them are compared with the real ones."""
from idx3 import *
bull = br > .5; FAM = [(ev, ex, H, rg, at, th) for ev in ("new250", "new50", "bigup") for ex, H in (("ma20", 0), ("ma50", 0), ("time", 21)) for rg in (0, 1) for at, th in (("a3", .8), ("yoy28", .8))]
nm = lambda f: f"{f[0]} {f[1]}{f[2] or ''} reg{f[3]} {f[4]}>{f[5]}"; ser = lambda p: p.mean() / p.std()


def family(Q, fam=FAM, S=10): return pd.DataFrame({nm(f): sim(EV[f[0]] & (Q[f[4]] > f[5]), Q[f[4]], f[2], S, f[1], reg=bull if f[3] else None) for f in fam})
def score(M):
    m = M.mean(axis=1)["2019":]; x = pd.concat([M.loc[M.index.year == y, ser(M[M.index.year < y]).sort_values(ascending=False).index[:3]].mean(axis=1) for y in range(2019, 2027)]); a, b = st(m, 245), st(x, 245); return dict(mean_sr=a["sr"], mean_cagr=a["cagr"], roll_sr=b["sr"], roll_cagr=b["cagr"])


if __name__ == "__main__":
    if sys.argv[1] == "rivals":
        vj = np.log((pd.DataFrame(val).rolling(3).mean() + 1) / (pd.DataFrame(val).rolling(60).mean() + 1)).to_numpy(); r5 = c.pct_change(5).to_numpy(); rk = lambda x, m=un: pd.DataFrame(np.where(m, x, np.nan)).rank(axis=1, pct=True).to_numpy(); mh = un & has
        print("real attention     ", {k: round(v, 2) for k, v in score(family(A)).items()}, flush=True)
        for n, x in (("volume jump", vj), ("day return", lrn), ("5-day return", r5), ("126-day return", r126), ("traded value", valm), ("small value", -valm)): q = rk(x, mh); print(f"{n:19}", {k: round(v, 2) for k, v in score(family({"a3": q, "yoy28": q})).items()}, flush=True)
        for n, x in (("volume jump, all stocks", vj), ("day return, all stocks", lrn)): q = rk(x); print(f"{n:19}", {k: round(v, 2) for k, v in score(family({"a3": q, "yoy28": q})).items()}, flush=True)
        # attention with the price and volume part taken out, day by day
        Z = [pd.DataFrame(z) for z in (vj, lrn, r5, r126, np.log(valm + 1))]; q = {k: rk(resid(pd.DataFrame(np.where(un, A[k], np.nan)), Z).to_numpy()) for k in ("a3", "yoy28")}; print("attention, rest only", {k: round(v, 2) for k, v in score(family(q)).items()}, flush=True)
    else:
        rng = np.random.default_rng(int(sys.argv[2])); raw = {k: F[k].where(live).to_numpy()[np.maximum(pos, 0)] for k in ("a3", "yoy28")}; art = np.flatnonzero(np.isfinite(raw["a3"]).any(0)); rows = []
        for i in range(int(sys.argv[3])):
            p = np.arange(N); p[art] = rng.permutation(art); Q = {k: pd.DataFrame(np.where(un & ok[:, None], x[:, p], np.nan)).rank(axis=1, pct=True).to_numpy() for k, x in raw.items()}; rows.append(score(family(Q))); pd.DataFrame(rows).to_csv(ME / f"out/idx6_luck_{sys.argv[2]}.csv", index=False)
        print(pd.DataFrame(rows).describe().round(2).to_string())

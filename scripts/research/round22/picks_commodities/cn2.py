"""China, facts the West files do not have: open interest, volume, the day session against the night, last hour against settlement. Then the choice made on China's own past."""
from cn_chain import *
def held_extra():
    """Open and settlement of the held contract, same roll as the panel: overnight and day parts of each day's move, and close against settlement."""
    f = D / "cn_extra.pkl"
    if f.exists(): return pd.read_pickle(f)
    z = pd.read_pickle(D / "cn_panel.pkl"); O = {}
    for p, a in z.items():
        x = pd.read_parquet(D / f"cn/{p}.parquet", columns=["d", "k", "o", "c", "s"]); x = x[x.c > 0].drop_duplicates(["d", "k"]); g = {q: x.pivot(index="d", columns="k", values=q).sort_index().reindex(a.index) for q in "ocs"}
        # the panel's own price of the main contract names it on each day
        m = (g["c"].sub(a.px, axis=0).abs() < 1e-6) & a.px.notna().to_numpy()[:, None]; j = m.to_numpy().argmax(axis=1); ok = m.to_numpy().any(axis=1); i = np.arange(len(j)); c, o, s = (g[q].to_numpy() for q in "cos"); day = np.where(ok & (o[i, j] > 0), c[i, j] / o[i, j] - 1, np.nan); st = np.where(ok & (s[i, j] > 0), c[i, j] / s[i, j] - 1, np.nan)
        O[p] = pd.DataFrame(dict(day=day, late=st), a.index)
    pd.to_pickle(O, f); return O
if __name__ == "__main__":
    z = Z.cn_panel(); X = held_extra(); g = lambda q: pd.DataFrame({p: X[p][q] for p in X}).reindex(z["r"].index); day, st, r, oi = g("day"), g("late"), z["r"], z["oi"]; v = pd.DataFrame({p: a.v for p, a in pd.read_pickle(D / "cn_panel.pkl").items()}).reindex(r.index); night = (1 + r) / (1 + day.shift(0)) - 1; F = {}; val = np.log(oi.where(oi > 0)); cs = r.fillna(0).cumsum()
    val.loc[:"2019-12-31"] = np.nan                                                          # two exchanges counted both sides until the end of 2019
    for n in (5, 21, 63, 126): F[f"new|open interest up {n}"] = val - val.shift(n); F[f"new|open interest confirms the move {n}"] = np.sign(cs - cs.shift(n)) * rank((val - val.shift(n)))
    for n in (21, 63): F[f"new|volume up {n}"] = np.log(v.rolling(n).mean() / v.rolling(252, min_periods=150).mean()); F[f"new|less churn {n}"] = -np.log((v / oi).rolling(n).mean())
    for n in (5, 21, 63, 126, 252): F[f"new|night part {n}"] = night.rolling(n, min_periods=n * 3 // 4).sum(); F[f"new|day part {n}"] = day.rolling(n, min_periods=n * 3 // 4).sum(); F[f"new|night less day {n}"] = F[f"new|night part {n}"] - F[f"new|day part {n}"]
    for n in (5, 21, 63): F[f"new|close above settlement {n}"] = st.rolling(n, min_periods=n * 3 // 4).mean() / vol(r)
    F = {a: b.where(z["raw"].ffill(limit=5).notna()).replace([np.inf, -np.inf], np.nan) for a, b in F.items()}; N = cn_pool(z, F, "all")
    for n, (W, y, y2) in N.items(): cn_line(n, y, y2, W); y = live(y); log("china new facts", n.split("|", 1)[1], y, y2[y.index[0]:])
    CP = pd.read_pickle(D / "cn_pool.pkl"); A = {a: b for a, b in CP.items() if a.startswith("all|")}
    for nm, P in (("ranked facts", A), ("ranked and new facts", A | N), ("ranked, new and own", CP | N)):
        for sh in (1/3, .1):
            O = None
            for yr in range(2021, 2027):
                sc = {}
                for k, (W, y, y2) in P.items():
                    t = live(y2)[:f"{yr - 1}-12-28"]
                    if len(t) > 250: sc[k] = sr(t)
                ks = [k for k in sorted(sc, key=sc.get, reverse=True) if sc[k] > 0][:max(1, int(np.ceil(len(sc) * sh)))]; O = pd.DataFrame(0., next(iter(P.values()))[0].index, next(iter(P.values()))[0].columns) if O is None else O
                for k in ks: w = P[k][0].loc[str(yr)]; O.loc[w.index, w.columns] += w.to_numpy() / len(ks)
            rep(f"own past, {nm}, best {sh:.2f}", O.rolling(5, min_periods=1).mean(), z)
    W0 = pd.read_pickle(D / "cn_chain.pkl")["all", "best third"]; y = live(W0[1])["2021":]; cn_line("West's choice, same years", y, W0[2]["2021":])

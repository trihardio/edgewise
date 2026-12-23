"""The three parts in one account: monthly inverse 126-day volatility, 0.1% on money moved, weekdays (coin weekends go to Monday)."""
from rv import *
rd = lambda n: pd.read_parquet(ME / f"data/{n}.parquet")


def wd(x):
    """calendar days -> weekdays, weekend returns compounded into Monday"""
    i = x.index + pd.to_timedelta(np.where(x.index.dayofweek == 5, 2, np.where(x.index.dayofweek == 6, 1, 0)), unit="D"); return np.expm1(np.log1p(x.clip(lower=-.99)).groupby(i).sum())


def picks(D, first, pre=None, n=5):
    """returns of the year's five versions, and for every month the past returns of the five held then (for the volatility)"""
    x, pk = chain(D, first, n, pre); return x, {y: D[b].mean(axis=1) for y, b in pk.items()}


def join(parts, start="2019-04", k=1.0, look=126, fee=1e-3, eq=False, gate=None, vol_own=True):
    """parts: name -> (chain returns, {year: history of the held five}). Money split on the last known day before each month."""
    X = pd.DataFrame({n: p[0] for n, p in parts.items()}); X = X[X.index >= start]; live = X.notna().cummax() & X.bfill().notna(); X = X.fillna(0); out = []; w0 = pd.Series(0., X.columns); wh = {}
    for mo, g in X.groupby(X.index.to_period("M")):
        iv = {}
        for n, (c, h) in parts.items():
            if not live[n].loc[g.index].any() or mo.year not in h or (gate is not None and not gate[n].get(mo.year, False)): continue
            p = (h[mo.year] if vol_own else c); p = p[p.index < g.index[0]].tail(look)
            if len(p) >= 60 and p.std() > 0: iv[n] = 1 if eq else 1 / p.std()
        w = pd.Series(iv, dtype=float).reindex(X.columns).fillna(0); w = w / w.sum() if w.sum() > 0 else w; wh[mo] = w; e = (1 + g).cumprod().mul(w, axis=1); tot = e.sum(axis=1) + (1 - w.sum()); r = tot / tot.shift(1).fillna(1) - 1; r.iloc[0] -= fee * k * (w - w0).abs().sum(); out.append(r); w0 = e.iloc[-1] / tot.iloc[-1]
    return pd.concat(out), pd.DataFrame(wh).T


def load(k=""):
    I, Io, Cn, U = rd("idx_grid" + k), rd("idx_grid_old"), rd("coin_grid" + k), rd("us_grid" + k); Cn = Cn.apply(wd)
    return {"idx": picks(I, 2019, Io[I.columns]), "coin": picks(Cn, 2022), "us": picks(U, 2019)}, {"idx": I, "coin": Cn, "us": U}


if __name__ == "__main__":
    P, G = load(); x, w = join(P); line("REBUILT three markets", x, 261); print(w.groupby(w.index.year).mean().round(2).T.to_string()); line("vol from the chain only", join(P, vol_own=False)[0], 261); line("equal money", join(P, eq=True)[0], 261)
    x.rename("ret").rename_axis("date").to_csv(ME / "data/joint_own.csv"); lab = pd.read_csv(AT.parent / "returns_watched_winners_3m.csv", parse_dates=["date"]).set_index("date").ret; line("lab file", lab, 261)
    j = pd.concat([x, lab], axis=1).dropna(); wk = np.log1p(j).resample("W").sum(); print("corr with lab, day, week", round(j.corr().iloc[0, 1], 3), round(wk.corr().iloc[0, 1], 3), len(lab), len(x))
    for n in P: line(n + " part", P[n][0]["2019-04":], 261)
    for d in P: line("without " + d, join({n: p for n, p in P.items() if n != d})[0], 261)
    m = (1 + x).resample("ME").prod() - 1; b = m.nlargest(6).index; print("months up", round((m > 0).mean() * 100), "best", m.max().round(3), m.idxmax().date(), "without best 6 months", round(((1 + m.drop(b)).prod() ** (12 / len(m.drop(b))) - 1) * 100, 1)); line("without 2024", x[x.index.year != 2024], 261)

"""The declared procedure: the score is the plain average of every model trained ('all'), nothing picked. Only the book's shape (names, rhythm, gate) is
chosen each January from 2010 to the year before, by neighbourhood marks (roll2.pick). Shown for the other blends too, with double cost and one day late."""
from roll2 import *
R = {t: pd.read_parquet(D / f"grid_{t}.parquet") for t in ("base", "x2", "late")}; y = R["base"].index.year
def ch(R0, T, sc, how, y0=2011, switch=.015):
    c0 = [c for c in R0 if c.split("|")[0] in sc]; out, pk, old = [], {}, None
    for Y in range(y0, 2027):
        c = pick(R0[c0], y, Y, how).index[-1]; r = T.loc[y == Y, c].astype(float).copy(); r.iloc[0] -= switch * (old is not None and c != old); old = c; pk[Y] = c; out.append(r)
    return pd.concat(out), pk
if __name__ == "__main__":
    for sc in (["all"], ["allsm"], ["ranktrend"], ["exctrend"], ["all", "allsm", "ranktrend", "exctrend"]):
        for how in ("sharpe", "growth"):
            r, pk = ch(R["base"], R["base"], sc, how); print("+".join(sc), how, *met(r), "ex", met(r[~r.index.year.isin([2021, 2025])])[0], "2x", *met(ch(R["base"], R["x2"], sc, how)[0]), "late", *met(ch(R["base"], R["late"], sc, how)[0]), "|", " ".join(str(v) for v in years(r).values()))
            if sc == ["all"]: print("    ", " ".join(f"{str(k)[2:]}={v[4:]}" for k, v in pk.items()))
    for t in R: g = R[t][[c for c in R[t] if not c.startswith("smooth")]]; m = g.mean(axis=1); m = m[m.index.year >= 2011]; q = g[g.index.year >= 2011]; c = 100 * ((1 + q).prod() ** (243 / len(q)) - 1); print(t, "average of all model books", *met(m), "cell cagr 5/50/95%", c.quantile([.05, .5, .95]).round(1).tolist())

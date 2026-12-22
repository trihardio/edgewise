"""Rolling choice by neighbourhood: each January a book's mark is the mean of the median past Sharpe of its score, its size, its style and its gate,
so one lucky cell cannot win. Plain strength is left out: only books that hold a model score compete. python roll2.py <choose tag> [<trade tag>]"""
from bk import *
def pick(R, y, Y, how="sharpe"):
    h = R[y < Y]; g = np.log1p(h); m = h.mean() / h.std() * 243 ** .5 if how == "sharpe" else g.mean() * 243; K = pd.DataFrame([c.split("|") for c in R], index=R.columns); return sum(m.groupby(K[i]).transform("median") for i in range(4)).sort_values()
def chain2(R, how="sharpe", y0=2013, trade=None, switch=.015, ml=True):
    R = R[[c for c in R if not (ml and c.startswith("smooth"))]]; T = R if trade is None else trade; y = R.index.year; out, pk, old = [], {}, None
    for Y in range(y0, 2027):
        c = pick(R, y, Y, how).index[-1]; r = T.loc[y == Y, c].astype(float).copy(); r.iloc[0] -= switch * (old is not None and c != old); old = c; pk[Y] = c; out.append(r)
    return pd.concat(out), pk
if __name__ == "__main__":
    R = pd.read_parquet(D / f"grid_{sys.argv[1]}.parquet"); Tr = pd.read_parquet(D / f"grid_{sys.argv[2]}.parquet") if len(sys.argv) > 2 else None
    ld = pd.read_csv(ME.parent / "idx52w/returns_leaders_rolling.csv", index_col=0, parse_dates=True).ret
    for how in ("sharpe", "growth"):
        for y0 in (2011, 2013) if Tr is None else (2013,):
            r, pk = chain2(R, how, y0=y0, trade=Tr); print(how, y0, *met(r), "ex21/25", met(r[~r.index.year.isin([2021, 2025])])[0], " ".join(f"{k}:{v}" for k, v in years(r).items())); u = ld.reindex(r.index).fillna(0)
            print("   picks", " ".join(f"{str(k)[2:]}={v}" for k, v in pk.items())); print("   leaders same days", *met(u), "corr", round(r.corr(u), 2), "half/half", *met(.5 * r + .5 * u))

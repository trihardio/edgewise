"""Rolling choice: each January pick the book with the best past record (2010 to the year before) and trade it for the year. A change of rule pays 1.5%.
python roll.py <grid tag used to choose> [<grid tag traded>]  (the traded grid may be the double-cost or late-order one)."""
from bk import *
def chain(R, how="sharpe", y0=2013, top=1, trade=None, window=None, sub=None, switch=.015):
    R = R if sub is None else R[[c for c in R if sub(c)]]; trade = R if trade is None else trade[R.columns]; y = R.index.year; out, pick, old = [], {}, set()
    for Y in range(y0, 2027):
        h = R[(y < Y) & (y >= (Y - window if window else 0))]; m = h.mean() / h.std() if how == "sharpe" else np.log1p(h).mean() if how == "growth" else np.log1p(h).mean() / -(np.log1p(h).cumsum() - np.log1p(h).cumsum().cummax()).min()
        c = list(m.sort_values().index[-top:]); r = trade.loc[y == Y, c].mean(axis=1).astype(float).copy(); new = len(set(c) - old) / top if old else 0
        r.iloc[0] -= switch * new; old = set(c); out.append(r); pick[Y] = c[-1]
    return pd.concat(out), pick
if __name__ == "__main__":
    tag = sys.argv[1]; R = pd.read_parquet(D / f"grid_{tag}.parquet"); Tr = pd.read_parquet(D / f"grid_{sys.argv[2]}.parquet") if len(sys.argv) > 2 else None
    for how, top, w in (("sharpe", 1, None), ("growth", 1, None), ("calmar", 1, None), ("sharpe", 20, None), ("growth", 20, None), ("sharpe", 1, 5), ("growth", 1, 5)):
        r, pk = chain(R, how, top=top, trade=Tr, window=w); print(how, top, w, *met(r), "| ex best yr", met(r[r.index.year != max(years(r), key=years(r).get) and True])[0] if False else "", " ".join(f"{k}:{v}" for k, v in years(r).items()))
        if top == 1: print("    ", " ".join(f"{str(k)[2:]}={v}" for k, v in pk.items()))
    r = (R if Tr is None else Tr).mean(axis=1); r = r[r.index.year >= 2013]; print("whole grid average", *met(r), " ".join(f"{k}:{v}" for k, v in years(r).items()))
    s = R[[c for c in R if c.startswith("smooth")]]; r, _ = chain(s, "sharpe"); print("same choice, plain strength score only", *met(r), " ".join(f"{k}:{v}" for k, v in years(r).items()))

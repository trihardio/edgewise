"""Rolling proof: each January pick forecast horizon, number of funds and swap bar by the best past return (or Sharpe) from 2003 on; trade the next year."""
from cef_book import *
def grid(fill, kc=1.):
    B = {}
    for p in ("C5", "C10") if fill == "C" else ("O5", "O10"):
        for K in (5, 10, 20, 30):
            for th in (.0025, .005, .0075, .01, .015): B[(p, K, th)] = book(p, K, th, fill, kc)[0]
    return pd.DataFrame(B)
def chain(B, by="sr", y0=2006):
    o, c = [], {}
    for y in range(y0, 2027):
        h = B[B.index.year < y]; s = h.mean() / h.std() if by == "sr" else h.mean(); c[y] = s.idxmax(); o.append(B.loc[B.index.year == y, c[y]])
    return pd.concat(o), c
if __name__ == "__main__":
    for fill in "CO":
        for kc in (1., 2.):
            B = grid(fill, kc); B.to_pickle(yh.H / f"cef_grid_{fill}{int(kc)}.pkl")
            for by in ("sr", "ret"): x, c = chain(B, by); print(fill, f"costs x{kc:.0f}", by, "sr %.2f cagr %.1f dd %.1f" % stat(x), yrs(x)); 
            print({str(k): c[k] for k in (2006, 2012, 2020, 2026)})
    for n, z in (("SPY", SPY), ("average fund", AVG)): print(n, "sr %.2f cagr %.1f dd %.1f" % stat(z["2006":]))

"""Grid + yearly rolling choice for VIX-futures books. Signal at the close, filled at the next open (main) or next settlement (check)."""
from us import *
P = panel(); rv = np.sqrt((np.log(P.SPY).diff() ** 2).rolling(10).mean() * 252) * 100
rv21 = np.sqrt((np.log(P.SPY).diff() ** 2).rolling(21).mean() * 252) * 100
R = {"v3m": P.VIX / P.VIX3M, "f12": P.f1 / P.f2, "v9": P.VIX9D / P.VIX, "vf": P.VIX / P.f1}
def w_of(sig, lo, hi, a, b, vt, vrp):
    r = R[sig]; s = pd.Series(0., P.index)
    sh = (r < lo) & ((P.f1 > rv21 + vrp) if vrp is not None else True)
    s[sh] = -a; s[r > hi] = b
    if vt: s *= np.minimum(1.5, vt / (P.VVIX.fillna(90)))
    return s
G = []
for sig, (los, his) in {"v3m": ((.88, .92, .96, 1.), (1., 1.05, 9)), "f12": ((.92, .95, .98, 1.), (1., 1.04, 9)), "v9": ((.85, .9, .95, 1.), (1.05, 1.15, 9)), "vf": ((.85, .92, 1.), (1.05, 1.15, 9))}.items():
    for lo in los:
        for hi in his:
            for vt in (0, 90):
                for vrp in (None, 0, 3): G.append((sig, lo, hi, .4, .4 if hi < 9 else 0, vt, vrp))
def run(fill, cm=1.0): return pd.DataFrame({g: book(w_of(*g), P, fill=fill, cm=cm) for g in G})["2007":]
def roll(X, base, size, first=2012, key="sh"):
    """each year pick rule by past Sharpe of the vol sleeve (excess), then chain next year; base = SPY weight added."""
    out = []; pick = {}
    for y in range(first, 2027):
        past = X[:str(y - 1)]; act = (past != 0).sum() > 250
        sc = past.mean() / past.std() * act; g = sc.idxmax(); pick[y] = g; out.append(X[g][str(y)])
    o = pd.concat(out) * size + base * (P.SPY_r - P.rf).reindex(pd.concat(out).index) + P.rf.reindex(pd.concat(out).index); return o, pick
if __name__ == "__main__":
    print("versions", len(G)); 
    f = lambda d: " ".join(f"{k}={float(v)}" for k, v in d.items())
    for fill, cm in (("open", 1), ("settle", 1), ("open", 2)):
        X = run(fill, cm); S = X.mean() / X.std() * 252 ** .5
        print(fill, cm, "sharpe spread p10/50/90/max", S.quantile([.1, .5, .9, 1]).round(2).tolist(), "2019+", (X["2019":].mean() / X["2019":].std() * 252 ** .5).quantile([.1, .5, .9, 1]).round(2).tolist())
        for base, size in ((0, 1), (0, 2), (1, .5), (1, 1), (1.0, 0), (1.5, 0)):
            o, pk = roll(X, base, size); print("  base", base, "size", size, f(stats(o, P.rf)), "|19+", f(stats(o["2019":], P.rf)))
        if fill == "open" and cm == 1: print(pk); o, _ = roll(X, 0, 1); print(((1 + o).groupby(o.index.year).prod() * 100 - 100).round(0).astype(int).to_dict())
    top = S.sort_values(ascending=False).head(6); print(top.round(2).to_string())

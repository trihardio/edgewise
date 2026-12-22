"""Rolling choice over the lab's 360 versions, all run on this folder's own engine."""
import itertools, pickle, sys
from eng import *
WI = ((3, 25), (3, 45), (8, 25), (8, 45)); FI = {"any": (0, 9), "down": (1, 9), "weak": (1, .5)}; DI = ("hh5", 2., 3.)
EX = {"v0": {}, "v0c4": dict(tf=4), "h60t": dict(k2=0, f1=0, be=0), "h30t": dict(k2=0, f1=0, be=0, maxd=30), "t3h60": dict(k2=3, f1=0, be=0)}
def lead():
    own = M.h0 // 24; m = pd.concat([own, M.coin], axis=1).groupby("coin").h0.min().to_dict()
    out = []
    for r, o in zip(M.itertuples(), own):
        f = m[r.coin]; p = H.parents[3] / "data/cache/binance_vision/spot_1h" / (r.key.split(":")[1] + ".parquet")
        if p.exists():
            i = pd.read_parquet(p, columns=["close"]).index[0]; f = min(f, i.value // 86_400_000_000_000 if i.unit == "ns" else i.as_unit("ns").value // 86_400_000_000_000)
        out.append(o - f)
    return np.array(out)
def pick(c, w, f, d, fr, ld=lead()):
    dn, cv = FI[f]
    s = c[(c.age >= w[0]) & (c.age <= w[1]) & (c.down | (dn == 0)) & (c.clv5 < cv) & (c.qv14 > 3e5) & (c.day > 5)]
    if fr: s = s[ld[s.k.to_numpy()] <= 1]
    s = s.copy(); s["d"] = s.hh5.clip(upper=.6) if d == "hh5" else (d * s.vol).clip(.05, .6); return s[s.d > 0]
def roll(res, start="2020-10-01"):
    out, pk = [], []
    for Y in range(2022, 2027):
        b = max(res, key=lambda k: (lambda v: v.mean() / v.std())(res[k][start:f"{Y-1}-12-31"])); pk.append((Y, b)); out.append(res[b][str(Y)])
    return pd.concat(out), pk
def mixh():
    h = hedge(); return (.5 * h.btc + .5 * h.alt - .00105 * .5 * h.turn).to_numpy()
if __name__ == "__main__":
    c = candidates(); mix = mixh(); res = {}
    for g in itertools.product(WI, FI, DI, EX, (0, 1)):
        t = trades(pick(c, g[0], g[1], g[2], g[4]), **EX[g[3]]); res[g] = book(t, mix)[0]
    pickle.dump(res, open(H / "data/grid.pkl", "wb"))
    r, pk = roll(res); print(stats(r)); print(pk)
    sh = pd.Series({k: v["2021":].mean() / v["2021":].std() * 365 ** .5 for k, v in res.items()}); print(sh.describe().round(2).to_dict())

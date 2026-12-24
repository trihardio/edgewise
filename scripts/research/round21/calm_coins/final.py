"""The claim: each 1 January take the five versions with the best past Sharpe out of 120 (3 wildness measures, 2 universes, 2 short widths, stop or none, 5 market
gates: always, bull, bear, broad, narrow), equal parts, trade the year. Writes returns_calm_in_bulls.csv; then costs x2, luck, leverage and a second engine."""
from chain import chain
from lib import *

O = pd.concat([pd.read_parquet(HERE / f"data/gated_{s}.parquet") for s in ("vol30", "vol90", "vol180")], axis=1)
O = O[O.index >= "2020-07-01"]
P = perps()
U1 = P.uni(100)
b, C = pd.Series(P.c[:, P.btc]), pd.DataFrame(P.c)
br = pd.Series(((C > C.rolling(50, min_periods=40).mean()).to_numpy() & U1).sum(1) / np.maximum(U1.sum(1), 1))
m = b.rolling(200, min_periods=100).mean()
GT = {"always": np.ones(len(b), bool), "bull": (b > m).to_numpy(), "bear": (b < m).to_numpy(), "broad": (br > .6).to_numpy(), "narrow": (br < .4).to_numpy()}


def weights(name):
    s, top, q, stop, gate = name.split("|")
    L, K = legs(P, P.sig(s), P.uni(int(top)), float(q), ql=.2)
    return .5 * np.r_[0, GT[gate][:-1].astype(float)][:, None] * (L - K), float(stop)


x, X2, memo = [], [], {}
for y in range(2022, 2028):
    p = O[O.index.year < y]
    pk = (p.mean() / p.std()).nlargest(5).index
    print(y, list(pk))
    if y < 2027:
        x.append(O.loc[O.index.year == y, pk].mean(axis=1))
        for c in pk:
            if c not in memo:
                W, st = weights(c)
                memo[c] = run(P, W, stop=st, k=2, stop_slip=.02)
        X2.append(pd.concat([memo[c] for c in pk], axis=1).loc[lambda d, y=y: d.index.year == y].mean(axis=1))
x, X2 = pd.concat(x), pd.concat(X2)
x.rename("ret").rename_axis("date").to_csv(HERE / "returns_calm_in_bulls.csv")
line("claim", x, "final", start="2022-01-01")
line("claim, costs x2 and stops 2% worse", X2, "final", start="2022-01-01")
y = (1 + x).groupby(x.index.year).prod()
line("without best year", x[x.index.year != y.idxmax()], start="2022-01-01")
top = x.nlargest(10).index
line("without best 10 days", x.drop(top), start="2022-01-01")
print("worst day", round(x.min() * 100, 1), "days in the market", int((x != 0).sum()), "monthly win", f"{((1 + x).resample('ME').prod() > 1).mean():.0%}")
rng = np.random.default_rng(1)
v = x.to_numpy()
for lev in (1, 1.5, 2, 3):
    z = x * lev
    half = np.mean([np.min(np.cumprod(1 + lev * np.concatenate([v[i:i + 30] for i in rng.integers(0, len(v) - 30, 61)]))) < .5 for _ in range(2000)])
    line(f"leverage {lev} (falls under half within 5 years: {half:.1%})", z, start="2022-01-01")
# second engine: the four accounts' targets averaged, resized every day, no stop; and 28-day trade count
nm = "vol180|100|0.2|0|bull"
W, _ = weights(nm)
T = np.zeros_like(W)
for j in range(4):
    rows = np.maximum((np.arange(len(W)) - j * 7) // 28 * 28 + j * 7, 0)
    T += W[rows] / 4
g_ = (T * (np.nan_to_num(P.ret) - P.fp)).sum(1)
prev = np.vstack([T[:1] * 0, T[:-1] * (1 + np.nan_to_num(P.ret[:-1]))])
z = pd.Series(g_ - (np.abs(T - prev) * P.side).sum(1), P.idx)
line("second engine, resized daily, vol180 bull no stop", z)
line("lab engine, same version", O[nm])

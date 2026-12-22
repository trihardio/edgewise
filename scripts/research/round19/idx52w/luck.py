"""Luck checks for the leaders book (top tenth by smooth momentum, within 5% of the year high, 10 names, 3 ATR trail, breadth over 40%):
the same exits, gate, costs and slots with names drawn at random from wider and wider sets; and holding the whole tier."""
from cache import *
from concurrent.futures import ProcessPoolExecutor
P, F, S = fast(); idx = P["idx"]; a, b = idx.searchsorted(pd.Timestamp("2006-01-01")), len(idx); g = F["br"] > .4; U = F["U"]; C = P["Cf"]
trend = U & (F["ma50"] > F["ma200"]) & (C > F["ma50"]); q = np.isfinite(F["rsm"])
SET = {"rule": trend & (F["rsm"] >= .9) & (F["hi"] >= .95), "any tradable stock": U & q, "any in an uptrend": trend, "uptrend near high": trend & (F["hi"] >= .95), "uptrend near high, not leaders": trend & (F["hi"] >= .95) & (F["rsm"] < .9), "leaders not near high": U & (F["rsm"] >= .9) & (F["hi"] < .9), "near high, weak half": U & (F["hi"] >= .95) & (F["rsm"] < .5)}
W = {"06-10": ("2006", "2010"), "11-19": ("2011", "2019"), "20-26": ("2020", "2026"), "11-26": ("2011", "2026")}


def one(x):
    n, sd = x; K = np.random.default_rng(sd).random(C.shape).astype("float32") if sd >= 0 else F["rsm"]; s = SET[n] & g[:, None]
    e, T = sim(P, F, s, a, b, key=K, N=10, eq_w=True, wmax=.1, T=None, entry="open", gate=g); r = e.pct_change().fillna(0); return n, sd, e.attrs["expo"], *[v for w in W.values() for v in met(r[w[0]:w[1]])]


if __name__ == "__main__":
    J = [("rule", -1)] + [(n, s) for n in SET for s in range(25)]
    with ProcessPoolExecutor(3) as ex: X = pd.DataFrame(list(ex.map(one, J)), columns=["set", "seed", "expo"] + [f"{k} {w}" for w in W for k in ("cagr", "sh", "dd")])
    X.to_csv(ME / "out/luck.csv", index=False); print("rule, own order:", X.iloc[0, 2:].astype(float).round(2).to_dict()); Y = X[X.seed >= 0].groupby("set", sort=False); c = ["expo", "cagr 11-19", "sh 11-19", "cagr 20-26", "sh 20-26", "cagr 11-26", "sh 11-26", "dd 11-26"]
    print("median\n", Y[c].median().round(2).to_string()); print("95th percentile\n", Y[c].quantile(.95).round(2).to_string())
    ret = pd.DataFrame(C, idx).pct_change().where(pd.DataFrame(U, idx).shift(1).fillna(False).astype(bool)).mean(axis=1).fillna(0); X1 = pd.Series(P["X"], idx).pct_change().fillna(0)
    for n, r in (("hold the tier, equal weight, no cost", ret), ("IHSG", X1)): print(n, {w: np.round(met(r[v[0]:v[1]]), 2).tolist() for w, v in W.items()}, years(r["2011":]))

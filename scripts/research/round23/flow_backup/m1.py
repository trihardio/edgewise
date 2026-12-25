"""Directional backup: does the whole market's taker buying, crowd, funding, premium, open interest or forced side say where bitcoin or the 100 most traded coins go next? Position -1..1 from each reading's rank in its own last year, times a swings target. Chosen each January from the past."""
from c import *
core, v2, P, G = flow(); di = P.idx.tz_localize(None); u = P.uni(100); Ru = P.net.where(u); btc = P.net["binance:BTCUSDT"].set_axis(di); alt = Ru.mean(axis=1).set_axis(di); rows = []
w = lambda x: pd.DataFrame(np.where(u, x, np.nan)).median(axis=1).set_axis(di); qv = P.qv.where(u); S = {"taker": ((P.taker * qv).sum(axis=1) / qv.sum(axis=1)).set_axis(di), "taker middle coin": w(P.taker), "taker btc": P.taker["binance:BTCUSDT"].set_axis(di), "crowd": w(np.log(P.fact("ls_mean"))), "tops": w(np.log(P.fact("tta_mean"))), "funding": w(P.fund), "premium": w(P.fact("prem")), "open interest": w(np.log(P.fact("oiv_last") / P.med)), "breadth": (P.c > P.c.shift(30)).where(u).mean(axis=1).set_axis(di), "volume": np.log(qv.sum(axis=1)).set_axis(di)}
X, X2 = {}, {}
for t_, y, c in (("btc", btc, 7e-4), ("alts", alt, 1.7e-3)):
    v = y.rolling(40).std().shift(1) * 365 ** .5; size = (.15 / v).clip(upper=1.5)
    for k, s in S.items():
        for n in (3, 7, 21):
            a = s.rolling(n, min_periods=n // 2 + 1).mean()
            for how, b in (("level", a), ("change", a - a.shift(30))):
                r = (b.rolling(365, min_periods=180).rank(pct=True) * 2 - 1).shift(1)
                for sg in (1, -1):
                    q = (sg * r * size).fillna(0); tn = (q - q.shift(1).fillna(0)).abs(); X[f"{t_}|{k}|{n}|{how}|{sg}"] = q * y - tn * c; X2[f"{t_}|{k}|{n}|{how}|{sg}"] = q * y - 2 * tn * c
X, X2 = pd.DataFrame(X)["2021":].fillna(0), pd.DataFrame(X2)["2021":].fillna(0); s = X["2022":].apply(sh); print("versions", X.shape[1], "best since 2022:", s.nlargest(8).round(2).to_dict()); fl = pd.read_parquet(D / "a1.parquet")["v2+trend, vt"]
for K in (5, 10, 20):
    o, o2 = [], []
    for y in range(2022, 2027): h = X[:f"{y-1}-12-30"]; p = h.apply(sh).nlargest(K).index; o.append(X.loc[str(y), p].mean(axis=1)); o2.append(X2.loc[str(y), p].mean(axis=1))
    x, x2 = pd.concat(o), pd.concat(o2); q = line(f"January choice, best {K}", x, x2); print("     with Flow", round(x.corr(fl), 2), "with btc", round(x.corr(btc), 2)); rows.append(["market timing", f"best {K}", round(q["cagr"], 1), round(q["sh"], 2), round(q["dd"], 1), X.shape[1]])
H = pd.DataFrame({"h1": X["2021":"2023"].apply(sh), "h2": X["2024":].apply(sh)}); print("Sharpe 2021-23 against 2024-26 across versions, correlation", round(H.corr().iloc[0, 1], 2)); log(rows + [["market timing version", k, "", round(v, 2), "", ""] for k, v in s.items()])

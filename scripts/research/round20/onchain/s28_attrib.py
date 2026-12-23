"""What is the drain book made of? The rolling chain (perps, 1x) against BTC, the alt market, low volatility, momentum, size and the closest round 19 books; the same procedure with scores cleaned of volatility; refreshed once a week; by market state; other start months."""
import numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
from lib import H, D, st, yr, log
from drainlib import X, U, P, IDX, SIG, HS, weights, pnl, chain, live
x = pd.read_csv(H / "returns_exchange_drain.csv", index_col=0, parse_dates=True).ret; L = np.log; lc = L(P.c.where(P.c > 0)); vol = lc.diff().rolling(60, min_periods=40).std().shift(1); C = {"low vol": -vol, "mom30": lc.diff(30).shift(1), "small": -L(P.liq)}; B = {k: pnl(weights(s.to_numpy(), 21, True), 1, True)["2024":] for k, s in C.items()}
btc = pd.read_parquet(D / "cm/btc.parquet").set_index("day").PriceUSD.pct_change().reindex(x.index); ew = (P.live.div(P.live.sum(axis=1), axis=0) * P.r.fillna(0)).sum(axis=1).reindex(x.index); R19 = H.parents[1] / "round19"
def r19(p): d = pd.read_csv(R19 / p); return pd.Series(d.iloc[:, 1].to_numpy(), pd.to_datetime(d.iloc[:, 0], utc=True, format="mixed").dt.tz_localize(None).dt.normalize()).groupby(level=0).sum().reindex(x.index)
def reg(cols):
    d = pd.concat({"y": x, **cols}, axis=1).dropna(); w = d.groupby(np.arange(len(d)) // 5).sum(); A = np.c_[np.ones(len(w)), w[list(cols)]]; b, *_ = np.linalg.lstsq(A, w.y, rcond=None); e = w.y - A @ b; se = np.sqrt(np.diag(np.linalg.inv(A.T @ A)) * e.var(ddof=A.shape[1])); return "alpha %.1f%% a year t %.1f | " % (b[0] * 73 * 100, b[0] / se[0]) + " ".join(f"{c} {v:+.2f}(t{v / s:.1f})" for c, v, s in zip(cols, b[1:], se[1:]))
print("chain", st(x), yr(x)); print("BTC and alts:", reg({"btc": btc, "alts": ew})); print("plus styles:", reg({"btc": btc, "alts": ew, **B})); print("plus round 19:", reg({"alts": ew, "low vol": B["low vol"], "failed bounce": r19("review_rescue_crypto/returns_failed_bounce_corrected.csv"), "flow v2": r19("flowbook/returns_flow_v2.csv")}))
print("low vol book itself", st(B["low vol"]), yr(B["low vol"])); up = btc.rolling(30).sum().shift(1) > 0; print("BTC up last 30 days", st(x[up]), "| down", st(x[~up])); big = ew.abs() > .06; print("days the alt market moved over 6%: n", int(big.sum()), "sum %.1f%%" % (x[big].sum() * 100), "| worst days", (x.nsmallest(3) * 100).round(1).to_dict())
rows = []
def clean_(s):                                                                                                                                 # rank left after taking out volatility and momentum ranks, day by day
    a = pd.DataFrame(np.where(live, s, np.nan)).rank(axis=1, pct=True).to_numpy(); out = np.full_like(a, np.nan); V, M = vol.to_numpy(), C["mom30"].to_numpy()
    for i in range(len(a)):
        m = np.isfinite(a[i]) & np.isfinite(V[i]) & np.isfinite(M[i])
        if m.sum() < 15: continue
        rk = lambda z: z[m].argsort().argsort() / m.sum() - .5  # noqa: E731
        A = np.c_[np.ones(m.sum()), rk(V[i]), rk(M[i])]; out[i, m] = a[i, m] - A @ np.linalg.lstsq(A, a[i, m], rcond=None)[0]
    return out
S2 = {k: clean_(s) for k, s in SIG.items()}; z = chain({(e, n, h): weights(s, h, True) for (e, n), s in S2.items() for h in HS}, 5, 1, True)[0]; rows.append(dict(name="drain cleaned of vol and momentum, rolling", **st(z), note=yr(z))); print("scores cleaned of volatility and momentum, same procedure", st(z), yr(z), "t %.1f" % (z.mean() / z.std() * len(z) ** .5))
wd = pd.Series(np.arange(len(IDX)) % 7 == 0, IDX); S3 = {k: pd.DataFrame(np.where(wd.to_numpy()[:, None], s, np.nan)).ffill(limit=6).to_numpy() for k, s in SIG.items()}; z = chain({(e, n, h): weights(s, h, True) for (e, n), s in S3.items() for h in HS}, 5, 1, True)[0]; rows.append(dict(name="drain weekly refresh, rolling", **st(z), note=yr(z))); print("balances refreshed once a week", st(z), yr(z))
S4 = {k: pd.DataFrame(s).shift(5).to_numpy() for k, s in SIG.items()}; z = chain({(e, n, h): weights(s, h, True) for (e, n), s in S4.items() for h in HS}, 5, 1, True)[0]; print("five days later", st(z), yr(z)); rows.append(dict(name="drain 5 days late, rolling", **st(z), note=yr(z)))
S5 = {k: np.where(P.liq.to_numpy() > 5e6, s, np.nan) for k, s in SIG.items()}; z = chain({(e, n, h): weights(s, h, True) for (e, n), s in S5.items() for h in HS}, 5, 1, True)[0]; print("only coins over $5M a day", st(z), yr(z)); rows.append(dict(name="drain liquid, rolling", **st(z), note=yr(z)))
for e in ("bybit", "bitget", "mean rank", "all"): z = chain({(k[0], k[1], h): weights(s, h, True) for k, s in SIG.items() if k[0] == e for h in HS}, 5, 1, True)[0]; print("  source fixed:", e, st(z), yr(z))
z = chain({(k[0], k[1], h): weights(s, h, True) for k, s in SIG.items() if k[0] not in ("bybit", "all", "mean rank") for h in HS}, 5, 1, True)[0]; print("  no Bybit at all", st(z), yr(z)); rows.append(dict(name="drain without Bybit, rolling", **st(z), note=yr(z))); log("drain attribution", rows)

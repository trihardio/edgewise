"""Dollars arriving at exchanges as a size dial: stablecoin balances of the exchanges (own flows, wallets added taken out) over 3 to 60 days. BTC and ETH, alone and on top of trend, by exchange, with the whole test repeated on flows moved in time."""
import sys, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
from lib import st, yr, log, ex_best
from cexlib import load, IDX
from sig import load as cm, stable
X = load(); P = {k: cm(k).PriceUSD.reindex(pd.date_range("2022-01-01", "2026-12-22")) for k in ("btc", "eth")}; ST = ("USDT", "USDC", "BUSD", "FDUSD", "TUSD", "DAI", "USD1", "USDE"); S0 = "2023-02-01"; cash, fl, per = pd.Series(0., IDX), pd.Series(0., IDX), {}
for e, (q, _) in X.items():
    a = [c for c in ST if c in q]; x = q[a]; d = x.diff().where(x.pct_change(fill_method=None).abs() < .25, 0).fillna(0).sum(axis=1); b = x.fillna(0).sum(axis=1); per[e] = (d, b); cash += b; fl += d; print(f"{e:12s} dollars now $%.1fB" % (b.iloc[-1] / 1e9), "flow a year $B", (d.groupby(d.index.year).sum() / 1e9).round(1).to_dict())
tr = {k: (sum((p > p.rolling(n).mean()) * 1. for n in (50, 100, 150, 200)) / 4) for k, p in P.items()}; R = {k: p.pct_change() for k, p in P.items()}
def pn(w, k, cost=.0012): w = w.reindex(IDX).fillna(0)[S0:]; r = R[k].reindex(w.index).fillna(0); return w * r - cost * w.diff().abs().fillna(0)
# clock: a balance dated d is read at 00:00 of d, which is the close labelled d-1 in Coin Metrics; it trades one full day later, at 00:00 of d+1, and earns the return labelled d+1
def on(f, b, n, z=False): x = f.rolling(n).sum() / b.rolling(n).mean(); x = x - x.rolling(180, min_periods=60).median() if z else x; return (x > 0).shift(1).fillna(False) * 1.
rows = []
for k in P:
    t = tr[k].shift(1); base = pn(t, k); print(k, "hold", st(pn(t * 0 + 1, k)), "| trend", st(base), yr(base))
    for n in (3, 7, 14, 30, 60):
        o = []
        for z in (False, True): g = on(fl, cash, n, z); a, c, d = pn(g, k), pn(t.reindex(IDX) * g, k), pn(t.reindex(IDX) * (.5 + .5 * g), k); o.append(f"{'above habit' if z else 'inflow'}: alone {st(a)['cagr']:.0f}/{st(a)['sh']:.2f}/{st(a)['dd']:.0f} with trend {st(c)['cagr']:.0f}/{st(c)['sh']:.2f}/{st(c)['dd']:.0f}, half dial {st(d)['cagr']:.0f}/{st(d)['sh']:.2f}/{st(d)['dd']:.0f}"); rows += [dict(name=f"{k} cash {n}d z{int(z)} {m}", **st(v)) for m, v in (("alone", a), ("trend", c), ("dial", d))]
        print("  ", n, "days:", " | ".join(o))
g = on(fl, cash, 30); a = pn(g, "btc"); print("BTC held while dollars flowed in over 30 days", yr(a), "in the market %.0f%%" % (g[S0:].mean() * 100), "2x cost", st(pn(g, "btc", .0024))["cagr"], "| by exchange", {e: st(pn(on(*v, 30), "btc"))["sh"] for e, v in per.items()}, "| 3-day", {e: st(pn(on(*v, 3), "btc"))["sh"] for e, v in per.items()})
s = stable()["all"]; g2 = (np.log(s.where(s > 0)).diff(30) > 0).shift(2).reindex(IDX).fillna(False) * 1.; print("against all stablecoins issued, 30 days: agree %.0f%% of days," % ((g2 == g)[S0:].mean() * 100), "that alone", st(pn(g2, "btc")))
V = [(n, z) for n in (3, 7, 14, 30, 60) for z in (False, True)]
def roll(f, b, k, dial):                                                                                                                                                # each half year from 2024 take the best three horizons so far
    t = tr[k].shift(1).reindex(IDX); W = pd.DataFrame({str(v): ((t * on(f, b, *v)) if dial == "trend" else on(f, b, *v)).astype(float) for v in V}); Q = pd.DataFrame({v: pn(W[v], k) for v in W}); w = pd.Series(0., IDX)
    for h in pd.date_range("2024-01-01", IDX[-1], freq="6MS"): p = Q[Q.index < h]; i = (p.mean() / p.std()).astype(float).nlargest(3).index; m = (IDX >= h) & (IDX < h + pd.DateOffset(months=6)); w[m] = W.loc[m, list(i)].mean(axis=1)
    return pn(w, k)["2024":]
rng = np.random.default_rng(1); N = int(sys.argv[1]) if len(sys.argv) > 1 else 200
for k in P:
    for dial in ("alone", "trend"):
        x = roll(fl, cash, k, dial); q = []
        for i in range(N): j = int(rng.integers(60, len(IDX) - 60)); q.append(st(roll(pd.Series(np.roll(fl.to_numpy(), j), IDX), cash, k, dial))["sh"])
        b = pn(tr[k].shift(1), k)["2024":]; rows.append(dict(name=f"rolling cash {k} {dial}", **st(x), note=yr(x))); print(f"ROLLING 2024 on, {k} {dial}", st(x), yr(x), "| plain trend", st(b), yr(b), "| moved in time: 95th %.2f, as good %.3f" % (np.quantile(q, .95), np.mean(np.array(q) >= st(x)["sh"])))
log("exchange dollars", rows)

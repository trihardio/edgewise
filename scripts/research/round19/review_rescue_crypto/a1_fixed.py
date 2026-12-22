import pickle, sys
from eng import *
D = load(); rsi, E = indicators(D["C4"]); rk = ranks(D["QV"], skip=D["b"]); pickle.dump((rsi, E, rk), open(H / "data/ind.pkl", "wb"))
sig = signals(D["C4"], rsi, E[200], rk); print(len(sig[0]), "signals")
for nm, kw in {"lab spec, BTC funding free": {}, "BTC funding charged": dict(btc_fund=True), "charged, no stop": dict(btc_fund=True, stop=0), "charged, costs x2": dict(btc_fund=True, cc=.003, cb=.0014),
               "no funding at all": dict(coin_fund=False)}.items():
    r, t, g = run(D, sig, **kw); print(nm, stat(r), "trades", len(t), t.why.value_counts().to_dict(), "avg slots %.1f" % g.mean(), "win %.2f" % (t.ret > 0).mean())
    r.to_pickle(H / f"data/fixed_{'btcf' if kw.get('btc_fund') else 'free'}_{kw.get('stop', .5)}_{kw.get('cc', .0015)}.pkl"); t.to_pickle(H / f"data/t_{nm[:12].replace(' ', '_')}.pkl")

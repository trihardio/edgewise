"""Which coins made and lost the money, over every coin account together.  SNAP=<folder> coins.py"""
import env, glob, json, os
import numpy as np, pandas as pd
P, W = {}, {}
for f in glob.glob(str(env.SNAP / "forward-bot/*.json")):
    j = json.load(open(f)); n = os.path.basename(f)[:-5]
    if not isinstance(j.get("coins"), dict) or not j.get("positions") or not isinstance(j["positions"], dict): continue
    if n in ("hlp_vault", "pump_echo"): continue
    P[n] = pd.Series({k.replace("BYBIT:", "").replace("BINANCE:", "").removesuffix(".P"): float(v) for k, v in j["coins"].items() if isinstance(v, (int, float))}).groupby(level=0).sum()
    q = pd.Series({k.replace("BINANCE:", "").removesuffix(".P"): v.get("qty", 0) * (v.get("price") or 0) for k, v in j["positions"].items() if isinstance(v, dict)}, dtype=float)
    for x in j.get("shorts") or []:
        if isinstance(x, dict) and x.get("sym") and x.get("size"): q[x["sym"]] = q.get(x["sym"], 0) - x["size"] * x.get("left", 1)
    W[n] = q
p, w = pd.DataFrame(P).fillna(0), pd.DataFrame(W).fillna(0)
tot = p.sum(axis=1).sort_values()
print("books", p.shape[1], "coins", p.shape[0], "sum", round(tot.sum()))
g = lambda s: " ".join(f"{k.replace('USDT','')}:{v:.0f}({(p.loc[k]<0).sum()}-/{(p.loc[k]>0).sum()}+,net {w.sum(axis=1).get(k,0)/1e3:.0f}k)" for k, v in s.items())
print("LOST", g(tot.head(14))); print("MADE", g(tot.tail(14)[::-1]))
print("five worst coins make", round(tot.head(5).sum()), "; without them", round(tot.sum() - tot.head(5).sum()))
net, gross = w.sum(axis=1), w.abs().sum(axis=1)
print("gross of all books $%.0fk, net per coin added up $%.0fk: %.0f%% of it cancels if traded in one account" % (gross.sum() / 1e3, net.abs().sum() / 1e3, 100 * (1 - net.abs().sum() / gross.sum())))
big = [c for c in w if w[c].abs().sum() > 20000]; C = w[big].corr(); u = C.to_numpy()[np.triu_indices(len(big), 1)]
print(len(big), "books; likeness of positions: mean", round(u.mean(), 2)); print(C.round(1).rename(columns=lambda c: c[:6]).to_csv(sep=" "))

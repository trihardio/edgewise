"""Cheap against dear: yearly fees over market value. Supply is today's, walked back with the unlock schedule where one exists (a small look-ahead)."""
import json, sys, importlib.util
from llama_t2 import *
ll = json.load(open(H / "data/llama_protocols.json")); ch = json.load(open(H / "data/ll_chains.json")); base = {k.split(":")[1][:-4]: k for k in P.cols}
for b in list(base):
    if b.startswith("1000"): base.setdefault(b[4:], base[b])
cg = json.load(open(H / "data/cg_mcap.json"))      # symbol: circulating supply, CoinGecko markets page
sup = pd.Series({base[s]: v for s, v in cg.items() if s in base}); mult = pd.Series({k: 1000. if ":1000" in k and "1000000" not in k else 1. for k in P.cols})
sp = importlib.util.spec_from_file_location("facts", H.parents[1] / "round18/sleeves/facts.py"); sys.path.insert(0, str(H.parents[1] / "round18/sleeves"))
SU = pd.DataFrame(1., index=P.idx, columns=P.cols)
try:
    F = importlib.util.module_from_spec(sp); sp.loader.exec_module(F); g30 = F.supply(P.idx, P.cols)["last30"]      # growth over 30 days
    back = np.log1p(g30.clip(0, 5)).fillna(0) / 30; SU = np.exp(-(back[::-1].cumsum()[::-1] - back))
except Exception as e: print("no schedule", e)
mc = P.c.shift(1) / mult * sup.reindex(P.cols) * SU
print("coins with market value", mc.notna().sum(axis=1).iloc[-30])
for k in ("fees", "rev"):
    x = L[k].where(L[k].rolling(30, min_periods=20).mean() > 300)
    for n in (30, 90, 180):
        y = np.log(x.rolling(n, min_periods=int(n * .7)).mean() * 365 / mc)
        for q in (.2, .3): show(f"{k}/mcap {n} q{q}", y, q)
    y = np.log(x.rolling(30, min_periods=20).mean() * 365 / mc); show(f"{k}/mcap + val change", y.where(u).rank(axis=1, pct=True) + (gr(x, 30, 180) - (lc.rolling(30).mean() - lc.rolling(180, min_periods=30).mean())).where(u).rank(axis=1, pct=True))

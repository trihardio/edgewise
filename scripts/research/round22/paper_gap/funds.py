"""Discount Snapback: how many NAVs were old when it decided, and what the rule picks with the NAVs as they are now."""
import env, json, pickle, sys, time
import numpy as np, pandas as pd, yfinance as yf
from lemma.forwardtest import us_discount as ud, stock_book as sb
env.patch()
real = yf.download
def one(syms, **k): k["threads"] = False; return real(syms, **k)
yf.download = one
p = env.HERE / "data/funds.pkl"; funds = json.loads(ud.FUNDS.read_text())
if not p.exists():
    start = pd.Timestamp("2026-12-23") - pd.Timedelta(days=ud.HISTORY)
    t0 = time.time(); prices = sb.yahoo(funds, start); navs = sb.yahoo([f"X{s}X" for s in funds], start)
    pickle.dump({"prices": prices, "navs": {s[1:-1]: f for s, f in navs.items()}, "at": time.time()}, open(p, "wb")); print("read", len(prices), len(navs), round(time.time() - t0), "s")
G = pickle.load(open(p, "rb"))
N = pd.DataFrame({s: f["close"] for s, f in G["navs"].items()}); C = pd.DataFrame({s: f["close"] for s, f in G["prices"].items()})
print("read at", pd.Timestamp(G["at"], unit="s"))
same = (N == N.shift(1)); 
for d in N.index[-8:]: print(d.date(), "NAVs", int(N.loc[d].notna().sum()), "same as the row before", int(same.loc[d].sum()), "| usual share", round(float(same.iloc[-260:-10].sum(axis=1).median()), 1))
held0 = list(env.ledger("us_discount")["positions"])
def picks(session, held, navs):
    x = ud.panel({s: f.loc[:session] for s, f in G["prices"].items()}, {s: f.loc[:session] for s, f in navs.items()})
    f = ud.facts(x, [session])[session]; s, sp = ud.forecast(f), ud.spreads(x).loc[session].fillna(0.004)
    sell, buy = ud.pick(s, sp, held); return s, sell, buy
for d, held in (("2026-12-21", []), ("2026-12-22", held0), ("2026-12-23", held0)):
    d = pd.Timestamp(d); s, sell, buy = picks(d, held, G["navs"]); print(d.date(), "held", len(held), "sell", sell, "buy", buy, "| rank of ledger names", {k: int(s.rank(ascending=False).get(k, -1)) for k in held0})
# 23 December without the NAVs that only repeat the 22nd
d = pd.Timestamp("2026-12-23"); old = [s for s in N if same.loc[d, s]]
fixed = {}
moved = (N.pct_change(fill_method=None).loc[d])[[s for s in N if s not in old]]
div = pd.Series({s: float(G["prices"][s].loc[d, "div"]) if s in G["prices"] and d in G["prices"][s].index else 0.0 for s in N})
print("old NAVs", len(old), "of them with a payout that day", {s: round(div[s], 3) for s in old if div[s] > 0}, "| TYG" , "TYG" in old)
for s, f in G["navs"].items():
    g = f.copy()
    if s in old: g.loc[d, "close"] = g["close"].loc[:d].iloc[-2] - div[s]          # at least the payout has left the fund
    fixed[s] = g
s0, sell, buy = picks(d, held0, G["navs"]); s1, sell1, buy1 = picks(d, held0, fixed)
print("as decided: sell", sell, "buy", buy, "| payout taken off old NAVs: sell", sell1, "buy", buy1)
print({k: (round(100 * s0.get(k, np.nan), 2), round(100 * s1.get(k, np.nan), 2)) for k in {*held0, *buy, *buy1, "TYG"}})

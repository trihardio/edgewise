"""(a) funding, price and cost of the nine daily books by day, ledger against own rebuild; (b) entry prices of the event books against 1-minute bars; (c) carry pairs' funding."""
import env, sys
sys.argv = sys.argv[:1]
import numpy as np, pandas as pd
from sim import run, px, fund, MID, DATA, D0, M
f = lambda t: pd.Timestamp(t, unit="s").strftime("%d %H:%M")
for name in ("flow_book", "trend_book", "flow_v2", "flow_machine", "ml_book", "ml_picker", "miner_all", "big_money_lean"):
    L = env.ledger(name); W = pd.read_parquet(DATA / f"w_{name}.parquet"); W.columns = [int(c) for c in W.columns]
    d = [x for x in L["days"] if x["t"] >= D0]; t = [x["t"] for x in d]
    r = run(t, [W[pd.Timestamp(x, unit="s").day][lambda s: s.abs() > 0] for x in t], eq0=1e5 if len(d) == len(L["days"]) else L["days"][0]["equity"])
    for x, (_, y) in list(zip(d, r.iterrows()))[1:]:
        print(name, f(x["t"]), "price", x["price"], round(y.price, 1), "| funding", x["funding"], round(y.fund, 1), "| cost", x["cost"], round(y.cost, 1))
def bar(s, t): i = M.index.searchsorted(int(t * 1000), side="right") - 1; return M[s].iloc[i], M[s].iloc[min(i + 1, len(M) - 1)]
print("-- entries: ledger price, this minute's open, next minute's open")
for l in env.ledger("team_fund_exit")["open"]:
    for g in l["legs"]: print("team_fund_exit", g["sym"], f(l["opened"]), g["entry"], *bar(g["sym"], l["opened"]))
for l in env.ledger("upgrade_fade")["lots"][:1]: print("upgrade_fade", l["sym"], f(l["opened"]), l["entry"], *bar(l["sym"], l["opened"]))
for p in env.ledger("bounce_short")["shorts"]: print("bounce_short", p["sym"], f(p["opened"]), p["entry"], *bar(p["sym"], p["opened"]), "BTC", p["btc_entry"], *bar("BTCUSDT", p["opened"]))
p = env.ledger("venue_fade")["shorts"][0]; print("venue_fade DIA", f(p["opened"]), p["entry"], *bar("DIAUSDT", p["opened"]))
i = M.index.searchsorted(int(MID[24] * 1000)); print("DIA by minute from 00:00:", M["DIAUSDT"].iloc[i:i+16].round(4).tolist())
print("DIA funding per coin 00:06 to 06:00", round(fund("DIAUSDT", p["opened"], MID[24] + 6 * 3600 + 5) / p["entry"], 5), "ledger", round(p["funding"] / p["size"], 5))
for test in ("00:00",):
    e = float(M["DIAUSDT"].iloc[i]); q = 10000 / e; last = float(p["price"])
    print("test-style entry", e, "price pnl", round(10000 - q * last, 1), "funding", round(q * fund("DIAUSDT", MID[24] + 1, MID[24] + 6 * 3600 + 5), 1), "| ledger price pnl", round(10000 * (1 - last / p["entry"]), 1), "funding", round(p["funding"], 1))
for h in env.ledger("small_coin_carry")["pairs"]:
    s = h["c"] + "USDT"
    if h["p"] == "binance" and s in M: print("carry", h["c"], "perp entry", h["P0"], *bar(s, h["opened"]), "funding", round(h["fund"], 2), round(h["q"] * fund(s, h["opened"], MID[24] + 1000), 2))

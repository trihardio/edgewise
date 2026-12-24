"""The last 15-minute market of every hour and the hourly ladder settle on the same average: their quotes side by side. ladder.py dl | ladder.py nov|dec"""
import datetime as dt
from zoneinfo import ZoneInfo
from lib import *
UTC, NY = dt.timezone.utc, ZoneInfo("America/New_York")
if sys.argv[1] == "dl":
    from kal import get, fl
    for c, step in (("BTC", 100.), ("ETH", 5.)):
        l = lists(f"KX{c}15M"); l = l[(l.c >= "2026-11-02") & (l.c < "2026-12-24") & (l.c.dt.minute == 0)]; R = []; miss = 0
        for i, (t, x) in enumerate(l.iterrows()):
            e = dt.datetime.fromtimestamp(int(x.close), NY).strftime("%y%b%d%H").upper(); k0 = np.floor(x.strike / step) * step; ks = [k0 + a * step for a in range(-2, 4)]; T = [f"KX{c}D-{e}-T{k - .01:.2f}" for k in ks]
            try: M = get("/markets/candlesticks", market_tickers=",".join(T), start_ts=int(x.open), end_ts=int(x.close), period_interval=1).get("markets", [])
            except RuntimeError as er: miss += 1; continue
            if not M: miss += 1
            for m in M:
                for q in m["candlesticks"]: R.append((t, m["market_ticker"], float(m["market_ticker"].split("-T")[1]), q["end_period_ts"], fl(q["yes_bid"]["close_dollars"]), fl(q["yes_ask"]["close_dollars"])))
            if i % 300 == 299: print(c, i + 1, "missing", miss, len(R), flush=True)
        pd.DataFrame(R, columns="t d K ts bid ask".split()).to_parquet(D / f"data/ladder_{c}.parquet"); print(c, "hours", len(l), "missing", miss, "rows", len(R), flush=True)
    sys.exit()
nov = sys.argv[1] == "nov"; A = []
for c in ("BTC", "ETH"):
    f = D / f"data/ladder_{c}.parquet"
    if not f.exists(): continue
    l = lists(f"KX{c}15M"); q = quotes("c", l[(l.c.dt.minute == 0) & (l.c >= "2026-11-02")]).join(l[["yes", "c", "strike", "open"]], on="t"); q["ts"] = q.open + 60 * q.k; d = pd.read_parquet(f); lo = d[d.K < d.t.map(l.strike)].sort_values("K").groupby(["t", "ts"]).last(); hi = d[d.K >= d.t.map(l.strike)].sort_values("K").groupby(["t", "ts"]).first()
    A.append(q.join(lo[["K", "bid", "ask"]].add_suffix("_lo"), on=["t", "ts"]).join(hi[["K", "bid", "ask"]].add_suffix("_hi"), on=["t", "ts"]).assign(coin=c))
j = pd.concat(A, ignore_index=True).dropna(subset=["K_lo", "K_hi"]); j = j[((j.c < "2026-12-01") == nov) & j.k.between(1, 14) & (j.bid > 0) & (j.ask < 1)].copy(); j["mid"] = (j.bid + j.ask) / 2; print("rows", len(j), "markets", j.t.nunique(), j.c.min(), j.c.max(), "ladder spread", round(100 * (j.ask_lo - j.bid_lo).mean(), 1))
g1 = j.bid - j.ask_lo - 0; a = j.bid - j.ask_lo - fee(j.bid) - fee(j.ask_lo); b = j.bid_hi - j.ask - fee(j.bid_hi) - fee(j.ask)
for n, x in (("15m above the lower rung", a), ("15m below the higher rung", b)): h = x[(x > 0)]; print("sure gain,", n, len(h), "of", len(x), "minutes, markets", j.t[h.index].nunique(), "mean c", round(100 * h.mean(), 2))
u, v = lg((j.bid_lo + j.ask_lo) / 2), lg((j.bid_hi + j.ask_hi) / 2); w = (j.strike - j.K_lo) / (j.K_hi - j.K_lo); j["L"] = 1 / (1 + np.exp(-(u + w * (v - u)))); ok = (j.bid_lo > 0) & (j.ask_hi < 1); j = j[ok]
print("loss 15m quote", round(loss(j.mid, j.yes).mean(), 4), "ladder", round(loss(j.L, j.yes).mean(), 4), "mean of both", round(loss((j.mid + j.L) / 2, j.yes).mean(), 4), "gap sd c", round(100 * (j.L - j.mid).std(), 2))
for ed in (0, .01, .02): line(f"ladder says, edge {ed}", bets(j, ed, p="L"), "coin")
line("edge 0 a minute later", bets(j, 0, p="L", late=True), "coin")

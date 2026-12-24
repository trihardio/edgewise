"""The frozen rule of part eight on the index day that is open now: bets so far, written before the answer is known, and how much money the recorded books held at those prices. truev_today.py [YYYY-MM-DD]"""
import sys, requests
from truev3 import *
from kal import get, fl, ts
day = pd.Timestamp(sys.argv[1] if len(sys.argv) > 1 else "2026-12-24"); H = {"User-Agent": "paper-research-reader"}
x = markets(); v = index(x); L = pd.read_parquet(D / "data/list_KXTRUEV.parquet"); L["d"] = pd.to_datetime(L.event.str.split("-").str[1], format="%y%b%d"); n = pd.to_numeric(L.value, errors="coerce").groupby(L.d).median(); v = pd.concat([v, np.log(n[~n.index.isin(v.index)].dropna())]).sort_index(); v = v[v.index < day]; print("last index values", np.exp(v.tail(2)).round(2).to_dict())
e = fair8(pd.concat([v, pd.Series([np.nan], [day])]).pipe(lambda s: s), first=len(v)); e = e.set_index("tau"); w = e.w.iloc[0]
j = [r for a in (int((v.index[-2] + pd.Timedelta(hours=21)).timestamp()), *(int((day + pd.Timedelta(hours=k)).timestamp()) for k in (0, 24))) for r in requests.get("https://fapi.binance.com/fapi/v1/klines", params={"symbol": "COPPERUSDT", "interval": "1m", "startTime": a * 1000, "limit": 1500}, headers=H, timeout=30).json()]
c = pd.Series({pd.to_datetime(r[0], unit="ms") + pd.Timedelta(minutes=1): float(r[4]) for r in j}).sort_index(); b22 = {i: c[c.index <= v.index[i] + pd.Timedelta(hours=22)].iloc[-1] for i in (-1, -2) if (c.index <= v.index[i] + pd.Timedelta(hours=22)).any()}
if -1 not in b22: print("no copper for the last day")
j = [r for r in requests.get("https://fapi.binance.com/fapi/v1/klines", params={"symbol": "COPPERUSDT", "interval": "1m", "startTime": int((v.index[-1] + pd.Timedelta(hours=21)).timestamp()) * 1000, "limit": 120}, headers=H, timeout=30).json()]; b22[-1] = [float(r[4]) for r in j if pd.to_datetime(r[0], unit="ms") + pd.Timedelta(minutes=1) <= v.index[-1] + pd.Timedelta(hours=22)][-1]; print("copper at 22 UTC", b22)
M = get("/markets", event_ticker=f"KXTRUEV-{day:%y%b%d}".upper(), limit=100)["markets"]; K = {m["ticker"]: fl(m["floor_strike"]) for m in M}; o = ts(M[0]["open_time"]); now = int(min(time.time(), ts(M[0]["close_time"]))) if (time := __import__("time")) else 0
def P(t, k): h = int((t - day).total_seconds() // 3600); i = -1 if h >= 15 else -2; cu = c[c.index <= min(t, day + pd.Timedelta(hours=22))].iloc[-1]; return norm.cdf((v.iloc[i] + w * np.log(cu / b22[i]) - np.log(k)) / e.s[h])
R = []; T = list(K)
for h in range(o, now, 3 * 3600):
    for m in get("/markets/candlesticks", market_tickers=",".join(T), start_ts=h, end_ts=min(h + 3 * 3600, now), period_interval=1)["markets"]: R += [(m["market_ticker"], pd.to_datetime(z["end_period_ts"], unit="s"), fl(z["yes_bid"]["close_dollars"]), fl(z["yes_ask"]["close_dollars"]), fl(z["volume_fp"])) for z in m["candlesticks"]]
q = pd.DataFrame(R, columns="t time bid ask vol".split()).drop_duplicates(["t", "time"]); out = []
for t, g in q.groupby("t"):
    for r in g.sort_values("time").itertuples():
        if (r.time - day) >= pd.Timedelta(hours=24): break
        p = P(r.time, K[t]); y, n = r.ask, 1 - r.bid; a, b = p - y - fee(y), 1 - p - n - fee(n)
        if max(a, b) > .05: out.append((t, K[t], r.time, "YES" if a > b else "NO", y if a > b else n, round(p if a > b else 1 - p, 3))); break
print(pd.DataFrame(out, columns="market strike time side price chance".split()).sort_values("strike").to_string(index=False)); print("traded so far", q.groupby("t").vol.sum().sum())
S = []
for f in sorted(glob.glob(str(D / f"data/live3_{day:%m%d}_*.jsonl"))):
    for l in open(f):
        j = json.loads(l); t = pd.to_datetime(j["b"], unit="s")
        for m, (ye, no) in j["books"].items():
            if m not in K or (t - day) >= pd.Timedelta(hours=24): continue
            p = P(t, K[m]); buy = [(1 - float(a), float(n), 1 - p) for a, n in ye] + [(1 - float(a), float(n), p) for a, n in no]; ok = [(a, n, k) for a, n, k in buy if k - a - fee(a) > .05]; S.append((t, m, sum(a * n for a, n, k in ok), sum(n for a, n, k in ok), sum(n * (k - a - fee(a)) for a, n, k in ok), abs(p - .5) < .45))
s = pd.DataFrame(S, columns="t m usd n gain near".split()); g = s.groupby("t")[["usd", "n", "gain"]].sum(); print("book snapshots", len(g), g.index[0], g.index[-1], "| dollars takeable with edge above 5c, all strikes together: median", round(g.usd.median()), "contracts", round(g.n.median()), "expected gain $", round(g.gain.median(), 1)); z = s[s.usd > 0]; print("per strike when there is something: median $", round(z.usd.median(), 1) if len(z) else 0, "share of snapshots", round((g.usd > 0).mean(), 2))

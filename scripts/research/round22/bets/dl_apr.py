"""TruEV markets before 3 August 2026 (all, traded or not): list and hourly quotes; copper, palladium, platinum hourly for two years. -> data/truev_old_list.parquet, truev_old_q.parquet, hg_1h_2y.parquet"""
from kal import *
f = D / "hg_1h_2y.parquet"
if not f.exists():
    A = {}
    for s in ("HG=F", "PA=F", "PL=F"):
        j = requests.get(f"https://query1.finance.yahoo.com/v8/finance/chart/{s}", params={"interval": "1h", "range": "1y"}, headers=dict(S.headers), timeout=30).json()["chart"]["result"][0]; A[s] = pd.Series(j["indicators"]["quote"][0]["close"], index=pd.to_datetime(j["timestamp"], unit="s") + pd.Timedelta(hours=1)); time.sleep(2)
    pd.DataFrame(A).to_parquet(f)
h = pd.read_parquet(f); print("copper", h.index[0], h.index[-1], h.notna().sum().to_dict(), flush=True)
R, c = [], ""
while True:
    j = get("/historical/markets", series_ticker="KXTRUEV", limit=1000, cursor=c); R += [(m["ticker"], m["event_ticker"], ts(m["open_time"]), ts(m["close_time"]), m["result"], fl(m.get("volume_fp")), m.get("strike_type"), fl(m.get("floor_strike")), str(m.get("expiration_value")), m.get("rules_primary", "")[:200]) for m in j["markets"]]; c = j.get("cursor") or ""
    if not c or not j["markets"]: break
L = pd.DataFrame(R, columns="t e open close r vol st f x rule".split()).drop_duplicates("t"); L["d"] = pd.to_datetime(L.e.str.split("-").str[1], format="%y%b%d"); L = L[L.d < "2026-08-03"].sort_values(["d", "f"]); L.to_parquet(D / "truev_old_list.parquet"); print("markets", len(L), "days", L.d.nunique(), L.d.min().date(), L.d.max().date(), "traded", round((L.vol > 0).mean(), 2), L.st.value_counts().to_dict(), flush=True); Q = []
for i, x in enumerate(L.itertuples()):
    try: j = get(f"/historical/markets/{x.t}/candlesticks", start_ts=x.open, end_ts=x.close + 3600, period_interval=60)
    except RuntimeError as e: print(x.t, str(e)[:80], flush=True); continue
    g = lambda q, k: fl(q.get(k + "_dollars") or q.get(k))
    Q += [(x.t, q["end_period_ts"], g(q["yes_bid"], "close"), g(q["yes_ask"], "close"), fl(q.get("volume_fp") or q.get("volume"))) for q in j.get("candlesticks", [])]
    if i % 100 == 99: print(i + 1, len(Q), flush=True)
pd.DataFrame(Q, columns="t ts bid ask vol".split()).to_parquet(D / "truev_old_q.parquet"); print("done", len(Q), flush=True)

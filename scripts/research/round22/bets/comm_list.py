"""Settled markets of every Kalshi series in the category Commodities since 4 November -> data/wide/list_comm.parquet"""
from kal import *
S = [s for s in json.load(open(D / "series.json"))["series"] if s["category"] == "Commodities"]; print("series", len(S), flush=True); R = []; A = ts("2026-11-04T12:00:00")
for s in S:
    if "15M" in s["ticker"]: continue
    cur = ""
    while True:
        j = get("/markets", series_ticker=s["ticker"], status="settled", min_close_ts=A, limit=1000, cursor=cur)
        R += [(s["ticker"], s["frequency"], m["ticker"], m["event_ticker"], ts(m["open_time"]), ts(m["close_time"]), m["result"], m.get("strike_type"), m.get("floor_strike"), m.get("cap_strike"), fl(m.get("volume_fp")), str(m.get("expiration_value"))[:30], m.get("title", "")[:120]) for m in j["markets"]]; cur = j.get("cursor") or ""
        if not cur or not j["markets"]: break
L = pd.DataFrame(R, columns="s freq t e open close r st f cap vol x title".split()); L.to_parquet(D / "wide/list_comm.parquet"); g = L.groupby("s").agg(fr=("freq", "first"), ev=("e", "nunique"), mk=("t", "size"), v=("vol", "sum"), st=("st", "first")).sort_values("v", ascending=False); print(" ".join(f"{s}:{r.fr[:3]}/{r.ev}ev/{r.mk}/{int(r.v / 50)}aday/{r.st[:3]}" for s, r in g[g.v > 0].iterrows()))

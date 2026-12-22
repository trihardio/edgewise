"""December 2026, unread by any choice above: the 2026 pick and the 2027 pick on 4h bars, real funding from the Binance API, hedge = equal basket of November ranks 41-100."""
import json, pathlib, sys, time, numpy as np, pandas as pd, requests
H = pathlib.Path(__file__).parent; sys.path.insert(0, str(H.parents[1] / "round16/p2_data")); import panel
def bars(s):
    f = H.parent / f"rescue_crypto/data/dec/{s}.json"
    if not f.exists(): return None
    b = pd.DataFrame(json.load(open(f))).iloc[:, [0, 1, 2]].astype(float); b.index = pd.to_datetime(b[0].astype("int64"), unit="ms", utc=True); b.columns = ["t", "o", "h"]; return b[~b.index.duplicated()]
B = pd.DataFrame({s: bars(s).o for _, s in panel.members("2026-11", "41-100") if bars(s) is not None}); print("hedge coins", B.shape[1])
v = pd.read_csv(H / "data/venue_first.csv", parse_dates=["first"]); v = v[v["first"] >= "2026-11-29"]
for name, ven, hold in (("2026 pick", ("upbit", "bithumb", "coinbase"), 14), ("2027 pick", ("upbit", "bithumb"), 3)):
    out = []
    for x in v[v.venue.isin(ven)].sort_values("first").itertuples():
        d = x.first.tz_localize("UTC").normalize() + pd.Timedelta(days=2 if x.venue == "bithumb" else 1); b = bars(f"{x.coin}USDT")
        if b is None or (d - b.index[0]).days < 21 or d not in b.index or any(q[1] == x.coin for q in out): continue
        p = b[(b.index >= d) & (b.index <= d + pd.Timedelta(days=hold))]; e = p.o.iloc[0]; w = np.where(p.h.values[:-1] >= e * 1.3)[0]; end, px = (p.index[w[0] + 1], max(e * 1.313, p.o.iloc[w[0]])) if len(w) else (p.index[-1], p.o.iloc[-1])
        j = requests.get("https://fapi.binance.com/fapi/v1/fundingRate", params=dict(symbol=f"{x.coin}USDT", startTime=int(d.timestamp() * 1000) + 60000, endTime=int(end.timestamp() * 1000) + 60000, limit=1000), timeout=20).json(); time.sleep(.3); fu = sum(float(q["fundingRate"]) for q in j)
        hd = float((B.loc[end] / B.loc[d]).mean() - 1); out.append((x.venue, x.coin, str(d)[:10], (end - d).days, round((1 - px / e) * 100, 1), round(fu * 100, 1), round(hd * 100, 1), round(((1 - px / e) + fu + hd - .005 - .0003 * (end - d).days) * 100, 1)))
    o = pd.DataFrame(out, columns="venue coin entry days short_pct funding hedge net".split()); print(name, len(o), "net mean", round(o.net.mean(), 1), "median", o.net.median(), "win", round((o.net > 0).mean() * 100), "book at 10% each", round(o.net.sum() / 10, 1), "%"); print(o.to_csv(index=False, sep=" "))
c = pd.read_csv(H / "returns_venue_listing_fade.csv", index_col=0, parse_dates=True).ret; q = pd.read_parquet(H.parents[1] / "round16/p2_data/binance/1h/BTCUSDT.parquet").close.resample("D").last().pct_change(); q = q[(q.index >= "2022") & (q.index < "2026-12")]; w = q * c.std() / q.std(); e = (1 + w).cumprod(); print("BTC same vol cagr", round((e.iloc[-1] ** (365 / len(w)) - 1) * 100, 1))

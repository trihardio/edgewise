"""Upbit KRW daily candles, all current KRW markets, back to listing."""
import json, time, urllib.request, pandas as pd, yh
def g(u):
    for k in range(6):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=30))
        except Exception as e: time.sleep(1.5 * (k + 1))
    raise SystemExit(u)
ms = [m["market"] for m in g("https://api.upbit.com/v1/market/all") if m["market"].startswith("KRW-")]
(yh.H/"upbit").mkdir(exist_ok=True); print(len(ms))
for m in ms:
    f = yh.H/"upbit"/f"{m}.parquet"
    if f.exists(): continue
    out, to = [], ""
    while True:
        r = g(f"https://api.upbit.com/v1/candles/days?market={m}&count=200" + (f"&to={to}" if to else "")); time.sleep(.13)
        out += r
        if len(r) < 200: break
        to = r[-1]["candle_date_time_utc"] + "Z"
    d = pd.DataFrame(out)[["candle_date_time_utc", "opening_price", "high_price", "low_price", "trade_price", "candle_acc_trade_price"]]
    d.columns = ["date", "o", "h", "l", "c", "qv"]; d["date"] = pd.to_datetime(d.date); d.drop_duplicates("date").sort_values("date").to_parquet(f)
print("done")

"""1-minute bars: whole days from Binance's public archive (no API weight), 24 December 00:00-07:00 from the API."""
import env, io, sys, time, urllib.request, urllib.error, zipfile
import numpy as np, pandas as pd
B = "https://fapi.binance.com/fapi/v1"
Z = 1798095600000 - 1
out = env.HERE / "data" / "min"; out.mkdir(exist_ok=True)
live = [s["symbol"] for s in env.get(f"{B}/exchangeInfo")["symbols"] if s["status"] == "TRADING" and s.get("contractType") == "PERPETUAL" and s.get("quoteAsset") == "USDT" and s.get("underlyingType") == "COIN"]
end = time.time() + float(sys.argv[2])
C = ["t", "open", "high", "low", "close", "v", "ct", "qv", "n", "tb", "taker"]
n = bad = 0
for s in sorted(live):
    if time.time() > end: print("time is up at", s); break
    p = out / f"{sys.argv[1]}_{s}.parquet"
    if p.exists(): continue
    if sys.argv[1] == "24":
        r = env.get(f"{B}/klines", symbol=s, interval="1m", startTime=1798070400000, endTime=Z, limit=499)
        d = pd.DataFrame([[float(x) for x in q[:11]] for q in r], columns=C)
    else:
        u = f"https://data.binance.vision/data/futures/um/daily/klines/{s}/1m/{s}-1m-2026-12-{sys.argv[1]}.zip"
        try: raw = urllib.request.urlopen(urllib.request.Request(urllib.parse.quote(u, safe=":/"), headers={"User-Agent": "paper-research-reader"}), timeout=20).read()
        except urllib.error.HTTPError as e:
            bad += 1; continue
        except Exception as e:
            print(s, type(e).__name__); time.sleep(3); continue
        z = zipfile.ZipFile(io.BytesIO(raw)); d = pd.read_csv(z.open(z.namelist()[0]), header=None)
        if not str(d.iloc[0, 0]).isdigit(): d = d.iloc[1:]
        d = d.iloc[:, :11].astype(float); d.columns = C
    d["t"] = d.t.astype("int64"); d[["t", "open", "high", "low", "close", "qv"]].assign(sym=s).to_parquet(p); n += 1
print(sys.argv[1], "read", n, "refused", bad, "on disk", len(list(out.glob(sys.argv[1] + "_*"))), "of", len(live))

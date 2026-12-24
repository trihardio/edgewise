"""Three jumps that make or break single days, checked against Binance's own archive (one small file at a time)."""
import io, time, urllib.parse, urllib.request, zipfile, pandas as pd
def g(s, m):
    u = f"https://data.binance.vision/data/futures/um/monthly/klines/{urllib.parse.quote(s)}/1d/{urllib.parse.quote(s)}-1d-{m}.zip"
    b = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "paper-research-reader"}), timeout=30).read(); z = zipfile.ZipFile(io.BytesIO(b)); x = pd.read_csv(z.open(z.namelist()[0]))
    if x.columns[0] != "open_time": x = pd.read_csv(z.open(z.namelist()[0]), header=None)
    x = x.iloc[:, :8]; x.columns = "t o h l c v ct qv".split(); x["d"] = pd.to_datetime(x.t.astype("int64"), unit="ms").dt.date; return x[["d", "o", "h", "l", "c", "qv"]]
for s, m, d in (("龙虾USDT", "2026-10", "2026-10-01"), ("龙虾USDT", "2026-09", "2026-09-12"), ("QUSDT", "2026-10", "2026-10-26"), ("HUSDT", "2025-10", "2025-10-24"), ("LABUSDT", "2026-05", ""), ("JUPUSDT", "2026-10", "2026-10-10")):
    try: x = g(s, m)
    except Exception as e: print(s, m, repr(e)[:80]); continue
    x["r"] = x.o.shift(-1) / x.o - 1; k = x[x.d.astype(str) == d] if d else x.loc[[x.r.idxmax()]]; print(s, m, len(x), k.round(5).to_string(header=False)); time.sleep(1)

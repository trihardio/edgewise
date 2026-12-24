"""Names left out: Binance's public archive and today's list of contracts against the table both claims use."""
import re, urllib.request
from panel import *
def get(u): return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "python"}), timeout=60).read()
m = meta(); disk = {f.stem for f in SRC.glob("*.parquet")}; info = {s["symbol"]: s for s in json.loads(get("https://fapi.binance.com/fapi/v1/exchangeInfo"))["symbols"]}
tr = {s for s, x in info.items() if x.get("contractType") == "TRADIFI_PERPETUAL"}; print("contract types today", pd.Series([x.get("contractType") for x in info.values()]).value_counts().to_dict())
print("TradFi today", len(tr), "| saved list", len(m), "| on disk", len(disk)); print("today but not on disk:", {s: (info[s]["status"], str(pd.to_datetime(info[s]["onboardDate"], unit="ms"))[:10]) for s in sorted(tr-disk)}); print("on disk but gone or not trading today:", {s: info.get(s, {}).get("status", "GONE") for s in sorted(disk) if info.get(s, {}).get("status") != "TRADING"})
names, mk = set(), ""
while True:
    x = get(f"https://s3-ap-northeast-1.amazonaws.com/data.binance.vision?delimiter=/&prefix=data/futures/um/daily/klines/&marker={mk}").decode(); p = re.findall(r"<Prefix>data/futures/um/daily/klines/([^/<]+)/</Prefix>", x); names |= set(p)
    if "<IsTruncated>true" not in x or not p: break
    mk = f"data/futures/um/daily/klines/{p[-1]}/"
gone = sorted(s for s in names if s not in info and "_" not in s); print("archive names", len(names), "| in the archive but not listed today", len(gone)); (OUT/"c8_gone.txt").write_text("\n".join(gone))
def first(s):
    x = get(f"https://s3-ap-northeast-1.amazonaws.com/data.binance.vision?prefix=data/futures/um/daily/klines/{s}/1h/&max-keys=1").decode(); q = re.search(r"-1h-(\d{4}-\d\d-\d\d)", x); return q and q[1]
f = {s: first(s) for s in gone if s.isascii()}; print("first listed in 2026 and gone since:", {s: d for s, d in f.items() if d and d >= "2026-01-20"})

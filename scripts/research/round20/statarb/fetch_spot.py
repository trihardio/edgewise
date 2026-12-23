"""Binance spot 15-minute archive 2017-07 to 2020-06, every pair quoted in USDT or BTC (dead ones are kept there). One parquet a pair."""
import concurrent.futures as cf, io, re, sys, time, urllib.request, zipfile
from pathlib import Path
import pandas as pd
D = Path(__file__).resolve().parent/"data/spot15"; H = {"User-Agent": "paper-research-reader"}; S3 = "https://s3-ap-northeast-1.amazonaws.com/data.binance.vision?"
def get(u, n=3):
    for a in range(n):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers=H), timeout=40).read()
        except Exception as x:
            if a == n-1: raise
            time.sleep(2)
def ls(prefix, tag):
    out, mk = [], ""
    while True:
        t = get(f"{S3}delimiter=/&prefix={prefix}&marker={mk}").decode(); out += re.findall(rf"<{tag}>({re.escape(prefix)}[^<]+)</{tag}>", t)
        if "<IsTruncated>true" not in t: return out
        mk = re.findall(r"<NextMarker>([^<]+)<", t)[0]
def one(sym):
    f = D/f"{sym}.parquet"
    if f.exists(): return sym, -1
    fs = [k for k in ls(f"data/spot/monthly/klines/{sym}/15m/", "Key") if k.endswith(".zip") and "2017-07" <= k[-11:-4] <= "2020-06"]; d = []
    for k in fs:
        z = zipfile.ZipFile(io.BytesIO(get("https://data.binance.vision/"+k))); x = pd.read_csv(z.open(z.namelist()[0]), header=None, usecols=[0, 1, 2, 3, 4, 7]); d.append(x[pd.to_numeric(x[0], errors="coerce").notna()].astype(float))
    if not d: return sym, 0
    x = pd.concat(d); x.columns = ["t", "open", "high", "low", "close", "quote_volume"]; x.index = pd.to_datetime(x.pop("t"), unit="ms", utc=True); x.to_parquet(f); return sym, len(fs)
if __name__ == "__main__":
    q = sys.argv[1]; al = [p.split("/")[-2] for p in ls("data/spot/monthly/klines/", "Prefix")]; al = [s for s in al if s.endswith(q) and not re.search(r"(UP|DOWN|BULL|BEAR)USDT$", s)]; print(len(al), "pairs", flush=True); t0 = time.time()
    with cf.ThreadPoolExecutor(8) as ex: r = list(ex.map(one, al))
    print(q, sum(n > 0 for _, n in r), "pairs with bars,", sum(max(n, 0) for _, n in r), "files,", round(time.time()-t0), "s")

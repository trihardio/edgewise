"""Binance's own daily list of forced liquidations on the coin-margined perps, 25 June 2023 to 14 October 2024 (true sides). One small zip a coin and day."""
import http.client, io, re, sys, time, urllib.request, zipfile
from pathlib import Path
sys.dont_write_bytecode = True
import pandas as pd
O = Path(__file__).resolve().parent / "data/cm"; O.mkdir(parents=True, exist_ok=True); H = {"User-Agent": "paper-research-reader"}; S3 = "https://s3-ap-northeast-1.amazonaws.com/data.binance.vision?prefix=data/futures/cm/daily/liquidationSnapshot/"
syms = [s for s in re.findall(r"liquidationSnapshot/([^/<]+)/</Prefix>", urllib.request.urlopen(urllib.request.Request(S3 + "&delimiter=/", headers=H), timeout=40).read().decode()) if s.endswith("_PERP")]; print(len(syms), flush=True); C = None
for s in syms:
    f = O / f"{s}.parquet"
    if f.exists(): continue
    keys = [k for k in re.findall(r"<Key>([^<]+\.zip)</Key>", urllib.request.urlopen(urllib.request.Request(S3 + s + "/&max-keys=1000", headers=H), timeout=40).read().decode())]; fr = []
    for k in keys:
        for j in range(6):
            try:
                C = C or http.client.HTTPSConnection("data.binance.vision", timeout=30); C.request("GET", "/" + k, headers=H); r = C.getresponse(); b = r.read(); break
            except (OSError, http.client.HTTPException): C = None; time.sleep(5 * (j + 1))
        if r.status == 200:
            z = zipfile.ZipFile(io.BytesIO(b)); y = pd.read_csv(z.open(z.namelist()[0])); y["day"] = k[-14:-4]; fr.append(y)
        time.sleep(.03)
    if fr: pd.concat(fr).to_parquet(f)
    print(s, len(keys), sum(map(len, fr)), flush=True)
print("done", flush=True)

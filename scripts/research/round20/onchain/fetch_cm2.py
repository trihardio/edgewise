"""The coins fetch_cm.py had not reached, many in one request (fewer turns at the shared network lock), from June 2018 -> data/cm/<asset>.parquet. Pages are kept, so it can be run again after a drop."""
import json, pathlib, urllib.parse, pandas as pd
from web import js
D = pathlib.Path(__file__).parent / "data"; B = "https://community-api.coinmetrics.io/v4/timeseries/asset-metrics?"
A = "neo omg perp poly powr qnt ren rep snt snx srm sushi trx uma uni vet_eth xem xlm xmr xrp xtz xvg yfi zec zil_eth zrx shib_eth qtum_eth".split(); A = [a for a in A if not (D / f"cm/{a}.parquet").exists()]
M = "AdrActCnt,TxCnt,TxTfrCnt,CapMVRVCur,CapMrktCurUSD,SplyCur,PriceUSD,FeeTotNtv,AdrBalCnt,AssetEODCompletionTime"; print(len(A), A, flush=True)
for g in (A[:14], A[14:]):
    if not g: continue
    u = B + urllib.parse.urlencode(dict(assets=",".join(g), metrics=M, frequency="1d", start_time="2018-06-01", page_size=10000, ignore_unsupported_errors="true", ignore_forbidden_errors="true")); rows, n = [], 0
    while u:
        d = js(u, D / f"cmp/{g[0]}_{len(g)}_{n}.gz"); rows += d["data"]; u = d.get("next_page_url"); n += 1; print(g[0], n, len(rows), flush=True)
    x = pd.DataFrame(rows); x["day"] = pd.to_datetime(x.pop("time")).dt.tz_localize(None).dt.normalize()
    for c in x.columns:
        if c not in ("asset", "day"): x[c] = pd.to_numeric(x[c], errors="coerce")
    for a, f in x.groupby("asset"): f.dropna(axis=1, how="all").reset_index(drop=True).to_parquet(D / f"cm/{a}.parquet"); print(a, len(f), flush=True)
print("done")

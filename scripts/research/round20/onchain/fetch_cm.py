"""Coin Metrics community daily metrics, every asset that has active addresses, one long table -> data/cm.parquet (asset, day, metrics)."""
import gzip, json, time, urllib.request, urllib.parse, pathlib, pandas as pd
D = pathlib.Path(__file__).parent / "data"; B = "https://community-api.coinmetrics.io/v4/timeseries/asset-metrics?"
cat = json.load(open(D / "cm_cat_all.json"))["data"]
A = sorted(a["asset"] for a in cat if any(m["metric"] in ("AdrActCnt", "TxCnt") for m in a["metrics"]))
M = ("AdrActCnt,TxCnt,TxTfrCnt,CapMVRVCur,CapMrktCurUSD,CapMrktEstUSD,SplyCur,PriceUSD,ReferenceRateUSD,FeeTotNtv,AdrBalCnt,HashRate,IssTotUSD,"
     "IssTotNtv,FlowInExNtv,FlowOutExNtv,SplyExNtv,volume_reported_spot_usd_1d,AssetEODCompletionTime")


from web import js as get  # noqa: E402

C = D / "cm"; C.mkdir(exist_ok=True); 
LAST = ["usdt_trx", "usdt_eth", "usdc_eth", "usdt_omni"]                                    # mints; the other stable, wrapped and fiat tokens are left out
A = [a for a in A if a not in LAST and not any(k in a for k in ("usd", "dai", "eur", "wbtc", "weth", "btc_", "hbtc", "renbtc", "wtc", "xaut", "pax", "buidl", "frax", "steth", "leo_", "_native", "fxc", "drgn", "krw", "brl"))] + LAST
for a in A:
    if (C / f"{a}.parquet").exists(): continue
    u = B + urllib.parse.urlencode(dict(assets=a, metrics=M, frequency="1d", page_size=10000, ignore_unsupported_errors="true",
                                        ignore_forbidden_errors="true")); rows = []
    while u:
        d = get(u)
        if not d: print("lost", a, flush=True); break
        rows += d["data"]; u = d.get("next_page_url"); time.sleep(.3)
    x = pd.DataFrame(rows)
    if not len(x): continue
    x["day"] = pd.to_datetime(x.pop("time")).dt.tz_localize(None).dt.normalize()
    for c in x.columns:
        if c not in ("asset", "day"): x[c] = pd.to_numeric(x[c], errors="coerce")
    x.to_parquet(C / f"{a}.parquet"); print(a, len(x), flush=True)
out = [pd.read_parquet(p) for p in sorted(C.glob("*.parquet"))]
pd.concat(out).reset_index(drop=True).to_parquet(D / "cm.parquet"); print("assets", len(out), "rows", sum(map(len, out)))

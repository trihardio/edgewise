"""Data check: gaps and jumps by year, publication delay, and today's API against dated copies of the archive (argv[1] = folder of csv vintages)."""
import sys, glob, os, numpy as np, pandas as pd
from lib import D
for a in ("btc", "eth"):
    if not (D / f"cm/{a}.parquet").exists(): continue
    b = pd.read_parquet(D / f"cm/{a}.parquet").set_index("day").sort_index()
    print(a, b.shape, b.index[0].date(), b.index[-1].date(), "missing days", len(pd.date_range(b.index[0], b.index[-1])) - len(b))
    print("first value", {c: str(b[c].first_valid_index())[:10] for c in b if c != "asset"})
    lag = (pd.to_datetime(b.AssetEODCompletionTime, unit="s") - b.index - pd.Timedelta("1D")).dt.total_seconds() / 3600
    print("hours after the day ends: ", lag.groupby(lag.index.year).describe()[["50%", "max"]].round(1).tail(7).T.to_string())
    z = b.PriceUSD.pct_change(); print("flat days", int((z == 0)["2012":].sum()), "zeros in flows", int((b.FlowInExNtv == 0).sum()) if "FlowInExNtv" in b else "")
b = pd.read_parquet(D / "cm/btc.parquet").set_index("day").sort_index()
for f in sorted(glob.glob(sys.argv[1] + "/*.csv")):
    v = pd.read_csv(f, low_memory=False, on_bad_lines="skip")
    if "time" not in v: continue
    v.index = pd.to_datetime(v["time"], errors="coerce"); o = []
    for m in ("CapMVRVCur", "AdrActCnt", "TxCnt", "FlowInExNtv", "FlowOutExNtv", "HashRate", "FeeTotNtv", "AdrBalCnt"):
        if m in v:
            x = pd.to_numeric(v[m], errors="coerce").dropna(); x = x[x.index.notna()].iloc[-370:-1]; y = b[m].reindex(x.index); r = (y / x - 1).abs(); o.append(f"{m} {r.median() * 100:.2f}/{r.max() * 100:.1f}%")
    print(os.path.basename(f)[:7], v.index[-1].date(), " ".join(o))

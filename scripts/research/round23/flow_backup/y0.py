"""Bybit's all-accounts ratio for November and December 2026: one slow request a coin. Row = Bybit's own time stamp (00:00 UTC of day D is the value at the end of day D-1)."""
from c import *
import json, time, requests
old = pd.read_parquet(CB / "data/bybit_ls.parquet"); B = ROOT / "data/cache/round11_positioning/bybit"; names = sorted(p.stem for p in B.glob("*USDT.parquet")); out, bad = {}, []
for s in names:
    try: r = requests.get("https://api.bybit.com/v5/market/account-ratio", params=dict(category="linear", symbol=s, period="1d", limit=80), headers={"User-Agent": "paper-research-reader"}, timeout=20).json()
    except Exception as e: bad.append((s, str(e)[:60])); time.sleep(3); continue
    if r.get("retCode") == 0 and r["result"]["list"]: x = pd.DataFrame(r["result"]["list"]); out[s] = pd.Series(x.buyRatio.astype(float).to_numpy() / x.sellRatio.astype(float).replace(0, np.nan).to_numpy(), pd.to_datetime(x.timestamp.astype("int64"), unit="ms")).sort_index()
    else: bad.append((s, r.get("retMsg")))
    time.sleep(.2)
n = pd.DataFrame(out); n.to_parquet(D / "bybit_new.parquet"); print(n.shape, n.index[0], n.index[-1], "failed or empty", len(bad), bad[:3]); print("coins a day", n.notna().sum(axis=1).iloc[::10].to_dict())
c = [k for k in n if k in old]; a, b = old[c].loc["2026-10-10":"2026-10-30"], n[c].loc["2026-10-10":"2026-10-30"]; i = a.index.intersection(b.index); print("overlap with the old table", len(i), "days, median relative gap", float(np.nanmedian(np.abs(a.loc[i].to_numpy() / b.loc[i].to_numpy() - 1))), "same day rank correlation", round(a.loc[i].corrwith(b.loc[i], axis=1, method="spearman").mean(), 3))

"""December 2026: rank the coins with round 19's hourly December file, find the coins that could have been hit at 5 volatilities inside any hour, and fetch
15m bars only for those of them that d1_fetch.py had not reached. One request at a time through net.py."""
import sys, json, numpy as np, pandas as pd
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1])); from net import get
OUT = Path(__file__).parent / "data"; R = OUT.parents[2]; API = "https://fapi.binance.com"; P2 = R / "round16/p2_data"
ms = lambda s: int(pd.Timestamp(s, tz="UTC").timestamp() * 1000); A, B = ms("2026-12-01"), ms("2026-12-23")
X = pd.read_parquet(R / "round19/ml_crypto/data/dec_h.parquet"); print("hourly file:", X.shape, list(X.columns), X.index.get_level_values(1).min(), X.index.get_level_values(1).max())
c = pd.read_csv(R / "round20/statarb/data/coins.csv"); meme = set(c[c.cls == "meme"].symbol)
u = pd.read_csv(P2 / "universe.csv", parse_dates=["first_traded_bar"]).query("exchange=='binance' and use_series and not not_a_coin").set_index("symbol")
days = pd.date_range("2026-12-01", "2026-12-21", tz="UTC"); vol, sig, H = {}, {}, {}
for s in X.index.get_level_values(0).unique():
    if s in meme or s not in u.index or not (P2 / "binance/1h" / f"{s}.parquet").exists(): continue
    x = X.loc[s]; h = pd.read_parquet(P2 / "binance/1h" / f"{s}.parquet", columns=["close", "quote_volume"]).loc["2026-10-25":]
    a = pd.concat([h, x[["close", "qv"]].rename(columns={"qv": "quote_volume"})]); a = a[~a.index.duplicated()]; g = a.index.floor("D")
    med = a.quote_volume.groupby(g).sum().rolling(14, min_periods=14).median().shift(1); v = np.log(a.close).diff().rolling(720, min_periods=700).std().groupby(g).last().shift(1)
    old = days >= u.first_traded_bar[s] + pd.Timedelta(days=30); vol[s] = med.reindex(days).where(old); sig[s] = v.reindex(days); H[s] = x
M = pd.DataFrame(vol); M = M.where(M >= 2e6); rk = M.rank(axis=1, ascending=False); rk.to_parquet(OUT / "dec_rank.parquet"); need = {}
for s in rk:
    x = H[s]; d = x.index.floor("D"); v = sig[s].reindex(d).to_numpy(); r = rk[s].reindex(d).to_numpy()
    hi = np.maximum(x.high if "high" in x else x[["open", "close"]].max(axis=1) * 1.05, x.open)
    if ((x.low.to_numpy() <= hi.to_numpy() * (1 - 5 * v)) & (r <= 40)).any(): need[s] = float(np.nanmin(r))
have = {f.stem for f in (OUT / "dec15").glob("*.parquet")}; todo = sorted(set(need) - have, key=need.get)
print("coins ranked a day", int(rk.notna().sum(axis=1).median()), "| ever in top 40:", int((rk.min() <= 40).sum()), "| could be hit:", len(need), "| still to fetch:", len(todo), todo, flush=True)
json.dump(sorted(need), open(OUT / "dec_need.json", "w"))
kl = lambda s, a, b: json.loads(get(f"{API}/fapi/v1/klines?symbol={s}&interval=15m&startTime={a}&endTime={b-1}&limit=1500"))
for s in todo if len(sys.argv) < 2 else []:
    f = OUT / "dec15" / f"{s}.parquet"
    try:
        k = kl(s, A, B); k += kl(s, k[-1][0] + 1, B) if len(k) == 1500 else []
        fu = json.loads(get(f"{API}/fapi/v1/fundingRate?symbol={s}&startTime={A}&endTime={B-1}&limit=1000"))
    except Exception as e: print("fail", s, str(e)[:80], flush=True); continue
    d = pd.DataFrame([[x[0], *map(float, x[1:6]), float(x[7])] for x in k], columns="t open high low close volume quote_volume".split()); d.index = pd.to_datetime(d.pop("t"), unit="ms", utc=True)
    fr = pd.Series({pd.Timestamp(x["fundingTime"], unit="ms", tz="UTC").round("min"): float(x["fundingRate"]) for x in fu}, dtype=float)
    d["fund"] = fr.reindex(d.index).fillna(0) if len(fr) else 0.0
    d.to_parquet(f.with_suffix(".tmp")); f.with_suffix(".tmp").replace(f)
print("done", len(set(need) & {f.stem for f in (OUT / 'dec15').glob('*.parquet')}), "of", len(need), flush=True)

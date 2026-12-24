"""Hyperliquid by coin: its share of Binance's volume, average trade size, and changes. Daily candles, delisted perps included."""
import json, time, urllib.request
from base import *
f = D / "hl_daily.parquet"
def g(b): return json.load(urllib.request.urlopen(urllib.request.Request("https://api.hyperliquid.xyz/info", json.dumps(b).encode(), {"Content-Type": "application/json", "User-Agent": "paper-research-reader"}), timeout=40))
if not f.exists():
    r = []
    for q in g({"type": "meta"})["universe"]:
        for k in range(5):
            try: c = g({"type": "candleSnapshot", "req": {"coin": q["name"], "interval": "1d", "startTime": 1640995200000, "endTime": 1798070400000}}); break
            except OSError: time.sleep(10 * (k + 1))
        n = q["name"][1:] if q["name"][0] == "k" and q["name"][1:].isupper() else q["name"]; r += [(pd.Timestamp(a["t"], unit="ms"), n, float(a["v"]) * float(a["c"]), a["n"], float(a["c"])) for a in c]; time.sleep(.6)
    pd.DataFrame(r, columns="t coin usd n c".split()).to_parquet(f)
x = pd.read_parquet(f); P = Pan("2023-03-01"); q = x.pivot_table(index="t", columns="coin", values="usd", aggfunc="last"); n = x.pivot_table(index="t", columns="coin", values="n", aggfunc="last").astype(float); q = q[q.index < "2026-12-24"]; n = n.reindex(q.index)
b = pd.DataFrame(P.qv, P.idx, P.coin); b = b.loc[:, ~b.columns.duplicated()].reindex(index=q.index, columns=q.columns); s = lambda v, k: v.rolling(k, min_periods=max(2, k // 2)).sum(); lg = lambda v: np.log(v.where(v > 0)); F = {}
print("coins by year", {int(k): int((v > 0).any().sum()) for k, v in q.groupby(q.index.year)}, "median share", (q.sum(axis=1) / b.where(q.notna()).sum(axis=1)).resample("YE").median().round(3).tolist())
F["share30"] = P.fact(lg(s(q, 30)) - lg(s(b, 30))); F["share7"] = P.fact(lg(s(q, 7)) - lg(s(b, 7))); F["size7"] = P.fact(lg(s(q, 7)) - lg(s(n, 7))); F["size30"] = P.fact(lg(s(q, 30)) - lg(s(n, 30)))
for a, z_ in ((3, 30), (7, 30), (7, 90), (30, 90)): F[f"share_chg{a}_{z_}"] = P.fact((lg(s(q, a)) - lg(s(b, a))) - (lg(s(q, z_)) - lg(s(b, z_)))); F[f"size_chg{a}_{z_}"] = P.fact((lg(s(q, a)) - lg(s(n, a))) - (lg(s(q, z_)) - lg(s(n, z_))))
o = sweep(P, "hyperliquid_crowd", F, {"100": P.uni(100), "200": P.uni(200)}, Hs=(3, 7, 14, 28), a="2023-10-01")
for k in ("share30|100|fifth|14", "share7|100|fifth|14", "size30|100|fifth|14", "share_chg7_90|100|fifth|14"): y = o[k]; print(k, {int(a): round(float(st(v)["sh"]), 1) for a, v in y.groupby(y.index.year)})

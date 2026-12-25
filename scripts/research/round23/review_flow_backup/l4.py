"""Bybit's daily account ratio for the members the lab's table lacks, from Bybit's public API; then coverage by quarter."""
from base import *
import json, time, urllib.request
get = lambda p: (time.sleep(.25), json.load(urllib.request.urlopen(urllib.request.Request("https://api.bybit.com/v5/market/" + p, headers={"User-Agent": "paper-research-reader"}), timeout=30)))[1]
inst = json.loads((D / "data/bybit_inst_now.json").read_text()); norm = lambda s: re.sub(r"^1(?:0+|M)(?=[A-Z0-9])|(?<=[A-Z])10+$", "", s.replace("USDT", "")); by = {}
for s in inst: by.setdefault(norm(s), []).append(s)
print("PUMP names", [s for s in inst if s.startswith("PUMP")], "NEIRO", [s for s in inst if "NEIRO" in s], "RAY", [s for s in inst if s.startswith("RAY")], "MANTRA", [s for s in inst if "MANTRA" in s or s == "OMUSDT"], "TST", [s for s in inst if "TST" in s], "BROCC", [s for s in inst if "BROCC" in s])
y = pd.DataFrame(np.load(D / "data/y_full.npy"), days, C); m = pd.DataFrame(M & CAN, days, C); miss = m & y.isna(); lst = [c for c in C if miss[c]["2023-10-20":].any()]; add = {}
other = {"PUMPUSDT": ["PUMPFUNUSDT"], "NEIROUSDT": ["1000NEIROCTOUSDT"], "RAYSOLUSDT": ["RAYDIUMUSDT"]}
for c in lst:
    for s in by.get(norm(c), []) + [q for q in other.get(c, []) if q in inst]:
        got, end = {}, int(pd.Timestamp("2026-12-24").timestamp() * 1000)
        while True:
            r = get(f"account-ratio?category=linear&symbol={s}&period=1d&limit=500&endTime={end}").get("result", {}).get("list", [])
            for q in r: got[int(q["timestamp"])] = float(q["buyRatio"]) / max(float(q["sellRatio"]), 1e-9)
            if len(r) < 500: break
            end = min(got) - 1
            if end < 1.69e12: break
        if got:
            v = pd.Series(got); v.index = pd.to_datetime(v.index, unit="ms").as_unit("s"); v = v[v.index == v.index.normalize()]; add[c, s] = v; o = y[c].dropna(); j = pd.concat([o, v.rename(index=lambda t: t - pd.Timedelta(days=1))], axis=1).dropna() if False else None
A = pd.DataFrame({k: v for k, v in add.items()}).sort_index(); A.columns = [f"{c}|{s}" for c, s in A.columns]; A.to_parquet(D / "data/bybit_added.parquet"); print("asked for", len(lst), "coins, got", A.shape)
z = y.copy()
for q in A: c = q.split("|")[0]; v = A[q].dropna(); v.index = v.index - pd.Timedelta(days=1); z[c] = z[c].combine_first(v.reindex(days))
np.save(D / "data/y_fixed.npy", z.to_numpy()); per = lambda f: ((f.notna() & m).sum(axis=1) / m.sum(axis=1).clip(lower=1))["2023-10-20":].groupby(lambda d: str(d.to_period("Q"))).mean().round(2).to_dict()
print("coverage lab's table", per(y)); print("coverage repaired   ", per(z)); left = (m & z.isna())["2023-11-01":].sum(); print("still missing", int(left.sum()), left[left > 0].sort_values(ascending=False).head(25).to_dict())

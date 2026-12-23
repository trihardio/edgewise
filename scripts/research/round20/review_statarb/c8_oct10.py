"""Crash Net: 10 October 2025 bar by bar for the lab's 2025 pick, and the lab's own stored low for the same version."""
from c3_sim import *
e = load(); r, t = sim(e, "5/10", 1, 40, 1, 0, trades=True)
t["T"] = pd.to_datetime(t.ts, unit="s"); x = t[(t["T"] >= "2025-10-10") & (t["T"] < "2025-10-11")].copy(); x["lo"] = x.low / x.lim - 1; x["wl"] = x.lo * x.w; x["wr"] = x.ret * x.w
print(x.groupby("T").agg(coins=("sym", "nunique"), n=("w", "size"), w=("w", "sum"), lo=("lo", "mean"), wl=("wl", "sum"), wr=("wr", "sum"), ret=("ret", "mean")).round(3).to_string())
b = x.groupby("T").w.sum().idxmax(); print(x[x["T"] == b].nsmallest(8, "lo")[["sym", "ref", "lim", "low", "lo", "v", "mi", "ret"]].round(4).to_string())
L = OUT.parents[1] / "statarb/data"; w = pd.read_parquet(L / "net_lows.parquet"); w.index = pd.date_range(end="2026-11-30", periods=len(w))
print(w.loc["2025-10-10", [k for k in w if k.startswith("5/10|H1h|top40") or k.startswith("5/10|H1|top40")]].round(3).to_dict(), list(w)[:2])
P2 = OUT.parents[2] / "round16/p2_data"; rows = []   # every trade open at 21:00 to 21:45, marked at each bar low against its fill
for z in t[(t["T"] >= "2025-10-10 20:00") & (t["T"] < "2025-10-10 22:00")].itertuples():
    q = pd.read_parquet(P2 / z.ex / "15m" / f"{z.sym}.parquet", columns=["open", "low"]).loc["2025-10-10 20:45":"2025-10-10 21:45"]
    for T, b in q.iterrows():
        s = int(T.timestamp())
        if z.ts <= s < max(z.end, z.ts + 900): rows.append((T, z.sym, z.mi, z.w, b.low / z.lim - 1, b.open / z.lim - 1))
m = pd.DataFrame(rows, columns="T sym mi w lo op".split()); m["wl"] = m.w * m.lo; m["wo"] = m.w * m.op
print(m.groupby("T").agg(coins=("sym", "nunique"), w=("w", "sum"), at_low=("wl", "sum"), at_open=("wo", "sum")).round(3).to_string()); print(m[m["T"] == m.groupby("T").wl.sum().idxmin()].sort_values("wl").head(8).round(3).to_string())

"""Part 2, all days: how far a coin's daily low and high on Bybit, Gate and MEXC lay from Binance's, 2021 to 2026. Writes data/idio.parquet, all Bybit coin-days with a gap over 2%, for 1-minute bars."""
from pathlib import Path
import numpy as np, pandas as pd
H = Path(__file__).resolve().parent; D = H / "data"; CD = H.parents[1] / "round20/carry/data"
rd = lambda v, f: pd.read_parquet(CD / f"p_{v}_{f}.parquet").astype("float32")
IDX = rd("bn", "o").index; med = lambda q: q.rolling(30, min_periods=15).median().shift(1)
B = {f: rd("bn", f) for f in "hlcq"}
def new(v):
    Z = {f: {} for f in "hlcq"}
    for p in (D / f"px_{v}").glob("*.parquet"):
        x = pd.read_parquet(p); x.index = pd.to_datetime(x.t, unit="s", utc=True)
        for f in Z: Z[f][p.stem] = x[f].astype("float32")
    return {f: pd.DataFrame(z).reindex(IDX) for f, z in Z.items()}
rows = []
for nm, V in (("bybit", {f: rd("by", f) for f in "hlcq"}), ("gate", new("gate")), ("mexc", new("mexc"))):
    c = B["c"].columns.intersection(V["c"].columns); ok = (med(B["q"][c]) > 5e6) & (med(V["q"][c]) > 1e6) & ((V["c"][c] / B["c"][c] - 1).shift(1).abs() < .02)
    lo, hi = (V["l"][c] / B["l"][c] - 1).where(ok), (V["h"][c] / B["h"][c] - 1).where(ok); y = IDX.year
    print(nm, "coin-days", int(ok.sum().sum()))
    for n, g in (("low", lo), ("high", hi)):
        a = g.abs(); print("  ", n, "gap over 1/2/5/10%, coin-days by year:", {int(k): [int((a[y == k] > t).sum().sum()) for t in (.01, .02, .05, .1)] for k in range(2021, 2027)}, "| Binance further:", round(float(((g > .02) if n == "low" else (g < -.02)).sum().sum() / max((a > .02).sum().sum(), 1)), 2))
        s = g.stack(); s = s[s.abs() > .02]; days = s.groupby(level=0).size(); print("     days with a gap over 2%:", len(days), "| share of them on the 20 busiest days", round(float(days.nlargest(20).sum() / days.sum()), 2))
        if nm == "bybit": rows.append(pd.DataFrame(dict(day=s.index.get_level_values(0), coin=s.index.get_level_values(1), gap=s.to_numpy(), side=n)))
x = pd.concat(rows); x["a"] = x.gap.abs(); x = x.sort_values("a", ascending=False); E = pd.read_parquet(D / "events.parquet"); x = x[~x.day.dt.tz_localize(None).isin(E.t.dt.normalize())]
x.to_parquet(D / "idio.parquet"); print("coin-days with a gap over 2% on Bybit outside the event days", len(x), x.day.dt.year.value_counts().sort_index().to_dict()); print(x.head(12).to_string())

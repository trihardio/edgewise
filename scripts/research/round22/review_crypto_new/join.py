"""Join hourly part and the miner tail, map Gate names to Binance symbols, save one npz. Prints the checks."""
from pathlib import Path
import re, numpy as np, pandas as pd
H = Path(__file__).resolve().parent; ROOT = H.parents[3]; D = H / "data"
p = {k: pd.read_parquet(D / f"p_{k}.parquet") for k in "ohcqf"}
m = pd.read_parquet(D / "miner_tail.parquet")
t = {k: m.pivot(index="day", columns="sym", values=v) for k, v in dict(o="open", h="high", c="close", q="qv").items()}
f = pd.read_parquet(ROOT / "data/cache/miner_all/funding.parquet"); f.index = pd.to_datetime(f.index, utc=True)
a = p["c"].loc["2026-10-01":"2026-10-31"]; b = t["c"].loc["2026-10-01":"2026-10-31"].reindex(columns=a.columns)
print("Oct 2026 close: share within 0.1%", float(((a / b - 1).abs() < 1e-3).sum().sum() / (a.notna() & b.notna()).sum().sum()), "both", int((a.notna() & b.notna()).sum().sum()), "only hourly", int((a.notna() & b.isna()).sum().sum()), "only miner", int((t["c"].loc["2026-10-01":"2026-10-31"].notna().sum().sum()) - (a.notna() & b.notna()).sum().sum()))
a = p["f"].loc["2025-11-01":"2026-10-30"]; b = f.reindex(index=a.index, columns=a.columns)
ok = a.notna() & b.notna(); print("funding overlap corr", np.corrcoef(a.values[ok.values], b.values[ok.values])[0, 1], "same sign", float((np.sign(a.values[ok.values]) == np.sign(b.values[ok.values])).mean()), "mean", a.values[ok.values].mean(), b.values[ok.values].mean())
print("shift test", [round(float(np.corrcoef(a.values[ok.values], np.nan_to_num(f.shift(k).reindex(index=a.index, columns=a.columns).values[ok.values]))[0, 1]), 3) for k in (-1, 0, 1)])
cut = pd.Timestamp("2026-11-01", tz="UTC")
J = {k: pd.concat([p[k][p[k].index < cut], (t[k] if k != "f" else f)[lambda x: x.index >= cut]]) for k in "ohcqf"}
cols = sorted(set(J["c"].columns)); idx = pd.date_range("2023-05-01", "2026-12-23", tz="UTC")
J = {k: v.reindex(index=idx, columns=cols).astype("float32") for k, v in J.items()}
g = pd.read_parquet(D / "gate.parquet"); gn = set(g.coin.unique())
def base(s): return s[:-4]
def look(b):
    c = [b, re.sub(r"^(1000000|1000|1M)", "", b), "1M" + b[7:] if b.startswith("1000000") else b]
    c += {"DODOX": ["DODO"], "LUNA2": ["LUNA"], "BEAMX": ["BEAM"], "RAYSOL": ["RAY"], "BROCCOLI714": ["BROCCOLI"]}.get(b, [])
    return next((x for x in c if x in gn), None)
mp = {s: look(base(s)) for s in cols}
print("symbols", len(cols), "with gate", sum(v is not None for v in mp.values()), "gate names unused", len(gn - set(mp.values())), sorted(gn - set(mp.values()))[:40])
print("without gate", [s for s, v in mp.items() if v is None][:120])
gg = {}
for k in ["long_liq_usd", "short_liq_usd", "open_interest_usd", "long_users", "short_users", "lsr_account", "top_long_account", "top_short_account"]:
    w = g.pivot_table(index="t", columns="coin", values=k, aggfunc="last"); w.index = pd.DatetimeIndex(w.index).tz_localize("UTC")
    gg[k] = np.column_stack([w[mp[s]].reindex(idx).values if mp[s] else np.full(len(idx), np.nan) for s in cols]).astype("float32")
np.savez(D / "panel.npz", idx=idx.strftime("%Y-%m-%d").values.astype("U10"), cols=np.array(cols), gate=np.array([mp[s] or "" for s in cols]), **{k: v.values for k, v in J.items()}, **gg)

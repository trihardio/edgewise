"""One slim table of the stored 2020-2026 limit plans (571 coins, point-in-time top 250) + the paper trades' claims tested on it."""
import glob, numpy as np, pandas as pd
from pathlib import Path
H = Path(__file__).parent; R = H.parents[3] / "data/results/research/crypto_round7/limits_hist"
C = "coin side t_dec level L stop close perp atr L_hold_filled L_hold_r L_hold_fee_r L_hold_fund_r L_hold_exit_ts L_hold_fill_ts M_hold_r M_hold_fee_r M_hold_fund_r M_hold_exit_ts M_hold_reason".split()
def load(kind="intraday_k24"):
    f = H / f"data/plans_{kind}.parquet"
    if not f.exists():
        x = []
        for p in glob.glob(str(R / f"work1_{kind}/*.parquet")):
            d = pd.read_parquet(p)
            if len(d) and set(C) <= set(d): 
                d = d[C].copy()
                for k in d.columns[d.dtypes == "float64"]:
                    if k not in ("t_dec",) and not k.endswith("_ts"): d[k] = d[k].astype("float32")
                x.append(d)
        pd.concat(x, ignore_index=True).to_parquet(f)
    return pd.read_parquet(f)
if __name__ == "__main__":
    for k in ("intraday_k24", "swing_k1"):
        d = load(k); d["y"] = pd.to_datetime(d.t_dec, unit="s").dt.year; d["h"] = pd.to_datetime(d.t_dec, unit="s").dt.hour // 4 * 4
        d["day"] = d.t_dec // 86400
        print(k, len(d), 'perp', d.perp.mean().round(2)); p = d[d.L_hold_filled]
        def t(x):
            g = x.groupby("day").L_hold_r.agg(["sum", "size"]); m = x.L_hold_r.mean(); return f"{m:+.3f} (t {m / ((((g['sum'] - m * g['size']) ** 2).sum()) ** .5 / len(x)):.1f})"
        if k[0] == "i":
            print(pd.DataFrame({(s, y): {h: round(q.L_hold_r.mean(), 3) for h, q in x.groupby("h")} for (s, y), x in p.groupby(["side", p.y // 2 * 2])}).to_string())
        print({(s, l): t(x) for (s, l), x in p.groupby(["side", "level"])})
        p = p.assign(sp=pd.cut((p.L - p.stop).abs() / p.L * 100, [0, .5, 1, 2, 4, 8, 50]))
        print(pd.DataFrame({s: {b: t(z) for b, z in x.groupby("sp", observed=True) if len(z) > 50} for s, x in p.groupby("side")}).to_string())

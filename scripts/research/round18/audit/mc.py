"""The seventh gate in risk.yaml (monte_carlo_dd95_max_pct 35) on the runs behind each grade: no grade reads it. Writes mc.csv."""
import warnings; warnings.filterwarnings("ignore")
import analyze as A, numpy as np, pandas as pd
from edgewise.backtest import montecarlo as mc
rows = []
for f in sorted((A.HERE / "cache/runs").glob("*.parquet")):
    slug, tag = f.stem.split("__")
    if tag not in ("tick", "tick_2024-12-08"): continue
    d = pd.read_parquet(f); d = d[(d.x == 1) & (d.entry_time >= d.cut)].sort_values("exit_time")
    if len(d) < 20: continue
    v = d.r.to_numpy(); b = mc.max_drawdown_pct(mc.simulate_blocks(v, 1.0))
    # overlap: entries in one month move together, so resample whole months in calendar blocks
    m = [g.r.to_numpy() for _, g in d.groupby(d.entry_time.dt.strftime("%Y-%m"))]; rng = np.random.default_rng(11)
    mm = [float(mc.max_drawdown_pct(np.concatenate([[1.0], np.cumprod(1 + np.concatenate([m[k] for k in rng.integers(0, len(m), len(m))]) / 100)]))) for _ in range(1000)]
    rows.append({"slug": slug, "n": len(d), "real_dd": round(float(mc.max_drawdown_pct(np.concatenate([[1.0], np.cumprod(1 + v / 100)]))), 1), "dd95_single": round(mc.monte_carlo(d.r, 1.0)["dd95_pct"], 1), "dd95_block": round(float(np.percentile(b, 95)), 1), "dd95_months": round(float(np.percentile(mm, 95)), 1)})
r = pd.DataFrame(rows); r.to_csv(A.HERE / "mc.csv", index=False); print(r.to_string(index=False))

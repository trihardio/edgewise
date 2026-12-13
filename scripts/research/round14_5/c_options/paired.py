"""Round 14.5 C: paired look at the plateau neighbours that beat V36 in the table (descriptive; no selection).
Per version: validation tail (full-1R losses, worst rolling 3 months, demo max drawdown at 0.25% and 1%) and the paired
week-clustered bootstrap of (version - V36) mean R on the same coin-Fridays. Writes out/paired.csv."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
W3 = Path(__file__).resolve().parents[2] / "round14" / "w3_options"
sys.path.insert(0, str(W3))
import run  # noqa: E402
OUT = Path(__file__).resolve().parent / "out"
m = pd.read_csv(OUT / "plateau_m_trades.csv.gz", parse_dates=["entry", "exit"])
p = pd.read_csv(OUT / "plateau_p_trades.csv.gz", parse_dates=["entry", "exit"])
def sel(d, ds, dw, cut, var="base"):
    g = d[(d.ds == ds) & (d.dw == dw) & (d["var"] == var)]
    return g[g.pct_ok] if cut == 0.5 else g[g.pct >= cut - 1e-9]
cells = {"P00": (.3, .1, .5), "P05": (.3, .15, .5), "P06": (.35, .05, .5), "P07": (.35, .1, .5), "P08": (.35, .15, .5)}  # P10 is a subset of P00 (same strikes): paired diff is 0 by construction
rows = []
for eng, d, per in (("Md", m, "design"), ("M", m, "validation"), ("P", p, "prints")):
    base = sel(d, *cells["P00"])
    base = base[base.entry < run.SPLIT] if eng == "Md" else (base[base.entry >= run.SPLIT] if eng == "M" else base)
    for k, c in cells.items():
        g = sel(d, *c)
        g = g[g.entry < run.SPLIT] if eng == "Md" else (g[g.entry >= run.SPLIT] if eng == "M" else g)
        j = base.merge(g, on=["coin", "entry"], suffixes=("_b", "_v"))
        wk = (j.entry - pd.Timestamp("2021-01-01", tz="UTC")).dt.days // 7
        s = j.groupby(wk).apply(lambda x: (x.R_v - x.R_b).sum()); n = j.groupby(wk).size()
        rng = np.random.default_rng(5); bi = rng.integers(0, len(s), (5000, len(s)))
        bm = s.to_numpy()[bi].sum(1) / n.to_numpy()[bi].sum(1)
        m3 = g.assign(mo=g.exit.dt.to_period("M")).groupby("mo").R.sum()
        m3 = m3.reindex(pd.period_range(m3.index.min(), m3.index.max(), freq="M"), fill_value=0).rolling(3).sum().min()
        rows.append({"engine": eng, "id": k, "n": len(g), "meanR": round(g.R.mean(), 4), "paired_diff_vs_V36": round((j.R_v - j.R_b).mean(), 4),
                     "diff_p5": round(float(np.percentile(bm, 5)), 4), "diff_p95": round(float(np.percentile(bm, 95)), 4),
                     "full_loss": int((g.R <= -0.99).sum()), "worst3m_R": round(float(m3), 2),
                     "maxDD_0.25%": round(100 * run.demo_dd(g.reset_index(drop=True), 0.0025), 2),
                     "maxDD_1%": round(100 * run.demo_dd(g.reset_index(drop=True), 0.01), 2)})
r = pd.DataFrame(rows); r.to_csv(OUT / "paired.csv", index=False); print(r.to_string(index=False))

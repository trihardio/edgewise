import sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
import core
d = pd.read_parquet(core.WORK / "days.parquet")
U = core.universe(d)
d["inU"] = [(r.date in U.get(r.code, {})) for r in d.itertuples()]
x = d[d.inU & (d.cp_mod == 900) & d.last_c.notna()].copy()
x["md"] = (x.last_c - x.cprint) / x.last_c * 100
x["des"] = x.date <= core.DESIGN_END
print("U with print at 15:00:", len(x), "design", int(x.des.sum()), "valid", int((~x.des).sum()))
gap = (x.last_c - x.cprint)
for X in (1.0, 1.5, 2.0, 2.5, 3.0, 4.0, 5.0):
    s = x[x.md >= X]
    stop_pct = (gap[s.index] / 2) / s.cprint
    Qv = np.minimum(core.RISK_PCT / 100 * core.EQUITY / stop_pct, core.MAXPOS_PCT / 100 * core.EQUITY)
    vauc = s.v_auc * s.cprint; vpost = s.v_post * s.cprint
    f = lambda cap, v: float((Qv <= cap * v).mean())
    # at ARB lock at the print (print <= ARB level)?
    arb_lock = float((s.cprint <= [core.ara_arb(p)[1] for p in (s.last_c * 0 + s.last_c)] ).mean()) if False else np.nan
    print(f"X>={X}%: n={len(s)} des={int(s.des.sum())} val={int((~s.des).sum())} days={s.date.nunique()} stocks={s.code.nunique()}"
          f" | fillA10%={f(.1, vauc):.2f} A5%={f(.05, vauc):.2f} B10%={f(.1, vpost):.2f} B25%={f(.25, vpost):.2f} Qmed={Qv.median()/1e6:.1f}m")

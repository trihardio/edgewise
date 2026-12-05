"""Round 8 scout, design dates only. Free MONTHLY fallback (IMF series mirrored on FRED, month averages stamped on the 1st).
Causal use: on decision date D (month K) only months <= K-2 are used (a month average is complete at month end and published later).
Signal = latest usable month above its own mean of the last 12 usable months. Window starts 2018-01 (12-month warm-up inside the window, first signal ~2019-03).
Target = basket close(D) -> close(D+20)."""
import numpy as np, pandas as pd, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from lead_lag_design import basket, BASK, C, START, END
for b, sid in [("coal","PCOALAUUSDM"),("cpo","PPOILUSDM"),("nickel","PNICKUSDM"),("gold",None)]:
    if not sid: continue
    m = pd.read_csv(C/f"FRED_{sid}.csv", index_col=0, parse_dates=True).iloc[:, 0]; m = m[m.index >= START]
    sig = (m > m.rolling(12).mean()).where(m.rolling(12).mean().notna())
    r, n = basket(BASK[b]); r = r.dropna(); D = r.index; cum = (1 + r).cumprod(); f20 = pd.Series(cum.shift(-20).values / cum.values - 1, index=D)
    per = D.to_period("M") - 2; x = pd.Series([sig.get(p.to_timestamp(), np.nan) for p in per], index=D)
    df = pd.DataFrame({"x": x, "f": f20}).dropna().iloc[::20]
    up, dn = df[df.x == True].f, df[df.x == False].f
    yr = {int(y): (round(100*g[g.x==True].f.mean(), 1), round(100*g[g.x==False].f.mean(), 1)) for y, g in df.groupby(df.index.year) if len(g) > 4}
    print(f"{b} {sid}: up {100*up.mean():+.2f}% (n={len(up)}) dn {100*dn.mean():+.2f}% (n={len(dn)}) non-overlap 20-session samples; by year (up,dn) {yr}")

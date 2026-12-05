"""Roll/jump audit on design dates (>= 2018-01-01): count of |1-day log return| > 8%, largest 3 moves with dates, std of daily return."""
import numpy as np, pandas as pd, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from lead_lag_design import ld
for t in ["MTF=F","CPO=F","ZL=F","NICK.L","GC=F","BZ=F","HG=F","IDR=X","WHC.AX","NHC.AX"]:
    r = np.log(ld(t)).diff().dropna(); big = r[r.abs() > .08]; top = r.abs().nlargest(3)
    print(f"{t:8} n={len(r)} sd={100*r.std():.2f}% >8%: {len(big)} top3 {[(str(i.date()), round(100*r[i],1)) for i in top.index]}")

"""Slice of round 19's survivor-free US panel: only issuers with a Wikipedia article. data/us/*.npy, columns = data/us/cols.csv"""
import sys; sys.dont_write_bytecode = True
from pathlib import Path
import numpy as np, pandas as pd
ME = Path(__file__).parent; U = ME.parents[1] / "round19/us_factory/data"; O = ME / "data/us"; O.mkdir(exist_ok=True)
m = pd.read_csv(ME / "data/map_us.csv"); j = np.sort(m.j.unique()); z = np.load(U / "meta.npz", allow_pickle=True); days = z["days"]; a = np.searchsorted(days, np.datetime64("2015-01-02"))
END, LAST = z["END"][j], z["LAST"][j]
for k in ("R", "O", "DV20", "MC", "P"):
    x = np.array(np.load(U / f"{k}.npy", mmap_mode="r")[a:, j], dtype="f4"); 
    if k == "R":
        d = np.flatnonzero((END == 2) & (LAST < len(days) - 1) & (LAST >= a)); x[LAST[d] + 1 - a, d] = -.5
    np.save(O / f"{k}.npy", x)
np.save(O / "days.npy", days[a:]); c = pd.DataFrame(dict(j=j, cik=z["ciks"][j], ys=z["YS"][j].astype(str), last=LAST - a, end=END, src=z["SRC"][j])); c["title"] = c.j.map(m.drop_duplicates("j").set_index("j").title); c.to_csv(O / "cols.csv", index=False)
MC, P, DV = (np.load(O / f"{k}.npy", mmap_mode="r") for k in ("MC", "P", "DV20")); y = days[a:].astype("datetime64[Y]").astype(int) + 1970
for t in range(2015, 2027):
    i = np.flatnonzero(y == t)[100]; al = c["last"].values >= i; mc = np.array(MC[i]); print(t, "alive", int((al & np.isfinite(P[i - 5:i + 1]).any(0)).sum()), "mc", int((al & (mc > 0)).sum()), "mc>300m", int((al & (mc > 3e8)).sum()), "mc>300m, no dv", int((al & (mc > 3e8) & ~(np.array(DV[i]) > 0)).sum()), "dead later", int((al & (mc > 3e8) & (c.end.values > 0)).sum()), "max mc bn", round(float(np.nanmax(mc)) / 1e9), "R max", round(float(np.load(O / "R.npy", mmap_mode="r")[i].max()), 2))

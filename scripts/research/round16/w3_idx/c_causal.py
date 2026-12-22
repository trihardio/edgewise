"""Part C truncation test: every signal set recomputed on data cut at the signal bar must equal the full-data value."""
import numpy as np
import pandas as pd

import c_run as R
import w3common as K

K.prime()
rs = pd.read_parquet(K.OUT / "c_rs.parquet")
mk = R.ihsg()
bad = checked = 0
for sym in ["IDX:BBRI", "IDX:ANTM", "IDX:MDKA", "IDX:BRPT", "IDX:ADRO", "IDX:TLKM", "IDX:INCO", "IDX:PGAS"]:
    d = K.C.panel()[sym]
    r = rs[rs["sym"] == sym].set_index("day")["rs"]
    full, _, _ = R.signals(sym, d, r, mk)
    for name, arr in full.items():
        for q in np.flatnonzero(arr)[:6]:
            cut, _, _ = R.signals(sym, d.iloc[:q + 1], r[r.index <= d.index[q]], mk[mk.index <= d.index[q]])
            checked += 1
            bad += int(cut[name][-1] != arr[q])
print(f"truncation test: {checked} signals checked, {bad} differ")

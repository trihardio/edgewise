"""The lab's own code and data, read only, with SPCX (another company's history in front) taken out; and the size of single years."""
import sys; from pathlib import Path
sys.dont_write_bytecode = True; D0 = Path(__file__).resolve().parent; sys.path.insert(0, str(D0.parent / "ndx_rotation"))
import numpy as np, book, pandas as pd
from book import *
r0, p = picked(); W = assemble(p); r, to, n = trade(W); line("lab claim, as run by me", r, f"turnover {to:.1f}")
L = pd.read_csv(D0.parent / "ndx_rotation/returns_strongest_few.csv"); a = np.searchsorted(yr, 2014); print("same as the lab's csv:", bool(np.allclose(L.iloc[:, 1].values, r[a:a + len(L)], atol=2e-6)))
j = int(np.flatnonzero(NAME == "SPCX")[0]); W2 = assemble(p, (j,)); r2, to, n = trade(W2); line("without SPCX", r2, f"turnover {to:.1f}"); y26 = yr == 2026; print("2026: with", round(100 * (np.prod(1 + r[y26]) - 1), 1), "without", round(100 * (np.prod(1 + r2[y26]) - 1), 1), "| other years changed:", bool(np.abs(r[~y26] - r2[~y26]).max() > 1e-6))
pd.DataFrame({"date": days[a:], "ret": np.round(r2[a:], 8)}).to_csv(D0 / "returns_strongest_few_corrected.csv", index=False)
print(W[-1][W[-1] > .02].round(3), NAME[W[-1] > .02])

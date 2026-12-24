"""Miner All as the reviewer corrected it (five facts removed, January choices from the past, scaled by past gross): daily holdings after its own band, saved as targets."""
import sys; sys.dont_write_bytecode = True
import os
from pathlib import Path
import numpy as np, pandas as pd
ME = Path(__file__).resolve().parent; R = ME.parents[1]; Q = R / "round20/review_alpha_miner"; os.chdir(Q)
src = (Q / "c4_account.py").read_text().split('if __name__ == "__main__"')[0]; sys.argv = ["c4", "lab_drop", "all"]
a = "w = n * (1 + r) / (1 + e.sum())"; assert src.count(a) == 1; src = src.replace(a, a + "; HOLD is not None and HOLD.__setitem__(t, n)")
ns = {"__name__": "c4", "HOLD": None}; exec(compile(src, "c4", "exec"), ns)
P = (ns["M"] / ns["past"][:, None]).astype(np.float32); y, ch, V = ns["nest"](P); ref = pd.read_csv(Q / "returns_miner_all_corrected.csv", index_col=0, parse_dates=True).iloc[:, 0]; print("corr with corrected file", y.reindex(ref.index).corr(ref), float((y.reindex(ref.index) - ref).abs().max()), ch)
idx = ns["idx"]; W = np.zeros((ns["T"], ns["N"]), np.float32)
for i, yr in zip(ch, range(2022, 2027)):
    s, b, e = i; ns["HOLD"] = np.zeros_like(W); _, tn, gr, _ = ns["acct"](ns["slow"](P, s), b, e); on = np.nonzero(idx.year == yr)[0] - 1; on = on[on >= 0]; W[on] = ns["HOLD"][on]; print(yr, i, "turnover", round(tn[idx.year == yr].mean(), 3), "gross", round(gr[idx.year == yr].mean(), 2))
W = pd.DataFrame(W, idx, ns["cols"]); W.loc[:, (W != 0).any()].to_parquet(ME / "data/T_miner.parquet"); ref.rename("ret").rename_axis("date").to_csv(ME / "data/R_miner.csv")

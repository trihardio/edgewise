"""Why does plain momentum earn 28% a year in lib.book and 7% in v1.py? Same quarters, side by side: open fills against close fills, and which names differ."""
import numpy as np, pandas as pd, lib, panel
from final_quarter import era
m, mv, gate, S = era(False); days = m["C"].index; q = pd.Series(days.to_period("Q"), days); out = {}
m2 = dict(m); m2["O"] = m["C"].where(m["traded"])                     # fill at the close of the same day instead of its open
for s in ("mom", "forbank+mom"):
    for nm, mm in (("open", m), ("close", m2)):
        r, T, _ = lib.book(mm, S[s], n=10, every=400, start="2020-12-29", gate=gate(0)); e = (1 + r).groupby(r.index.to_period("Q")).prod() - 1; out[s, nm] = e * 100; print(s, nm, lib.stat(r["2021":])["cagr"], lib.stat(r["2021":])["yr"]); lib.log("check", f"v2 {s} {nm} fill", "quarter book", str(lib.stat(r['2021':])["cagr"]))
        if nm == "open": T["q"] = T["in"].dt.to_period("Q"); print(T.groupby("q").code.apply(" ".join).tail(3).to_string()); print("n per quarter", T.groupby("q").size().tolist())
print(pd.DataFrame(out).round(1).to_string())

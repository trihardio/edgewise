"""Flow Book v2 target weights (rebuilt with the reviewer's own code) saved for the veto test."""
import os, sys; os.environ["DEC"] = "1"; sys.dont_write_bytecode = True
import pathlib, itertools; R19 = pathlib.Path(__file__).resolve().parents[2] / "round19"; sys.path[:0] = [str(R19 / "review_flowbook")]
from rv import *
tot = 0; k = 0; tp = {t: groups(uni(t)) for t in (40, 80, 150)}
for st in SETS:
    sc = {t: sum(g[a].fillna(0) for a in st).where(g[st[0]].notna()) for t, g in tp.items()}
    for q in QS:
        d = {t: day(sc[t], q).astype("float32") for t in sc}
        for u in UN.values():
            w = sum(d[t] for t in u) / len(u)
            for hs in HS.values(): tot = tot + sum(w.rolling(n, min_periods=1).mean() for n in hs) / len(hs); k += 1
tot = tot / k; W = tot + trend(); tot.astype("float32").to_parquet(pathlib.Path(__file__).parent / "data/flow_only_w.parquet"); W.astype("float32").to_parquet(pathlib.Path(__file__).parent / "data/flow_w.parquet"); print(k, "versions", stats(simulate(W).loc["2022":].ret), "flow alone", stats(simulate(tot).loc["2022":].ret))

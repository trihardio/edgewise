"""Run the lab's own functions read-only for its main setting and set its trades beside mine."""
import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).parents[1] / "us_text")); import numpy as np, pandas as pd
import final as F
H = Path(__file__).parent / "data"
e, A, F3 = F.pool()
for Y in (2015, 2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024, 2025, 2026, 2027): print(Y, "; ".join(f"{x[2].replace('8-K ', '')}({x[0]},{x[1]})" for x in F.rule(e, A, Y, 2.5, .02)))
p, S = F.book(e, A, F3, (2.5, .02), 63); t = S["trades"]; t["net"] = t.pnl + t.hpnl; print(F.stats(S["ret"], S["t"], "main")[0]); t["y"] = F.yr[t.k]; print(t.groupby("y").net.agg(["size", "sum"]).round(3).T.to_string()); print("src", t.groupby(F.SRC[t.j]).net.agg(["size", "sum"]).round(3).to_string())
t["src"] = F.SRC[t.j]; t["fee"] = 100 * F3[t.k.values, t.j.values]; t["mc"] = F.MC[t.k.values - 1, t.j.values]; t.to_parquet(H / "lab_tr.parquet"); p[["j", "k", "a63", "x63", "net", "f2", "y"]].to_parquet(H / "lab_ev.parquet"); np.savez(H / "lab_main.npz", ret=S["ret"], t=S["t"], gross=S["gross"])

"""Every version in one table (design for all; validation only for the finalist V33). Writes out/all_versions.csv and
out/all_versions.md."""
import pandas as pd

import common as C
import evaluate as E
from versions import V

files = ["r1_15", "r1_f3", "r2_15", "r2_f3", "r2b_15"]
df = pd.concat([pd.read_parquet(C.OUT / f"{f}.parquet") for f in files], ignore_index=True)
rows = []
for v in sorted(df.ver.unique(), key=lambda x: int(x[1:])):
    for split in ("design", "validation"):
        if split == "validation" and v != "V33":
            continue
        g = df[(df.ver == v) & (df.split == split)]
        s = E.stats(g)
        f = g[g.filled]
        s["gross%"] = 100 * (2 * f.net1 - f.net2).mean()
        for k, gg in g.groupby("shared"):
            s[f"R_{k}"] = gg.R1.mean()
        s["R_fastbear"] = g[g.fast == 1].R1.mean()
        for y, gg in g.groupby(g.time.dt.year):
            s[f"R_{y}"] = gg.R1.mean()
        s.update({"ver": v, "split": split, "fam": V[v]["fam"], "entry": V[v].get("etype")})
        rows.append(s)
t = pd.DataFrame(rows)
t.to_csv(C.OUT / "all_versions.csv", index=False)
cols = ["ver", "fam", "entry", "split", "placed", "fill%", "days", "win%", "be_win%", "meanR", "meanR_2x", "PF", "PF_2x",
        "boot5", "net%", "gross%", "R_bull", "R_mixed", "R_bear", "R_fastbear", "R_2020", "R_2021", "R_2022", "R_2023",
        "R_2024", "R_2025", "R_2026"]
cols = [c for c in cols if c in t]
(C.OUT / "all_versions.md").write_text(C.md(t[cols].round(3), index=False) + "\n")
print(t[["ver", "split", "placed", "meanR", "meanR_2x", "gross%"]].round(3).to_string(index=False))

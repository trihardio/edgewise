"""Mechanics: training-window quantiles of the flow readings at w = 0 per event kind (no returns), to set grids."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import pandas as pd
import lib
E = pd.read_parquet(lib.OUT / "events.parquet").reset_index(names="eid")
F = pd.read_parquet(lib.OUT / "flows.parquet")
J = F[F.w == 0].merge(E[["eid", "kind", "set", "t"]], on="eid")
J = J[J.set == "train"]
q = [0.1, 0.25, 0.5, 0.75, 0.9]
pd.set_option("display.width", 200)
for kind, cols in {"PUMP24": ["dW4", "dW24", "dA4", "dA24", "dOI4", "dOI24"], "SPIKE1": ["dW4", "dW24", "dA4", "dA24", "dOI4", "dOI24"],
                   "START": ["lW12", "lW24", "lOI12", "lOI24"], "DROP1": ["dOI4", "dOI24", "fund"], "DROP4": ["dOI4", "dOI24", "fund"]}.items():
    g = J[J.kind == kind]
    t = g[cols].quantile(q).T.round(3)
    t["n"] = g[cols].notna().sum()
    print(kind, "train events", len(g), "first with W reading", g.loc[g["dW24"].notna(), "t"].min() if "dW24" in g else "")
    print(t.to_string())

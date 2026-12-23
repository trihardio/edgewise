"""Pendle principal tokens: panel of every market ever (dead ones too). A = USD value of one unit at maturity implied by price and yield."""
from pathlib import Path
import numpy as np, pandas as pd
D = Path(__file__).parent / "data/pendle"
def markets():
    m = pd.read_csv(D / "markets.tsv", sep="\t", header=None, names=["chain", "kind", "addr", "name", "exp", "start", "pt", "und", "fee", "liq", "cat"], quoting=3)
    m["id"] = m.chain.astype(str) + "-" + m.addr; m["exp"] = pd.to_datetime(m.exp); m["start"] = pd.to_datetime(m.start); return m.drop_duplicates("id").set_index("id")
def panel():
    m = markets(); r = []
    for f in (D / "p").glob("*.tsv"):
        h = D / "h" / f.name
        if f.stat().st_size == 0 or h.stat().st_size == 0 or f.stem not in m.index: continue
        p = pd.read_csv(f, sep="\t", header=None, names=["date", "o", "hi", "lo", "c", "vol"]); y = pd.read_csv(h, sep="\t", header=None, names=["date", "imp", "und_apy", "tvl"])
        x = y.merge(p, on="date", how="outer").sort_values("date"); x["id"] = f.stem; r.append(x)
    x = pd.concat(r); x["date"] = pd.to_datetime(x.date); x.loc[(x.imp > 5) | (x.imp < -.9), "imp"] = np.nan; x = x.drop_duplicates(["id", "date"]).join(m[["name", "exp", "fee", "chain", "und", "cat", "start"]], on="id")
    x["ttm"] = (x.exp - x.date).dt.days / 365.25; x["A"] = x.c * (1 + x.imp) ** x.ttm.clip(lower=0); return x.reset_index(drop=True)

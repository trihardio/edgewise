"""One panel of total-return opens and closes for funds, futures and indexes, from files earlier rounds already saved. data/tr_c.parquet, data/tr_o.parquet."""
import pandas as pd, numpy as np
from pathlib import Path
R = Path(__file__).resolve().parents[2]; D = Path(__file__).parent / "data"
C, O = {}, {}
def add(s, adj, close, open_):
    adj = adj.astype(float).dropna(); adj = adj[adj > 0]
    if len(adj) < 300 or (s in C and C[s].index[0] <= adj.index[0]): return
    C[s] = adj; o = open_.astype(float).where(open_ > 0) * (adj / close); O[s] = o.reindex(adj.index)
u = pd.read_parquet(R / "round19/us_leverage/data/yahoo.parquet")
for s in u.columns.get_level_values(1).unique(): add(s, u["Adj Close", s], u["Close", s], u["Open", s])
m = pd.read_parquet(R / "round19/macro/data/etf.parquet")
for c in [c for c in m if c.startswith("Close|")]: s = c[6:]; add(s, m[f"Adj Close|{s}"], m[c], m[f"Open|{s}"])
y = pd.read_parquet(R / "round20/macro_new/data/yf.parquet")
chk = {}
for c in [c for c in y if c.endswith("|Close")]:
    s = c[:-6]
    if s in C: a = C[s].reindex(y.index); b = y[c]; k = a.notna() & b.notna(); chk[s] = float((a[k].pct_change() - b[k].pct_change()).abs().gt(.002).mean()) if k.sum() > 100 else None
    add(s, y[c], y[c], y[f"{s}|Open"])
print("yf vs adjusted: share of days that differ over 0.2%", {k: round(v, 4) for k, v in list(chk.items())[:12] if v is not None})
a = pd.read_parquet(R / "round20/attention/data/etf_c.parquet"); ao = pd.read_parquet(R / "round20/attention/data/etf_o.parquet")
for s in a: add(s, a[s], a[s], ao[s])
for f in sorted((R / "round20/idx_links/data/world").glob("*.parquet")):
    d = pd.read_parquet(f); d = d.set_index(pd.to_datetime(d["date"])) if "date" in d else d
    if "adj" in d and "open" in d and f.stem.isupper() and "." not in f.stem and "_" not in f.stem: add(f.stem, d.adj, d.close, d.open)
C = pd.DataFrame(C).sort_index(); O = pd.DataFrame(O).reindex(C.index); C.index = O.index = pd.DatetimeIndex(C.index).normalize()
C.loc["1927":].astype("f8").to_parquet(D / "tr_c.parquet"); O.to_parquet(D / "tr_o.parquet")
if __name__ == "__main__":
    print(C.shape); print(" ".join(f"{s}:{str(C[s].first_valid_index())[:7]}" for s in C))
    r = C.apply(lambda s: s.dropna().pct_change()); bad = [(s, str(r[s].abs().idxmax())[:10], round(float(r[s].abs().max()), 2), round(float((r[s].dropna() == 0).mean()), 3), round(float(O[s].isna().sum() / C[s].notna().sum()), 2)) for s in C]
    print("biggest move, share flat, share no open:", [b for b in bad if b[2] > .35 or b[3] > .06 or b[4] > .05])

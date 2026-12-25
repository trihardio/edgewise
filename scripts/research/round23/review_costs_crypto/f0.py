"""Flow v2 targets from the round 19 reviewer's own code: raw grid + trend, scaled to 15% volatility. Row = trade day (closed day + 1)."""
import os, sys; os.environ["DEC"] = "1"; sys.dont_write_bytecode = True
sys.path.insert(0, "scripts/research/round19/review_flowbook")
from rv import *
D = "scripts/research/round23/review_costs_crypto/data/"
w = pd.read_parquet("scripts/research/round21/vetoes/data/flow_w.parquet").reindex(index=idx, columns=cols).fillna(0).astype(float)
s, k = voltarget(w); s.index = s.index.tz_localize(None) + pd.Timedelta(days=1); s = s["2022-01-01":].astype("float32")
s.to_parquet(D + "flow_scaled.parquet")
Z = np.load("scripts/research/round22/review_coin_books_2/data/panel.npz"); C2 = [str(c) for c in Z["coins"]]
g = s.abs().sum(1); print("gross", g.groupby(g.index.year).mean().round(2).to_dict(), "scale", k["2024":].describe().round(2).to_dict()); miss = s.drop(columns=[c for c in s if c in C2]).abs()
print("weight in coins the lean panel lacks, by year", (miss.sum(1) / g).groupby(g.index.year).mean().round(3).to_dict(), "coins", int((miss.sum() > 0).sum()))

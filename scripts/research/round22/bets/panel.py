"""One table of nine coins: market x minute with this minute's quote, next minute's quote and trades, own bars and Bitcoin's bars -> data/panel.parquet"""
from lib import *
KS = range(1, 15); BF = ["z0", "r1", "r3", "r5", "r15", "i1", "i5"]; B = grid(pd.read_parquet(D / "data/perp_BTCUSDT.parquet")); A = []
for s in "BTC ETH SOL XRP DOGE HYPE ZEC BNB NEAR".split():
    l = lists(f"KX{s}15M"); l = l[(l.c >= "2026-11-02") & (l.c < "2026-12-24")]; F = feats(grid(pd.read_parquet(D / f"data/perp_{s}USDT.parquet")), l.o, KS)
    G = feats(B, l.o, KS)[["t", "k"] + BF].rename(columns={c: "b" + c for c in BF}); q = quotes("c", l); g = q.groupby("t"); same = g.k.shift(-1) == q.k + 1
    for c in ("lo", "hi", "vol"): q[c + "1"] = g[c].shift(-1).where(same)
    l["y1"] = l.yes.shift(1).where(l.c.diff() == pd.Timedelta(minutes=15)); l["prev"] = l.yes.rolling(3).sum().shift(1)
    x = q.merge(F, on=["t", "k"]).merge(G, on=["t", "k"]).join(l[["yes", "c", "o", "y1", "prev"]].rename(columns={"o": "op"}), on="t"); x["coin"] = s
    x[x.select_dtypes("float64").columns] = x.select_dtypes("float64").astype("float32"); A.append(x); print(s, len(l), len(x), x.t.nunique(), "both quotes", round(((x.bid > 0) & (x.ask < 1)).mean(), 3), "yes", round(l.yes.mean(), 3), flush=True)
pd.concat(A, ignore_index=True).to_parquet(D / "data/panel.parquet.part"); (D / "data/panel.parquet.part").rename(D / "data/panel.parquet")

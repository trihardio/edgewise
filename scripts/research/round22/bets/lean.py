"""Does the lean (quotes follow Bitcoin's last move too far) show month by month on Bitcoin February to October, and coin by coin in November? December is not read."""
from lib import *
h = pd.read_parquet(D / "data/btc_design.parquet"); h = h[h.c < "2026-11-02"].assign(coin="BTC"); j = pd.read_parquet(D / "data/panel.parquet"); j = j[(j.c < "2026-12-01") & j.k.between(3, 9) & (j.bid > 0) & (j.ask < 1)]
for c in ("z0", "r1", "r3", "r5", "r15", "r30", "r60", "r240", "i1", "i5", "i15", "i60"):
    h["b" + c] = h[c]
    if "b" + c not in j: m = j[j.coin == "BTC"].set_index(["o" if "o" in j else "op", "k"])[c]; j["b" + c] = m.reindex(pd.MultiIndex.from_arrays([j.op, j.k])).to_numpy()
C = ["t", "k", "c", "coin", "yes", "bid", "ask", "bid1", "ask1", "z0"] + ["b" + c for c in ("r1", "r3", "r5", "r15", "r30", "r60", "r240", "i1", "i5", "i15", "i60")]
j = pd.concat([h[[c for c in C if c in h]], j[C]], ignore_index=True); j["mid"] = (j.bid + j.ask) / 2; j["day"] = j.c.dt.date; j["m"] = j.c.dt.to_period("M").astype(str)
def slope(z, v):
    """Miss of the quote on v, one slope, clustered by day."""
    w = z.mid * (1 - z.mid); g = pd.DataFrame({"n": (z.yes - z.mid) * z[v], "d": w * z[v] ** 2}).groupby(z.day).sum(); b = g.n.sum() / g.d.sum(); e = g.n - b * g.d; return b, b * g.d.sum() / np.sqrt((e ** 2).sum())
V = C[10:]; sets = {"BTC Feb-Oct": j[(j.coin == "BTC") & (j.m < "2026-11")], "BTC Nov": j[(j.coin == "BTC") & (j.m == "2026-11")], "others Nov": j[(j.coin != "BTC")]}
print(pd.DataFrame({n: {v: "%+.3f (%+.1f)" % slope(z.dropna(subset=[v]), v) for v in V} for n, z in sets.items()}).to_string()); print({n: (len(z), z.t.nunique(), z.day.nunique()) for n, z in sets.items()})
print(pd.DataFrame({m: {v: "%+.2f (%+.1f)" % slope(z, v) for v in ("br15", "br30", "br60", "bi5", "bi15")} for m, z in sets["BTC Feb-Oct"].groupby("m")}).T.to_string())
print(pd.DataFrame({m: {v: "%+.2f (%+.1f)" % slope(z, v) for v in ("br15", "br30", "br60", "bi5", "bi15")} for m, z in j[j.m == "2026-11"].groupby("coin")}).T.to_string())

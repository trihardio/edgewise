"""Gate liquidations by coin (daily since 2023-10-11): does the forced side predict the next days?"""
from base import *
P = Pan("2023-10-01"); G = RS / "round20/insider_crypto/data/gate"
print("btc fp mean", np.nanmean(P.fp[:, P.cols.index("BTCUSDT")]) * 1e4)
if not (D / "gate_liq.parquet").exists():
    fr = []
    for f in sorted(G.glob("*.parquet")):
        x = pd.read_parquet(f, columns=["t", "long_liq_usd", "short_liq_usd", "open_interest_usd", "lsr_account", "top_lsr_size", "long_users", "short_users"]); x["coin"] = f.stem; fr.append(x)
    x = pd.concat(fr); x = x[x.t < "2026-12-23"]; x.to_parquet(D / "gate_liq.parquet")
x = pd.read_parquet(D / "gate_liq.parquet"); pv = lambda c: x.pivot_table(index="t", columns="coin", values=c, aggfunc="last").astype(float)
L, S, O = pv("long_liq_usd"), pv("short_liq_usd"), pv("open_interest_usd")
print("coins with data by year", {y: int((g.notna().any()).sum()) for y, g in O.groupby(O.index.year)}, "share of coin days with zero liq", round(float(((L + S) == 0).sum().sum() / (L + S).notna().sum().sum()), 3))
print("match with panel", len(set(L.columns) & set(P.coin)), "of", len(set(P.coin)))
lg = np.log1p; F = {}
for n in (1, 3, 7, 14, 30):
    l, s, o = L.rolling(n, min_periods=1).sum(), S.rolling(n, min_periods=1).sum(), O.rolling(n, min_periods=1).mean().where(lambda v: v > 1e4)
    F[f"liqnet{n}"] = P.fact((l - s) / o)                       # high = longs were forced out: does it bounce?
    F[f"liqshare{n}"] = P.fact(((l - s) / (l + s)).where(l + s > 0))
    F[f"liqall{n}"] = P.fact((l + s) / o)
    if n > 1: F[f"oichg{n}"] = P.fact(np.log(O.where(O > 1e4)).diff(n))
U = {"100": P.uni(100), "50": P.uni(50), "200nm": P.uni(200, memes=False)}
sweep(P, "gate_liq", F, U, a="2023-10-20")

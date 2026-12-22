"""Stage 7: the shrunk mix of daily facts (00 UTC) through a risk-aware book; how it relates to the flow book machine."""
from sdf import *
P = Panel(); L = pd.read_parquet(ME.parent / "flowbook/data/long.parquet"); cols = [c for c in L if c not in META]
R = Rff(P, L, cols, 14, 0)
T, B = chain(R, ["mean", "sign", "soft2", "ridge10"], cols, smooth=False)
S = {k: (v * P.vol.clip(lower=.01)).where(v != 0) for k, v in T.items()}
pd.to_pickle(S, ME / "data/S7.pkl"); X = {}
for k in S:
    x = pnl(P, hold(T[k], 14)); log("s7", f"{k} plain H14", x); X[k, "plain"] = x
for k in ("mean", "soft2"):
    for top in (40, 80, 100):
        for sh in (.3, .6):
            W = optbook(P, S[k], top, shrink=sh, H=1)
            for H in (14, 28):
                x, tu = pnl(P, hold(W, H), parts=True); log("s7", f"{k} opt top{top} sh{sh} H{H} to{tu['2022':].mean():.2f}", x); X[k, top, sh, H] = x
pd.to_pickle(X, ME / "data/X7.pkl")
m = pd.read_csv(ME.parent / "flowbook/returns_flow_machine.csv", index_col=0, parse_dates=True).ret
v2 = pd.read_csv(ME.parent / "flowbook/returns_flow_v2.csv", index_col=0, parse_dates=True).ret
f = lambda z: z.set_axis(z.index.tz_localize(None) if z.index.tz else z.index)  # noqa: E731
m, v2 = f(m), f(v2)
V = pd.read_parquet(ME / "data/s4.parquet"); X["rf stumps"] = pnl(P, lin(P, wide(P, L, V["rf stumps ff.05 h14"].to_numpy()), H=14))
V1 = pd.read_parquet(ME / "data/s1.parquet"); X["lgb28"] = pnl(P, lin(P, wide(P, L, V1["lgb_volz_28"].to_numpy()), H=14)); X["lgb1"] = pnl(P, lin(P, wide(P, L, V1["lgb_volz_1"].to_numpy()), H=14), 0)
for k in (("mean", "plain"), ("mean", 80, .6, 14), "rf stumps", "lgb28", "lgb1"):
    x = f(X[k])["2022":]; o = []
    for b in (m, v2):
        b = b.reindex(x.index).fillna(0); be = x.cov(b) / b.var(); e = x - be * b; o.append(f"corr {x.corr(b):.2f} alpha t {e.mean() / e.std() * len(e) ** .5:.2f}")
    print(k, "| machine", o[0], "| v2", o[1])

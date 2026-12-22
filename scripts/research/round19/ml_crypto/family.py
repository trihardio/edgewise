"""Hindsight check on the model family: put the trees, plain ridge forecasts, neural nets and long-only pickers back in the yearly choice."""
from opt import *
P = Panel(); C = pd.read_parquet(ME / "data/cells.parquet"); L = pd.read_parquet(ME.parent / "flowbook/data/long.parquet", columns=["d", "s"]); O = {}
for f in ("s1", "s4"):
    V = pd.read_parquet(ME / f"data/{f}.parquet")
    for k in V: O[f + k] = pnl(P, lin(P, wide(P, L, V[k].to_numpy()), H=14))
O |= {f"small {k}": v for k, v in pd.read_pickle(ME / "data/R9c.pkl").items()} | {f"s15 {k}": v for k, v in pd.read_pickle(ME / "data/X15.pkl").items() if "rff" not in k[1]}
O = pd.DataFrame(O).reindex(C.index); print("other families", O.shape[1], "median sharpe 22-26", round(O["2022":].apply(lambda x: stat(x)["sr"]).median(), 2))
def chain_(D, n):
    out = []
    for y in range(2022, 2027):
        past = D["2021-07-15":f"{y - 1}-12-30"]; s = (past.mean() / past.std()).sort_values(ascending=False).index[:n]; r = D.loc[str(y), s]
        out.append((r / past[s].std() * .0075).mean(axis=1))                       # each pick at equal past volatility, about 15% a year
    return pd.concat(out)
for nm, D in (("menu only", C), ("other families only", O), ("menu + others", pd.concat([C, O], axis=1))):
    for n in (10, 20, 40): log("family", f"yearly best {n}, {nm}", chain_(D, n))
b = pd.concat([C, O], axis=1); b = b.loc[:, b[:"2021-12-30"].std() > 1e-6]; log("family", "average of every model of every family", (b.div(b[:"2021-12-30"].std()) * .0075).mean(axis=1)["2022":])

"""Targets (row d = decided at d's close, traded at the next 00:00 UTC open) of the daily perp books: Flow v2, Flow Machine, ML Book, Winner Picker. Each checked against its saved returns."""
import sys; sys.dont_write_bytecode = True
from pathlib import Path
import numpy as np, pandas as pd
ME = Path(__file__).resolve().parent; R = ME.parents[1]; OUT = ME / "data"
sys.path.insert(0, str(R / "round19/flowbook"))
from core import *  # noqa
F = R / "round19/flowbook"
P = Panel(); rd = lambda k: pd.read_parquet(F / f"data/T_{k}.parquet").astype(float)  # noqa
print(P.idx[0], P.idx[-1], len(P.cols))
def save(nm, W, ref):
    x = pnl(P, W); r = pd.read_csv(ref, index_col=0, parse_dates=True).ret; r.index = r.index.tz_localize(None) if r.index.tz else r.index
    y = x.tz_localize(None).reindex(r.index); print(nm, "max gap to saved returns", float((y - r).abs().max()), "corr", round(y.corr(r), 4), "turnover/day", round(pnl(P, W, parts=True)[1]["2022":].mean(), 3), "gross", round(W.abs().sum(axis=1)["2022":].mean(), 2), "cost %/yr", round((pnl(P, W, 0) - x)["2022":].mean() * 36500, 1))
    W = W.astype(np.float32); W.index = W.index.tz_localize(None); W.columns = [c.split(":")[1] for c in W]; W.loc[:, (W != 0).any()].to_parquet(OUT / f"T_{nm}.parquet")
if __name__ == "__main__":
    Q = rd("trend"); lay = lambda X: band(P, vol_target(P, X), .002)  # noqa
    save("flow_v2", lay(rd("v2") + Q), F / "returns_flow_v2.csv")
    LAY = {"none": lambda X: X, "trend": lambda X: X + Q, "vt": lay, "trend+vt": lambda X: lay(X + Q)}; H = {k: pnl(P, fn(rd("grid10") * 0 + pd.read_parquet(F / "data/base_T.parquet").astype(float))) for k, fn in LAY.items()}
    B = rd("blind_t2"); D = {k: LAY[k](B) for k in LAY}; W = pd.DataFrame(0., P.idx, P.cols)      # the layer is picked each January on the old live book's past, as in a17_chain.py
    for y in range(2022, 2027):
        k = max(H, key=lambda k: g(H[k]["2020-09":f"{y - 1}-12-31"])); a, b = (P.idx.searchsorted(pd.Timestamp(f"{q}-01-01", tz="UTC")) - 1 for q in (y, y + 1)); q = slice(a, b if y < 2026 else None); W.iloc[q] = D[k].iloc[q].to_numpy(); print(y, k)
    save("flow_machine", W, F / "returns_flow_machine.csv")
    M = R / "round19/ml_crypto"
    f = lambda k: pd.read_parquet(M / f"data/{k}.parquet").astype(float).set_axis(P.idx).set_axis(P.cols, axis=1)  # noqa
    save("ml_book", f("T_choose"), M / "returns_ml_chooser_gross1.csv")
    O = pd.read_parquet(M / "data/pick.parquet"); O["small_updn"], O["all_updn"] = O.small_up30 - O.small_dn30, O.all_up30 - O.all_dn30
    U = P.uni(100).astype(float); MK = -U.div(U.sum(axis=1), axis=0).fillna(0)
    def wide(v):
        x = np.full((len(P.idx), len(P.cols)), np.nan); x[O.d.to_numpy().astype(int), O.s.to_numpy().astype(int)] = v; return pd.DataFrame(x, P.idx, P.cols)
    def base(k, N, H): r = wide(O[k].to_numpy()).rank(axis=1, ascending=False); a = (r <= N).astype(float); return hold(a.div(a.sum(axis=1).clip(lower=1), axis=0), H)
    CE = [(sl, k, N, H) for sl in ("small", "all") for k in ("up30", "up100", "mean", "updn") for N in (10, 30) for H in (7, 14, 28)]
    T = {}; C = {}
    for c in CE: z = base(f"{c[0]}_{c[1]}", c[2], c[3]); t = (z + MK.mul(z.sum(axis=1), axis=0)) / 2; C[c] = pnl(P, t); T[c] = t.astype(np.float32)
    C = pd.DataFrame(C); Y = pd.DataFrame(0., P.idx, P.cols)
    for y in range(2022, 2027):
        past = C["2021-07-20":f"{y - 1}-12-30"]; pk = (past.mean() / past.std()).nlargest(10).index
        a, b = (P.idx.searchsorted(pd.Timestamp(f"{q}-01-01", tz="UTC")) - 1 for q in (y, y + 1)); q = slice(a, b if y < 2026 else None); Y.iloc[q] = (sum(T[k] for k in pk) / 10).iloc[q].to_numpy()
    save("picker", Y, M / "returns_ml_picker_chooser_gross1.csv")

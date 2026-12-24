"""Raw targets of Winner Picker (all 48 cells and the January choice) and Miner All, with their panels. b0_build.py picker|miner"""
from held import *
if sys.argv[1] == "picker":
    sys.path.insert(0, str(RR / "round19/flowbook")); import core
    P = core.Panel(); M = RR / "round19/ml_crypto"; O = pd.read_parquet(M / "data/pick.parquet"); O["small_updn"], O["all_updn"] = O.small_up30 - O.small_dn30, O.all_up30 - O.all_dn30
    U = P.uni(100).astype(float); MK = -U.div(U.sum(axis=1), axis=0).fillna(0).to_numpy(); n = P.net.to_numpy(); sh = lambda W: np.vstack([np.zeros(W.shape[1]), W[:-1]])
    def a_(k, N):
        x = np.full((len(P.idx), len(P.cols)), np.nan); x[O.d.to_numpy().astype(int), O.s.to_numpy().astype(int)] = O[k].to_numpy(); a = (pd.DataFrame(x).rank(axis=1, ascending=False) <= N).astype(float); return a.div(a.sum(axis=1).clip(lower=1), axis=0).to_numpy(np.float32)
    A = {(sl, k, N): a_(f"{sl}_{k}", N) for sl in ("small", "all") for k in ("up30", "up100", "mean", "updn") for N in (10, 30)}; print(len(A), "raw lists", {k: round(float(v.sum(1)[-900:].mean()), 2) for k, v in list(A.items())[:3]})
    C = {}
    for c, a in A.items():
        for H in (7, 14, 28): z = pd.DataFrame(a).rolling(H, min_periods=1).mean().to_numpy(); t = (z + MK * z.sum(1, keepdims=True)) / 2; C[(*c, H)] = pd.Series(core.pnl(P, pd.DataFrame(t, P.idx, P.cols)).to_numpy(), P.idx)
    C = pd.DataFrame(C); raw = {f"c{H}": np.zeros(MK.shape, np.float32) for H in (7, 14, 28)}; av = sum(A.values()) / len(A)
    for y in range(2022, 2027):
        past = C["2021-07-20":f"{y - 1}-12-30"]; pk = (past.mean() / past.std()).nlargest(10).index; print(y, [tuple(p) for p in pk])
        i, j = (P.idx.searchsorted(pd.Timestamp(f"{q}-01-01", tz="UTC")) - 1 for q in (y, y + 1)); q = slice(i, j if y < 2026 else None)
        for p in pk: raw[f"c{p[3]}"][q] += A[tuple(p)[:3]][q] / 10
    np.savez(ME / "data/picker.npz", av=av, mk=MK.astype(np.float32), **raw)
else:
    import os
    Q = RR / "round20/review_alpha_miner"; os.chdir(Q); src = (Q / "c4_account.py").read_text().split('if __name__ == "__main__"')[0]; sys.argv = ["c4", "lab_drop", "all"]; ns = {"__name__": "c4"}; exec(compile(src, "c4", "exec"), ns)
    Pm = (ns["M"] / ns["past"][:, None]).astype(np.float32); net = ns["R0"] - ns["fpay"]
    np.savez(ME / "data/miner.npz", P=Pm, ret=ns["R0"].astype(np.float32), net=net.astype(np.float32), alive=np.isfinite(ns["op"]), days=ns["idx"].to_numpy(), cols=np.array(ns["cols"]), side0=ns["side"], side=sides(ns["cols"])); print(Pm.shape, ns["idx"][-1], "gross", np.abs(Pm).sum(1)[-900:].mean())

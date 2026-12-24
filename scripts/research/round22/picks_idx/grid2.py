"""Second grid: every liquid stock may be picked, scores of the live books and the learned scores in every mix, filters and gates. The version is chosen each January on finished results of earlier years."""
from chain import *
import itertools
M = load(); nz = np.nan_to_num
for tag, f in (("", "ml2"), ("L", "ml2_lite")):
    m = pd.read_parquet(D / f"{f}.parquet")
    for k in ("rank", "ret", "top", "up"): M[k + tag] = pr(dense(m, k))
B = {"n": ["n"], "v": ["v"], "n+v": ["n", "v"], "c": ["c"], "n+v+c": ["n", "v", "c"], "rank": ["rank"], "ret": ["ret"], "top": ["top"], "up": ["up"], "4ml": ["rank", "ret", "top", "up"], "4lite": ["rankL", "retL", "topL", "upL"], "retL": ["retL"], "topL": ["topL"], "n+ret": ["n", "ret"], "n+v+ret": ["n", "v", "ret"], "n+v+top": ["n", "v", "top"], "n+v+up": ["n", "v", "up"], "n+v+4ml": ["n", "n", "v", "v", "rank", "ret", "top", "up"], "n+v+4lite": ["n", "n", "v", "v", "rankL", "retL", "topL", "upL"], "n+v+ret+up": ["n", "v", "ret", "up"], "ret+up": ["ret", "up"], "v+ret": ["v", "ret"], "v+retL": ["v", "retL"], "n+retL": ["n", "retL"], "ret+rank": ["ret", "rank"]}
def sc(ks): s = sum((nz(M[k]) if k == "v" else M[k]) for k in ks) / len(ks); return np.where((np.isfinite(M["n"]) | ("n" not in ks)) & np.isfinite(s) & (M["v"] > 0 if ks == ["v"] else True), s, np.nan)
SC = {k: sc(v) for k, v in B.items()}; VETO = ("none", "ban", "badrep", "both"); VAL = (1e9, 5e9); GATE = ("none", "b30", "b40", "b50", "bull", "notbear"); POOL = ("all", "list")
V2 = list(itertools.product(B, POOL, VETO, VAL, GATE))
def gate2(g): return gate(M, g) if g != "notbear" else M["regime"] >= 0
def mask2(v): _, pool, ve, val, g = v; m = M["liq"] & (nz(M["v20"]) >= val); m = m & {"all": True, "list": M["listed"], "nolist": ~M["listed"]}[pool] & ~(M["ban"] if ve == "ban" else M["badrep"] if ve == "badrep" else M["bad"] if ve == "both" else np.zeros_like(m)); return m & gate2(g)[:, None]
if __name__ == "__main__":
    out = np.full((len(V2), 3, T - T0), np.nan, "float32"); print("versions", len(V2), flush=True)
    for q in range(0, len(V2), len(GATE)):                                                        # the gate only blanks days, so six versions share one search
        v = V2[q]; o = top(SC[v[0]], mask2((*v[:4], "none"))); R = [res(o, M[f"f{h}"]) for h in HS]
        for g in range(len(GATE)):
            k = gate2(V2[q + g][4])
            for a in range(3): out[q + g, a] = np.where(k, R[a], np.nan)
    np.save(D / "grid2.npy", out); k = YR >= Y0; r = pd.DataFrame(V2, columns=["score", "pool", "veto", "val", "gate"])
    for a, h in enumerate(HS): r[f"m{h}"] = 100 * np.nanmean(out[:, a][:, k], 1)
    mm, u = monthly(out[:, 2]); mm = mm[:, u >= Y0 * 12]; r["t20"] = mm.mean(1) / mm.std(1) * mm.shape[1] ** .5; r["days"] = np.isfinite(out[:, 2][:, k]).sum(1); r.to_parquet(D / "grid2_table.parquet"); pd.set_option("display.width", 200)
    print("main effects, mean of all versions with that setting, 2013-2026 (hindsight, not a claim)")
    for c in ("score", "pool", "veto", "val", "gate"): print(r.groupby(c)[["m5", "m10", "m20", "t20"]].mean().round(2).sort_values("t20", ascending=False).T.to_string())

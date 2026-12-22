"""Every score blend x book shape, 2010-2026. python grid.py <tag> <cost multiple> <lag>. Daily returns go to data/grid_<tag>.parquet."""
from bk import *
from model import px
import time, itertools
def scores(p, L):
    W = lambda n: pct(wide(p, L, np.load(D / f"pred_{n}.npy"))); av = lambda *k: sum(k) / len(k)
    rank = av(*(W(f"lgb_r{h}") for h in (20, 60, 120))); exc = av(*(W(f"lgb_x{h}") for h in (20, 60, 120))); trend = av(W("lgb_tr"), W("ridge_tr"), W("lgb_t60")); lin = av(W("ridge_r60"), W("ridge_x60"), W("ridge_tr")); sm = pct(wide(p, L, L.smooth))
    return dict(rank=rank, exc=exc, trend=trend, lin=lin, ranktrend=av(rank, trend), exctrend=av(exc, trend), all=av(rank, exc, trend), allsm=av(rank, exc, trend, sm), smooth=sm)
NETS = "x60 x60s x60b x60e4 x60e16 x60w8 x60m x20 x120 r20 r60 tr trm t60".split()
def scores2(p, L):
    """Second set, after the neural nets: neta = every net trained, netm = nets whose label keeps the size of a move, mega = five model kinds."""
    W = lambda n: pct(wide(p, L, np.load(D / f"pred_{n}.npy"))); av = lambda *k: sum(k) / len(k); S = scores(p, L); N = {n: W("n_" + n) for n in NETS}
    kinds = [av(W(f"{n}_r60"), W(f"{n}_x60"), W(f"{n}_tr")) for n in ("et", "lgbplain", "ridge", "lgb")]; neta = av(*N.values()); netm = av(*(N[k] for k in ("x20", "x60", "x120", "tr", "trm", "x60m")))
    return dict(neta=neta, netm=netm, netsm=.75 * netm + .25 * S["smooth"], mega=av(neta, *kinds, S["all"]), all=S["all"], allsm=S["allsm"])
if __name__ == "__main__":
    tag, k, lag = (sys.argv[1:] + ["base", "1", "1"][len(sys.argv) - 1:])[:3]; p = px(); L = pd.read_parquet(D / "long.parquet", columns=["i", "j", "smooth"]); a, b = p["idx"].searchsorted(pd.Timestamp("2010-01-01")), len(p["idx"]); G = gates(p); ex = trails(p); S = scores(p, L) if not tag.startswith("n") else scores2(p, L); t0 = time.time(); R, row = {}, []
    sty = {"week2": dict(every=5, keep=2.), "week4": dict(every=5, keep=4.), "month2.5": dict(every=21, keep=2.5), "trail": dict(exit=ex, minpct=.9)}; gt = {"always": {}, "br40": dict(gate=G["br40"]), "bearout": dict(gate=G["notbear"], gate_exit=True)}
    for (s, W), N, (y, ky), (g, kg) in itertools.product(S.items(), ((5, 10, 15, 20) if not tag.startswith('n') else (3, 5, 8, 10, 15, 20)), sty.items(), gt.items()):
        r, T, inv, tu = sim(p, W, a, b, N=N, k=float(k), lag=int(lag), full=True, **ky, **kg); R[f"{s}|{N}|{y}|{g}"] = r.astype("float32"); c, sh, d = met(r); row.append((s, N, y, g, float(k), int(lag), c, sh, d, met(r[~r.index.year.isin([2021, 2025])])[0], round(inv.mean(), 2), round(tu, 1), len(T)))
    pd.DataFrame(R).to_parquet(D / f"grid_{tag}.parquet"); o = pd.DataFrame(row, columns="score N style gate k lag cagr sharpe dd ex2125 inv turn trades".split()); o.to_csv(ME / f"out/grid_{tag}.csv", index=False); print(f"{time.time() - t0:.0f}s", len(o))
    for c in ("score", "N", "style", "gate"): print(o.groupby(c)[["cagr", "sharpe", "dd", "ex2125", "inv", "turn"]].median().round(2).to_string())
    print(o.sort_values("sharpe").tail(8).to_string(index=False))

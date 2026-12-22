"""One account: rotation + majors core + life-high tickets, each full size, total gross never above 1x."""
from rot_luck import *
import core, warnings; warnings.filterwarnings("ignore")
def sleeves(k=1.0, how="sharpe", n=20, ath_slip=1.0):
    out, gr = {}, {}
    W = bookr(picks()[how]); a, _, g = exact(W, k); out["rot"], gr["rot"] = a, pd.Series(g, M.idx)
    Dc = pd.read_parquet("data/sw_core.parquet"); _, p = rolling(Dc, 2020, k=n, how=how)
    w = pd.concat([sum(core.weights(**core.G[int(i)]) for i in b)[lambda x: x.index.year == y] / len(b) for y, b in p.items()])
    w0 = w.reindex(core.r.index).fillna(0); out["core"] = core.pnl(w0, k); gr["core"] = w0.abs().sum(axis=1).shift(1)
    Da = pd.read_parquet("data/sw_ath_perp.parquet"); ma = pd.read_pickle("data/sw_ath_perp.pkl"); _, p = rolling(Da, 2022, k=n, how=how); Q = core.Q; side0 = Q.side.copy()
    Q.side = side0 * ath_slip; xs, gs = [], []
    for y, b in p.items():
        z = [run(Q, **{q: (v.item() if hasattr(v, "item") else v) for q, v in ma.loc[int(i), "N k units kk age agemax top reg flt risk maxpos cap".split()].items()}, cost=k, slip=1e-3 * ath_slip) for i in b]
        on = Q.idx.year == y; xs.append(sum(q[0] for q in z)[on] / len(b)); gs.append(sum(q[2] for q in z)[on] / len(b))
    Q.side = side0; out["ath"], gr["ath"] = pd.concat(xs), pd.concat(gs)
    return pd.DataFrame(out).fillna(0)["2020":], pd.DataFrame(gr).fillna(0)["2020":]
def merge(R, Gg, cap=1.0, mult=1.0, fin=0.0):
    t = Gg.sum(axis=1) * mult; s = (cap / t.clip(lower=1e-9)).clip(upper=1) * mult
    x = R.sum(axis=1) * s - (s.diff().abs().fillna(0) * Gg.sum(axis=1) * .0012); lev = (t.clip(upper=cap) - 1).clip(lower=0)
    return x - lev * fin / 365, t.clip(upper=cap)
if __name__ == "__main__":
    for k in (1.0, 2.0):
        R, Gg = sleeves(k); R.to_pickle(f"data/sl_R{int(k)}.pkl"); Gg.to_pickle(f"data/sl_G{int(k)}.pkl"); print(f"--- costs x{k}")
        for s in R: line(s, R[s]); print("    gross", round(Gg[s].mean(), 2))
        for cols in (["rot", "core"], ["rot", "ath"], ["core", "ath"], ["rot", "core", "ath"]):
            x, t = merge(R[cols], Gg[cols]); line("+".join(cols), x); print("    gross", round(t.mean(), 2), "at cap", round((t > .999).mean(), 2))
        if k == 1: print(R.resample("ME").sum().corr().round(2).to_string())
    R, Gg = sleeves(1.0, ath_slip=5.0); line("tickets at 5x costs", R["ath"])

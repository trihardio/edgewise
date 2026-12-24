"""Forced-Side Book: yearly choice from the past, the plain average of all versions, luck checks, doubled costs, positions held as sold."""
from g3 import *
import itertools
A0 = pd.Timestamp("2023-11-01"); m = P.idx >= A0; ix = P.idx[m]
def rep(y, name):
    y = pd.Series(y, ix) if not isinstance(y, pd.Series) else y; s = st(y); w = (1 + y).resample("W").prod() - 1; q = (1 + y).resample("ME").prod() - 1
    yr = {int(k): round(float(((1 + g).prod() - 1) * 100), 1) for k, g in y.groupby(y.index.year)}; b = max(yr, key=yr.get); nb = y[y.index.year != b]
    print(f"{name:34s} {s['cagr']:6.1f}% Sh {s['sh']:5.2f} dd {s['dd']:4.1f} | green d {100*(y>0).mean():.0f} w {100*(w>0).mean():.0f} m {100*(q>0).mean():.0f} worst day {100*y.min():.1f}% | without best year Sh {st(nb)['sh']:.2f} | {yr}"); return s
def grid():
    for n, k, H, how, u in itertools.product((7, 14, 21, 30, 45), ("oi", "share", "daysgn", "vol", "zsum"), (3, 7, 14, 28), ("fifth", "rank"), UU): yield f"{k}{n}|{u}|{how}|{H}"
if __name__ == "__main__":
    R, R2 = {}, {}; tot = None; cnt = 0
    for key in grid():
        f, u, how, H = key.split("|"); W = sleeves(F[f], UU[u], int(H), how); n1, g, tn = book(P, W); R[key] = n1[m]; R2[key] = (2 * n1 - g)[m]; tot = W if tot is None else tot + W; cnt += 1
    R, R2 = pd.DataFrame(R, ix), pd.DataFrame(R2, ix); R.astype("float32").to_parquet(D / "grid_forced.parquet"); print("versions", cnt, "share positive", round(float((R.mean() > 0).mean()), 3), "median Sharpe", round(float(R.apply(lambda c: st(c)["sh"]).median()), 2))
    Wm = tot / cnt; n1, g, tn = book(P, Wm); gr = np.abs(Wm).sum(1)[m].mean(); np.save(D / "W_avg.npy", Wm.astype("float32"))
    print("average book gross", round(float(gr), 2), "turnover a day", round(float(tn[m].mean()), 3)); rep(n1[m], "average of all versions, own gross"); W1 = Wm / np.maximum(np.abs(Wm).sum(1, keepdims=True), .2); n1, g, _ = book(P, W1); rep(n1[m], "average, gross 1"); rep((2 * n1 - g)[m], "average, gross 1, 2x costs")
    for top in (1, 10, 50):
        c, c2 = [], []
        for y in (2024, 2025, 2026):
            pick = R[R.index.year < y].apply(lambda v: st(v)["sh"] if len(v) > 50 else v.mean()).nlargest(top).index; c.append(R[R.index.year == y][pick].mean(axis=1)); c2.append(R2[R2.index.year == y][pick].mean(axis=1))
            if top == 1: print(y, "pick", pick[0])
        rep(pd.concat(c), f"yearly choice, best {top}"); rep(pd.concat(c2), f"  the same at 2x costs")

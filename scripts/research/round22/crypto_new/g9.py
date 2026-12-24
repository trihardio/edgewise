"""Is it only 'returns on busy days count more'? Signed volume, signed range, taker flow against forced volume; then the longer history of the best cousin."""
from g2 import *
def cum(x, n): return x.rolling(n, min_periods=n // 2 + 1).sum()
def cousins(P):
    C, Q, H_ = (pd.DataFrame(v, P.idx, P.cols) for v in (P.c, P.qv, P.h)); r = C.pct_change(fill_method=None); sg = np.sign(r); q30 = Q.rolling(30, min_periods=10).mean().shift(1); out = {}
    for n in (7, 14, 30):
        out[f"signed_vol{n}"] = cum(sg * (Q / q30).clip(upper=20), n).shift(1).to_numpy(); out[f"signed_vol2_{n}"] = cum(sg * ((Q / q30).clip(upper=20) - 1).clip(lower=0), n).shift(1).to_numpy(); out[f"ret_x_vol{n}"] = cum(r.clip(-.5, .5) * (Q / q30).clip(upper=20), n).shift(1).to_numpy(); out[f"sign{n}"] = cum(sg, n).shift(1).to_numpy()
    return out
if __name__ == "__main__":
    K = cousins(P); n = 14; o = O.rolling(n, min_periods=1).mean().where(lambda v: v > 1e4); T = -P.fact(cum(L - S, n) / o); Um = {"100": U & ~np.isnan(T)}
    sweep(P, "cousins_of_forced_side", K, Um, Hs=(7, 14), a=a)
    line(P, sleeves(resid(T, [K["signed_vol14"], K["signed_vol2_14"], K["ret_x_vol14"], mom[7], mom[14], mom[30], fund, vol]), U, 14), "forced side less cousins and momentum", a)
    Q = Pan("2020-06-01"); KK = cousins(Q); V = {"100": Q.uni(100)}
    for k in ("signed_vol14", "signed_vol2_14", "ret_x_vol14", "signed_vol30"): line(Q, sleeves(KK[k], V["100"], 14), k + " since 2020", "2020-08-01")

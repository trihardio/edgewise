"""Gate Crowd Book: every mix of the four Gate facts, chosen each January from the past only; luck checks; positions held as sold."""
import itertools
from g2 import *
from f1 import rep
from m1 import LU, SU, T, OI, lv, sig
m = P.idx >= pd.Timestamp("2023-11-01"); ix = P.idx[m]
def facts(U):
    return {"forced": sum(np.nan_to_num(z(sig(n), U)) for n in (7, 14, 30)) / 3, "per_head": np.nan_to_num(z(P.fact(np.log(OI / T).rolling(5, min_periods=1).mean()), U)), "oi_vol": np.nan_to_num(z(P.fact(np.log(OI).rolling(5, min_periods=1).mean()) - lv, U)), "fade_crowd": -np.nan_to_num(z(P.fact(np.log((LU / SU).where((LU > 10) & (SU > 10))).rolling(5, min_periods=1).mean()), U))}
if __name__ == "__main__":
    R, R2, tot, cnt = {}, {}, 0, 0; UU = {"100": P.uni(100), "50": P.uni(50), "150nm": P.uni(150, memes=False)}; s14 = sig(14)
    for un, u in UU.items():
        X = facts(u); ok = u & ~np.isnan(s14)
        for k in range(1, 5):
            for ks in itertools.combinations(X, k):
                F = np.where(ok, sum(X[q] for q in ks), np.nan)
                for how in ("fifth", "rank"):
                    for H in (7, 14, 28):
                        W = sleeves(F, u, H, how); n1, g, tn = book(P, W); key = f"{'+'.join(ks)}|{un}|{how}|{H}"; R[key] = n1[m]; R2[key] = (2 * n1 - g)[m]; tot = tot + W; cnt += 1
    R, R2 = pd.DataFrame(R, ix), pd.DataFrame(R2, ix); R.astype("float32").to_parquet(D / "grid_gate.parquet"); R2.astype("float32").to_parquet(D / "grid_gate2.parquet"); S = R.apply(lambda c: st(c)["sh"]); print("versions", cnt, "positive", round(float((R.mean() > 0).mean()), 3), "median Sharpe", round(float(S.median()), 2)); log([["gate_crowd_grid", k, round(st(R[k])["cagr"], 1), round(v, 2), "", "", ""] for k, v in S.items()])
    W1 = tot / cnt; W1 = W1 / np.maximum(np.abs(W1).sum(1, keepdims=True), .2); n1, g, _ = book(P, W1); rep(pd.Series(n1[m], ix), "average of all versions, gross 1"); rep(pd.Series((2 * n1 - g)[m], ix), "  2x costs")
    for top in (1, 10, 30):
        c, c2 = [], []
        for y in (2024, 2025, 2026):
            pick = R[R.index.year < y].apply(lambda v: st(v)["sh"] if len(v) > 50 else v.mean()).nlargest(top).index; c.append(R[R.index.year == y][pick].mean(axis=1)); c2.append(R2[R2.index.year == y][pick].mean(axis=1)); print(y, list(pick[:3])) if top == 10 else 0
        r = pd.concat(c); rep(r, f"yearly choice, best {top}"); rep(pd.concat(c2), "  2x costs")
        if top == 10: r.rename("ret").rename_axis("date").to_csv(D / "tmp_gate_roll10.csv")

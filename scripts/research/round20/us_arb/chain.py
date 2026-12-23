"""Snapback Shield: yearly walk-forward choice over the whole family, with the long-only and the hedged branch apart. args: cost multiple, extra delay. -> data/fam_<tag>.pkl"""
from tilt import *
import sys
GT = {"mean": gm, "cr50": G["cr50"], "spy200": G["spy200"], "avg50": G["avg50"], "vol20": G["vol20"]}
f3b = {"ens": ens, "mix": np.where(elig, p["mix"], np.nan), "frm": np.where(elig, p["fm"] * .5, np.nan)}
def family(mult=1.0, delay=1, C=None, Rx=R, perm=None, F=("ens", "mix", "frm"), KS=(10, 20), kaps=(0, .005, .01, .02), gates=("mean", "cr50"), keepW=None, tg=(0, .10, .15, .20), hed=("0", "h"), Bx=None):
    C = p["C"].astype("f8") if C is None else C; out = {}; hs = ["SPY", "TLT", "CR"]; Bx = Bf if Bx is None else Bx
    for f in F:
        s = f3b[f] if perm is None else np.where(elig, f3b[f][:, perm], np.nan)
        for K in KS:
            for kap in kaps:
                for g in (gates if kap else ("mean",)):
                    sig = s - np.nan_to_num(Bx - 1) * (GT[g].to_numpy()[:, None] * kap)
                    xx, w, _ = book(sig, Rx, C, K, 2, s0, delay=delay, mult=mult); xx = pd.Series(xx, ix)
                    if keepW is not None: keepW[(f, K, kap, g)] = (xx, w)
                    B = betas(w, hs, 250, 60) if "h" in hed else None
                    for h in hed:
                        for t in tg: out[(f, K, kap, g, h, t)] = sized(xx, w, hs if h == "h" else [], B, G["cr50"], t or None, 40, 1.0, fund_cost=.0025 * mult)[0]
    return pd.DataFrame(out)
def chain(A, y0=2006, how="sharpe"):
    out, pk = [], {}
    for y in range(y0, 2028):
        a = A[A.index.year < y]["2003":]; b = (a.mean() / a.std()).idxmax(); pk[y] = b; out.append(A[b][A.index.year == y])
    return pd.concat(out), pk
if __name__ == "__main__":
    mult, delay = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0, 1 + (int(sys.argv[2]) if len(sys.argv) > 2 else 0); tag = f"c{mult:g}_d{delay}"
    A = family(mult, delay); pd.to_pickle(A.astype("f4"), D / f"fam_{tag}.pkl"); print(tag, A.shape[1], "versions")
    h = A.columns.get_level_values(4); t = A.columns.get_level_values(5)
    for nm, m in (("long only", h == "0"), ("long only, sized", (h == "0") & (t > 0)), ("hedged", (h == "h")), ("hedged, sized", (h == "h") & (t > 0)), ("everything", h != "")):
        s, pk = chain(A.loc[:, m]); show("chain " + nm, s); print("   ", yrs(s)); print("    picks", {y: v for y, v in pk.items() if y in (2006, 2010, 2015, 2020, 2027)})
        show("  all averaged", A.loc[:, m].mean(axis=1))

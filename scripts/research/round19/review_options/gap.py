"""Trade-by-trade comparison with the lab's engine (read only), account-size test, print fills plus a spread on top."""
import os, sys; sys.dont_write_bytecode = True
from run import *
sys.path.insert(0, str(R.parent / "options")); here = os.getcwd(); os.chdir(R.parent / "options")
import teng, final
NM = {"STR": "STD", "SG": "STG25", "PS": "-PS30/10", "IC": "IC30/10", "IB": "IB50/10"}; rows = []
for c in O:
    C = teng.coin(c); pos = {t.normalize(): i for i, t in enumerate(C.ix)}
    for r in O[c].itertuples():
        i = pos.get(r.fri)
        if i is None or r.exp > pd.Timestamp("2026-12-19", tz="UTC"): continue
        a = teng.tpath(c, i, r.d, final.STR[NM[r.k]], info=True)
        if a is None: continue
        p, z = a; m = sum(sd * (pay - pr) for cp, K, sd, s, pr, hs, fee, dv, pay, ad in r.legs)
        rows.append((c, r.k, r.T, r.fri.year, m, m - sum(l[5] + l[6] + l[7] for l in r.legs), p.sum(), sum(l[5] for l in r.legs), z["cost"] - sum(l[6] for l in r.legs), np.mean([abs(l[1] / k - 1) for l, k in zip(r.legs, z["K"])])))
os.chdir(here); g = pd.DataFrame(rows, columns="c k T yr gross net lab hs labhs dK".split()); g.to_parquet(R / "data/gap.parquet")
print("trades", len(g), "corr net", round(g.net.corr(g.lab), 4)); b = g.groupby(["k", "T"])[["gross", "net", "lab", "hs", "labhs"]].mean() * 1e4; print("bp of notional\n", b.round(1).to_string()); print((g.groupby("yr")[["net", "lab", "hs", "labhs"]].mean() * 1e4).round(1).to_string())

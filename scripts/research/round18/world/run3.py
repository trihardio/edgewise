"""Family I (volatility-jump cut) and the control tests for the best design books."""
import sys
import numpy as np, pandas as pd
import data as D, lib as L

d = L.Data("design")
RP3 = L.rp(d, {k: v for k, v in L.BLOCKS.items() if k != "FX"})
five = ["SPY", "EFA", "IEF", "GLD", "VNQ"]


def book_c(sig):
    return L.hold(L.scale(d, L.hold(RP3 * (.5 + .5 * sig), "M").fillna(0)), "M").fillna(0)


def book_e(up):
    return L.hold(L.scale(d, L.hold(L.rp(d, {"X": five}) * up, "M").fillna(0)), "M").fillna(0)


sC = L.tsmom(d, list(RP3.columns), [63, 126, 252]).fillna(0)
uE = (d.adj[five] > d.adj[five].rolling(210).mean()).astype(float)
W = {"C tilt": book_c(sC), "E rotation": book_e(uE)}
Y = {k: L.pnl(d, w) for k, w in W.items()}
vix, v3 = d.adj["^VIX"], d.adj["^VIX3M"]
cut = {"VIX +20% day, 10 days": (vix.pct_change() >= .20).rolling(10).max().fillna(0),
       "VIX above VIX3M": (vix > v3).astype(float).where(v3.notna(), 0),
       }
rows = []
rng = np.random.default_rng(3)
for bn, w in W.items():
    b = L.stat(Y[bn])
    for cn, c in cut.items():
        y = L.pnl(d, w.mul(1 - .5 * c, axis=0)); s = L.stat(y); o, e = L.halves(y)
        c0 = c[L.START:].to_numpy(); sr, dd = [], []
        for _ in range(100):
            z = pd.Series(np.roll(c0, rng.integers(60, len(c0) - 60)), c[L.START:].index).reindex(d.days).fillna(0)
            q = L.stat(L.pnl(d, w.mul(1 - .5 * z, axis=0))); sr.append(q["sr"]); dd.append(q["dd"])
        rows.append(dict(name=f"I {bn} | {cn}", sr_odd=o, sr_even=e, **s, sr2x=L.stat(L.pnl(d, w.mul(1 - .5 * c, axis=0), 2))["sr"],
                         base_sr=b["sr"], base_dd=b["dd"], base_yr=b["yr"], days_cut=c[L.START:].mean(), rnd_sr=np.mean(sr), rnd_sr95=np.percentile(sr, 95), rnd_dd=np.mean(dd)))
ens = (Y["C tilt"] + Y["E rotation"]) / 2
o, e = L.halves(ens)
rows.append(dict(name="J half C, half E", sr_odd=o, sr_even=e, **L.stat(ens), sr2x=L.stat((L.pnl(d, W["C tilt"], 2) + L.pnl(d, W["E rotation"], 2)) / 2)["sr"]))
t = pd.DataFrame(rows); t.to_csv(L.HERE / "versions_ij.csv", index=False)
print(t.round(2).T.to_string())

# control: the same trend signal at the wrong time (circular shift), same risk weights, same turnover
def shifted(sig):
    a = sig[L.START:].to_numpy(); k = rng.integers(252, len(a) - 252)
    return pd.DataFrame(np.roll(a, k, axis=0), sig[L.START:].index, sig.columns).reindex(d.days).fillna(0)
for nm, f, s in (("C tilt", book_c, sC), ("E rotation", book_e, uE)):
    r = [L.stat(L.pnl(d, f(shifted(s))))["sr"] for _ in range(40)]
    print(nm, "real", round(L.stat(Y[nm])["sr"], 2), "shifted signal mean", round(np.mean(r), 2), "95th", round(np.percentile(r, 95), 2))

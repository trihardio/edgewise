"""Finalist A: Flow Book opens no new tranche on the 7 days after a LIQ event; older tranches roll off as usual. guard.py design | sealed"""
import sys
import numpy as np
import pandas as pd
import audit_path  # noqa: F401
import events as V, panel as PN
import audit_book as A
H = V.H; mode = sys.argv[1]; START = {"design": "2020-09-01", "sealed": "2024-01-01"}[mode]; END = "2026-11-30"
outf = H / f"out/guard_{mode}.txt"
if mode == "sealed": assert (H / "FREEZE.md").exists() and not outf.exists(), "after the freeze, once"
M = V.Mkt(mode); ev = V.market(M)["LIQ"]; B, W = PN.book(mode)
off = pd.Series(False, W.index)
for i in W.index.searchsorted(M.idx[ev] + pd.Timedelta(hours=1)): off.iloc[i:i + 7] = True
T1 = {t: B.weights(A.FS, t, 1) for t in (40, 80)}


def block(o):
    return sum(T1[t].mul(~o, axis=0).rolling(h, min_periods=1).mean() for t, h in A.CELLS) / len(A.CELLS)


def st(W_, k=1.0):
    x = B.pnl(W_, k)[START:END]; eq = (1 + x).cumprod()
    return x.mean() / x.std() * 365 ** .5, x.mean() * 36500, -(eq / eq.cummax() - 1).min() * 100, x


L = [f"{mode} {START} on, LIQ events {int((M.idx[ev] >= pd.Timestamp(START, tz='UTC')).sum())}, days without a new tranche {off[START:END].mean()*100:.1f}%"]
for nm, o in (("base", pd.Series(False, W.index)), ("guard", off)):
    w = block(o); s, s2 = st(w), st(w, 2.0); x = s[3]
    L.append(f"{nm:6} sr {s[0]:.2f} yr {s[1]:+.1f}% dd {s[2]:.1f}% | 2x cost sr {s2[0]:.2f} yr {s2[1]:+.1f}% | without best 10 days {x.drop(x.nlargest(10).index).mean()*36500:+.1f}% | " + " ".join(f"{y}:{v*100:+.1f}" for y, v in x.groupby(x.index.year).sum().items()))
rng = np.random.default_rng(31); a0 = W.index.searchsorted(pd.Timestamp(START, tz="UTC")); v = off.to_numpy()[a0:]; R = []
for k in rng.integers(7, len(v) - 7, 200):
    z = off.copy(); z.iloc[a0:] = np.roll(v, k); s = st(block(z)); R.append((s[0], s[2]))
R = np.array(R); g = st(block(off))
L.append(f"random guards with the same days off (200 shifts): sr mean {R[:,0].mean():.2f} p95 {np.percentile(R[:,0],95):.2f}, guard at percentile {(R[:,0] <= g[0]).mean()*100:.0f}; dd p5 {np.percentile(R[:,1],5):.1f}%")
outf.write_text("\n".join(L) + "\n"); print("\n".join(L))

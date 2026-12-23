"""Is the 'coins move as one' gate on the options book luck? The gate signal is slid in time 500 times. Also: other windows, single facts, 2x costs."""
from olib import *
import os
BUY = [("STD", 7), ("STD", 14), ("STD", 21), ("STD", 28), ("STD", 42), ("STG25", 14), ("STG25", 28)]; SELL = [("-PS30/10", 7), ("-PS30/10", 14), ("-PS30/10", 28), ("IC30/10", 7), ("IC30/10", 14), ("IB50/10", 7)]
f = DD / "op4.pkl"
if not f.exists():
    U = {}
    for cm in (1., 2.):
        for c in ("BTC", "ETH"):
            Dx = SG[c]; fr = np.where(Dx.index.dayofweek == 4)[0]
            for side, L in (("buy", BUY), ("sell", SELL)):
                u = np.zeros((len(fr), len(Dx)), np.float32)
                for s, T in L:
                    for j, i in enumerate(fr): u[j] += S.series(c, [i], T, STR[s], False, "T", hm=cm, fm=cm)[0].to_numpy() / len(L) / 2
                U[cm, c, side] = u
            U[c] = (fr, Dx.index.tz_localize(None).normalize(), DV(Dx).to_numpy())
    pd.to_pickle(U, f)
U = pd.read_pickle(f); up = lambda p: np.nan_to_num(np.clip(2 * (.75 - p), 0, 1)); dn = lambda p: np.nan_to_num(np.clip(2 * (p - .25), 0, 1))
def book(sig, cm=1., mode="agree", parts=False):
    o = 0; pr = {}
    for c in ("BTC", "ETH"):
        fr, ix, dv = U[c]; a = dv[fr]; g = sig.reindex(ix).to_numpy()[fr] if sig is not None else None
        wb, ws = up(a), dn(a)
        if g is not None: gb, gs = np.where(np.isfinite(g), np.clip(2 * (.75 - g), 0, 1), 1), np.where(np.isfinite(g), np.clip(2 * (g - .25), 0, 1), 1); wb, ws = (np.minimum(wb, gb), np.minimum(ws, gs)) if mode == "agree" else (wb * gb, ws * gs)
        o = o + pd.Series(wb @ U[cm, c, "buy"] + ws @ U[cm, c, "sell"], ix)
    return o["2021":"2026-12-21"]
def state(fs, w=730): return sum(F[x].rolling(w, min_periods=180).rank(pct=True).shift(1) for x in fs) / len(fs)
if __name__ == "__main__":
    ONE = state(["corr30", "corrz", "corr90"]); b0 = book(None); log("opt_gate", "round 19 book, no gate", b0); b1 = book(ONE); log("opt_gate", "gate agree", b1); log("opt_gate", "gate product", book(ONE, mode="mul")); log("opt_gate", "no gate 2x cost", book(None, 2.)); log("opt_gate", "gate agree 2x cost", book(ONE, 2.))
    for w in (365, 1500): log("opt_gate", f"gate window {w}", book(state(["corr30", "corrz", "corr90"], w)))
    for x in ("corr30", "corrz", "corr90"): log("opt_gate", f"gate {x} only", book(state([x])))
    log("opt_gate", "gate reversed (wrong side)", book(1 - ONE)); s0, s1 = stat(b0)["sr"], stat(b1)["sr"]; rng = np.random.default_rng(1); v = ONE.dropna(); z = []
    for _ in range(500): k = rng.integers(60, len(v) - 60); z.append(stat(book(pd.Series(np.roll(v.to_numpy(), k), v.index)))["sr"])
    z = np.array(z); print(f"slid gate: median Sharpe {np.median(z):.2f}, 90th {np.quantile(z, .9):.2f}, 95th {np.quantile(z, .95):.2f}; real {s1:.2f}; share at or above real {np.mean(z >= s1):.3f}; no gate {s0:.2f}; exposure ratio vol {b1.std() / b0.std():.2f}, corr with ungated {b0.corr(b1):.2f}")

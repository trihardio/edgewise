"""The one sealed read of FREEZE.md. Refuses to run twice."""
import json, sys
import numpy as np, pandas as pd
import data as D, lib as L
from fomc import fomc

out = L.HERE / "out/sealed.txt"
assert not out.exists(), "already read once"
A, Z = "2018-01-01", "2026-11-30"
d = L.Data("sealed")
B3 = {k: v for k, v in L.BLOCKS.items() if k != "FX"}
log = []
def say(*a):
    print(*a); log.append(" ".join(str(x) for x in a))


def book(sig, target=.10, cap=4.0):
    return L.hold(L.scale(d, L.hold(L.rp(d, B3) * (.5 + .5 * sig), "M").fillna(0), target, cap), "M").fillna(0)


def line(nm, y, y2=None):
    y = y[:Z]; s = L.stat(y); yr = y.groupby(y.index.year).sum() * 100
    say(f"{nm:34} sr{s['sr']:6.2f} yr{s['yr']:6.1f}% vol{s['vol']:5.1f}% dd{s['dd']:5.1f}% t{s['t']:5.2f} 2x{L.stat(y2[:Z])['sr'] if y2 is not None else float('nan'):6.2f} "
        f"no10 {L.stat(y.drop(y.nlargest(10).index))['sr']:5.2f} | " + " ".join(f"{str(k)[2:]}:{v:+.1f}" for k, v in yr.items()))
    return y


P = lambda W, k=1, **q: L.pnl(d, W, k, start=A, **q)
cols = list(L.rp(d, B3).columns)
s = L.tsmom(d, cols, [63, 126, 252]).fillna(0)
W = book(s)
ev = pd.read_csv(L.HERE.parents[3] / "data/results/research/crypto_round13/events.csv")
F = fomc([2018, 2019]).union(pd.DatetimeIndex(pd.to_datetime(ev[ev.kind.str.upper() == "FOMC"].date).unique()))
fd = pd.Series(d.days.isin(F).astype(float), d.days)[A:]
say("FOMC days", int(fd[:Z].sum()))
fg = fd * d.x["SPY"][A:]
save = {}
save["F1"] = line("F1 World Trend Tilt", P(W), P(W, 2))
save["F2"] = line("F2 F1 + FOMC day SPY", P(W) + fg - fd * 2 * L.COST, P(W, 2) + fg - fd * 4 * L.COST)
line("FOMC day SPY alone", fg - fd * 2 * L.COST, fg - fd * 4 * L.COST)
say("SPY on FOMC days, bps", round(1e4 * fg[fd > 0].mean(), 1), "other days", round(1e4 * d.x['SPY'][A:][fd == 0].mean(), 1))
RB = L.hold(L.scale(d, L.hold(L.rp(d, B3), "M").fillna(0)), "M").fillna(0)
save["B"] = line("B no signal", P(RB), P(RB, 2)); line("F1 - B", P(W) - P(RB))
allc = L.rp(d); LS = L.hold(L.scale(d, L.hold(allc * L.tsmom(d, list(allc.columns), [63, 126, 252]).fillna(0), "M").fillna(0)), "M").fillna(0)
save["LS"] = line("A trend 3-6-12 long-short", P(LS), P(LS, 2))
for b, names in B3.items():
    line(f"F1 leg {b}", P(W[[c for c in names]]))
W15 = book(s, .15, 6.0); line("F1 at 15%", P(W15), P(W15, 2))
Wc = book(s, .15, 2.0); line("F1 at 15%, gross cap 2x", P(Wc), P(Wc, 2))
for nm, w in (("10%", W), ("15%", W15), ("15% cap 2x", Wc)):
    g = w.abs().sum(axis=1)[A:Z]; fin = ((g - 1).clip(lower=0) * L.SPREAD).mean() * 100
    say(f"gross at {nm}: mean {g.mean():.2f} max {g.max():.2f}; spread cost {fin:.2f}%/yr; T-bill on the borrowed part {((g - 1).clip(lower=0) * d.rf[A:Z] * 252).mean() * 100:.2f}%/yr")
say("T-bill mean %/yr", round(d.rf[A:Z].mean() * 25200, 2))
vix, v3 = d.adj["^VIX"], d.adj["^VIX3M"]
for nm, c in (("VIX +20%, 10 days", (vix.pct_change() >= .2).rolling(10).max().fillna(0)), ("VIX above VIX3M", (vix > v3).astype(float))):
    line(f"F1 cut half: {nm}", P(W.mul(1 - .5 * c, axis=0)), P(W.mul(1 - .5 * c, axis=0), 2))
ad = d.op * d.adj / d.cl
on = (ad["SPY"] / d.adj["SPY"].shift(1) - 1 - d.rf)[A:]
line("overnight SPY gross", on); line("overnight SPY net", on - 2 * L.COST)
line("intraday SPY gross", (d.adj["SPY"] / ad["SPY"] - 1)[A:])
p = d.days.to_period("M"); pos = pd.Series(range(len(d.days)), d.days)
tom = ((pos.groupby(p).cumcount() < 3) | pd.Series(np.r_[p[1:] != p[:-1], False], d.days)).astype(float)
xs = d.x["SPY"][A:]
say("turn of month SPY bps/day in", round(1e4 * xs[tom[A:] > 0].mean(), 1), "out", round(1e4 * xs[tom[A:] == 0].mean(), 1))
line("turn of month SPY net", tom[A:] * xs - tom.diff().abs()[A:] * L.COST)
rng = np.random.default_rng(5); a = s[A:Z].to_numpy(); r = []
for _ in range(200):
    z = s.copy(); z.loc[A:Z] = np.roll(a, rng.integers(252, len(a) - 252), axis=0)
    r.append(L.stat(P(book(z))[:Z])["sr"])
say("shifted signal: mean", round(np.mean(r), 2), "95th", round(np.percentile(r, 95), 2))
# buy and hold references
line("SPY held", d.x["SPY"][A:]); line("60/40 SPY IEF", (.6 * d.x["SPY"] + .4 * d.x["IEF"])[A:])
pd.DataFrame(save).to_csv(L.HERE / "out/sleeve_daily.csv")
W[A:Z].resample("ME").last().round(4).to_csv(L.HERE / "out/weights_F1.csv")
out.write_text("\n".join(log))

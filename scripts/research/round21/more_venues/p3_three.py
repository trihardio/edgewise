"""Part 3: does OKX as a third vote change the paper book (Binance + Gate)? Same members, prices and choice; the three ranks added, OKX counted where it has the coin (else the mean of the other two).
The OKX stamps are corrected (p3lib.okx); 'as stamped' shows round 20's reading. Usage: p3_three.py [late]"""
import sys
from p3lib import *
late = "late" in sys.argv; r, f, can = rl.returns(lag=2 if late else 1); days = rl.days; ix = days + pd.Timedelta(days=2 if late else 1); s1 = len(days) - 2; raw = {k: rl.Z[k] for k in rl.Z.files if k[:2] in ("B_", "G_")}
s0 = int(np.searchsorted(days, pd.Timestamp("2024-04-01"))); fx = {}
for n, fix in (("X", True), ("Y", False)): rl.Z = raw | {f"{n}_{k}": v for k, v in okx(rl.C, days, fix).items()}; fx[n] = rl.facts(n, rl.M)
rl.Z = raw; fb, fg = rl.facts("B", rl.M), rl.facts("G", rl.M); two = {k: fb[k] + fg[k] for k in fb}; x = fx["X"]
add = lambda o: {k: two[k] + np.where(np.isfinite(o[k]), o[k], two[k] / 2) for k in two}
S = {"Binance + Gate": two, "and OKX": add(x), "and OKX as stamped": add(fx["Y"]), "OKX alone": x, "OKX alone as stamped": fx["Y"], "Gate + OKX": {k: fg[k] + x[k] for k in two}, "Binance + Gate, OKX's coins": {k: np.where(np.isfinite(x[k]), two[k], np.nan) for k in two}}
N, OUT = {}, {}
for n, s in S.items():
    W, R = both({k: rl.rk(v) for k, v in s.items()}, r, f, can, s0, s1, ix, first="2025-01-01")
    for b, a in (("avg", s0), ("chain", int(np.searchsorted(ix, pd.Timestamp("2025-01-01"))))):
        z = slice(a, s1); y = pd.Series(rl.pnl(W[b], r, f, .0015)[0], ix)[z]; N[n, b] = y; d = (y - N["Binance + Gate", b]).resample("W").sum(); c = lambda t: rl.stat(y[y.index < t])["cagr"]
        print(f"{n:28s}{b:6s}", sm(y), "|2x", rl.stat(pd.Series(rl.pnl(W[b], r, f, .003)[0], ix)[z])["cagr"], "|<Oct25", c("2025-10-01"), "|tops", tops(W[b][z], r[z], f[z]), "|vs two, t", round(float(d.mean() / max(d.std(), 1e-12) * len(d) ** .5), 2), "|above 0", int((R[s0:s1].sum(0) > 0).sum()), flush=True)
    if not late: OUT |= {f"{n}|{b}": pd.Series(W[b].ravel()).astype("float32").to_numpy().reshape(W[b].shape) for b in W if n in ("Binance + Gate", "and OKX", "Gate + OKX")}
if not late: np.savez_compressed(H / "data/p3_three.npz", **OUT); pd.DataFrame({f"{a}|{b}": v for (a, b), v in N.items()}).to_parquet(H / "data/p3_three.parquet")

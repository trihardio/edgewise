"""Flow Book, second set: block new entries only (old tranches roll off, no extra trades) and coin-level pump or dump bars. Design."""
import numpy as np
import pandas as pd
import audit_path  # noqa: F401
import events as V, flow as F, panel as PN
from overlay import stat
H = V.H; M = V.Mkt("design"); E = V.market(M); C = V.coin(M)
B, W = PN.book("design")
import audit_book as A
rng = np.random.default_rng(6)


def ens_block(off):
    """off: days (index of W) on which no new tranche is opened."""
    tot = 0
    for t, h in A.CELLS:
        T1 = B.weights(A.FS, t, 1)                                             # one-day tranche decided the evening before, already shifted
        tot = tot + T1.mul(~off, axis=0).rolling(h, min_periods=1).mean()
    return tot / len(A.CELLS)


def days(ev, n):
    """True on the n days whose 00:00 decision comes after the event hour closed."""
    d = pd.Series(False, W.index); p = W.index.searchsorted(M.idx[ev] + pd.Timedelta(hours=1))
    for i in p: d.iloc[i:i + n] = True
    return d


st = lambda W_, k=1: (lambda x: (x.mean() / x.std() * 365 ** .5, x.mean() * 36500, -((1 + x).cumprod() / (1 + x).cumprod().cummax() - 1).min() * 100, x))(B.pnl(W_, k)["2020-09":])  # noqa: E731
none = pd.Series(False, W.index)
b = st(ens_block(none)); print(f"BASE rebuilt sr {b[0]:.2f} yr {b[1]:.1f} dd {b[2]:.1f} (frozen {st(W)[0]:.2f})")
a0 = W.index.searchsorted(pd.Timestamp("2020-09-01", tz="UTC")); rows = []
for nm, e, n in (("DOMv+ block 2d", "DOMv+", 2), ("MACRO block 1d", "MACRO", 1), ("SWEEP+ block 3d", "SWEEP+", 3), ("LIQ block 7d", "LIQ", 7)):
    off = days(E[e], n); s = st(ens_block(off)); s2 = st(ens_block(off), 2); R = []
    v = off.to_numpy()[a0:]
    for k in rng.integers(5, len(v) - 5, 60):
        z = off.copy(); z.iloc[a0:] = np.roll(v, k); R.append(st(ens_block(z))[0])
    q = s[3].index.quarter % 2 == 1; f = lambda x: x.mean() / x.std() * 365 ** .5  # noqa: E731
    rows.append(dict(version=nm, off_pct=v.mean() * 100, sr=s[0], yr=s[1], dd=s[2], sr2x=s2[0], rand_mean=np.mean(R), rand_p95=np.percentile(R, 95), odd=f(s[3][q]), even=f(s[3][~q])))
r = pd.DataFrame(rows); r.to_csv(H / "out/overlay_block_design.csv", index=False); print(r.round(2).to_string(index=False))
# coin level: what the position in that coin earns after its own shock bar, per 100 of position
h, full, g, w, side = F.hourly(M, "design"); n = len(h); wh = np.repeat(w[: n // 24], 24, 0)
rows = []
for nm, ev in C.items():
    ev = ev[(ev[:, 0] < n - 80) & (M.idx[ev[:, 0]] >= pd.Timestamp("2020-09-01", tz="UTC"))]
    for k in (24, 72):
        for sd in (1, -1):
            v, c = [], []
            for i, j in ev:
                x = wh[i + 1, j]
                if x * sd <= 0: continue
                m = M.o[min(i + 1 + k, n - 1), j] / M.o[i + 1, j] - 1
                if np.isfinite(m): v.append(sd * m * 100); c.append(abs(x) * 100)
            v = np.array(v)
            rows.append((nm, "long" if sd > 0 else "short", k, len(v), v.mean(), np.median(v), v.mean() / v.std() * len(v) ** .5, np.mean(c), (v * c).sum() / 100))
o = pd.DataFrame(rows, columns="bar book_side hours n next_pct median t weight_pct total_pct_of_account".split()); o.to_csv(H / "out/coin_events_flow_design.csv", index=False)
print("dropping a coin early costs nothing extra but it is not bought back: worth it when next_pct < 0"); print(o.round(2).to_string(index=False))

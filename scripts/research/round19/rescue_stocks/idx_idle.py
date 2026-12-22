"""The rescue book with its idle money at work: the unspent share (known at the last IDX close) sits in QQQ, SPY or gold held in rupiah, 0.10% per unit moved, against the same overlay on random entries."""
from idx_final import *
P = {int(k): v for k, v in json.load(open(HERE / "data/fin_picks.json")).items()}; use = sorted(set(sum(P.values(), [])))
u = np.load(HERE / "data/us.npz"); sy = list(u["sym"]); ud = pd.DatetimeIndex(u["day"]); fx = pd.read_csv(HERE.parents[1] / "round14/w1_idx_bear/cache/ecb.csv", index_col=0, parse_dates=True).usdidr
A = {k: pd.Series(u["C"][:, sy.index(k)].astype(float), ud).dropna() for k in ("QQQ", "SPY", "GLD")}
def ov(p):
    r, w = {}, {}
    for c in use: a = c.split("|"); r[c] = B.run(pools[p], a[0], int(a[1]), a[2], a[3], cap=2e7, tv=float(a[4])); w[c] = B.expo
    Y = B.day[B.day >= "2003-01-01"].year; R, W = pd.DataFrame(r), pd.DataFrame(w); s = pd.concat([(lambda e: e / e.shift(1, fill_value=1.) - 1)((1 + R.loc[Y == y, P[y]]).cumprod().mean(axis=1)) for y in range(2008, 2027)]); e = pd.concat([W.loc[Y == y, P[y]].mean(axis=1) for y in range(2008, 2027)]); return s, e
def add(s, e, mix, gate=False, cost=.001):
    cal = s.index; idle = (1 - e).clip(0, 1).shift(1).fillna(1); tot = s.copy(); 
    for k, v in mix.items():
        px = (A[k] * fx.reindex(A[k].index, method="ffill")).dropna(); on = (A[k] > A[k].rolling(200).mean()).reindex(px.index); q = px.reindex(cal, method="ffill"); g = on.reindex(cal, method="ffill").shift(1).fillna(False).astype(float) if gate else 1.
        h = idle * v * g; tot = tot + h * (q / q.shift(1) - 1).fillna(0).shift(0) - cost * h.diff().abs().fillna(0)      # US close of the same date comes after the IDX close that set the weight
    return tot
if __name__ == "__main__":
    S = {p: ov(p) for p in ("weak", "random_trend", "random")}; print("mean share invested", {p: round(float(v[1].mean()), 2) for p, v in S.items()})
    for n, mix, gt in (("idle in cash", {}, 0), ("QQQ", {"QQQ": 1}, 0), ("QQQ gated", {"QQQ": 1}, 1), ("SPY", {"SPY": 1}, 0), ("gold", {"GLD": 1}, 0), ("QQQ+gold", {"QQQ": .5, "GLD": .5}, 0), ("QQQ+gold gated", {"QQQ": .5, "GLD": .5}, 1)):
        for p, (s, e) in S.items():
            r = add(s, e, mix, gt); print(f"{n:15s} {p:13s} {fmt(r)}", ("| " + yr(r)) if p == "weak" else "")
    for k in A: q = (A[k] * fx.reindex(A[k].index, method="ffill"))["2007-12-28":].pct_change().dropna(); print(k, "in rupiah, held", fmt(q))
    b = sum(.5 * (A[k] * fx.reindex(A[k].index, method="ffill"))["2007-12-28":].pct_change() for k in ("QQQ", "GLD")).dropna(); print("QQQ+gold held", fmt(b))

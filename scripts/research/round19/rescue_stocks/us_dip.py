"""Oversold Reversal rebuilt as one index trade: when a share of the S&P 500 fires the rule, buy QQQ/SPY at the next open; out at the next open after a close over the 20-day average or T sessions."""
from us_feat import *
Z = load(); dt = pd.DatetimeIndex(Z["day"]); sy = list(Z["sym"]); f = pd.read_parquet(D / "us_ovshare.parquet"); fr, wd = f.sp.to_numpy(), f.wd.to_numpy(); n = len(dt); irx = pd.Series(Z["C"][:, sy.index("^IRX")]).ffill().fillna(0).to_numpy() / 100 / 252
def sim(tk, thr, T, days=(0, 4), use=None, cost=.0005, lev=1., out=False):
    j = sy.index(tk); O, C = Z["O"][:, j].astype(float), Z["C"][:, j].astype(float); m = pd.Series(C).rolling(20).mean().to_numpy(); sig = ((fr >= thr) & np.isin(wd, days)) if use is None else use; r = irx.copy(); pos = False; ex = False; tr = []; inn = np.zeros(n, bool)
    for t in range(1, n):
        g = 0.; o = O[t] / C[t - 1] - 1; i = C[t] / O[t] - 1
        if pos and ex: r[t] = lev * o - cost * lev; pos = False; tr.append(O[t] / en - 1)
        elif pos: r[t] = lev * (C[t] / C[t - 1] - 1) - (lev - 1) * irx[t]
        if not pos and sig[t - 1]: r[t] += lev * i - cost * lev; pos = True; e = t; en = O[t]; ex = False
        if pos: inn[t] = True; ex = C[t] > m[t] or t - e + 1 >= T
        if pos and sig[t] and not (C[t] > m[t]): e = t; ex = False      # a fresh signal restarts the clock
    r = pd.Series(r, dt)["2008":]; return (r, tr, inn) if out else r
def st(r): e = (1 + r).cumprod(); return f"{100 * (e.iloc[-1] ** (252 / len(r)) - 1):5.1f}% sh {(r - irx[-len(r):]).mean() / r.std() * 252 ** .5:.2f} dd {100 * (1 - e / e.cummax()).max():.0f}"
yr = lambda r: " ".join(f"{str(y)[2:]}:{100 * ((1 + g).prod() - 1):.0f}" for y, g in r.groupby(r.index.year))
if __name__ == "__main__":
    for tk in ("SPY", "QQQ"):
        j = sy.index(tk); b = pd.Series(Z["C"][:, j], dt).pct_change()["2008":]; print(tk, "hold", st(b))
        for thr in (.02, .05, .1, .2):
            for T in (5, 10, 126):
                a, tr, inn = sim(tk, thr, T, out=True); c = sim(tk, thr, T, days=(1, 2, 3)); d = sim(tk, thr, T, days=range(5)); print(tk, thr, T, "Fri/Mon", st(a), f"in {inn.mean():.2f} n{len(tr)} win {np.mean(np.array(tr) > 0):.2f} avg {100 * np.mean(tr):.2f}% | Tue-Thu", st(c), "| any", st(d))
    print(yr(sim("QQQ", .05, 10)))

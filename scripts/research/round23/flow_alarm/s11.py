"""The claim: the six books with the fall alarm, 2022 to November 2026. Weights each January from earlier days (round 22's alloc), swings from the days before each January, money of a stopped book in bills (4%, coins' own money only). With and without, 1x and 2x costs, every line from 0.75 to 2 swings."""
from s7 import *
def chain(P, k, fc, rate=1.):
    X = P[N6]; out, on_ = [], []
    ON = pd.DataFrame(True, X.index, N6)
    if k:
        for j, n in enumerate(N6):
            x = X[n].dropna(); s = x.expanding(200).std().groupby(x.index.year).transform("first").bfill(); e = x.cumsum().shift(1).fillna(0); d = (np.maximum(e.cummax(), 0) - e) / (s * 365 ** .5); ON.loc[x.index, n] = Q.latch((d > k).to_numpy()[None], (d < k / 2).to_numpy()[None])[0]
    prev = None
    for y in range(2022, 2027):
        w, m = M.alloc(R, y, N6, M.C40, fc); w = w.reindex(N6).fillna(0).to_numpy(); a = X[f"{y}-01-01":min(f"{y}-12-31", M.END)]; o = ON.loc[a.index].to_numpy(); W = w * o; g = (W * a.fillna(0).to_numpy()).sum(1) + ((w * ~o) / np.where(cr, fc, 1.)).sum(1) * BILL; tr = np.abs(np.diff(W, axis=0, prepend=(W[:1] if prev is None else prev[None]))) @ CO; prev = W[-1]; out.append(pd.Series(g - tr * rate, a.index)); on_.append(pd.DataFrame(o, a.index, N6))
    return pd.concat(out), pd.concat(on_)
rows = []; S = {}
for fc in (1., 2.):
    for k in (0, .75, 1., 1.25, 1.5, 2.):
        x, o = chain(R, k, fc); x2, _ = chain(R2, k, fc, 2.); s, s2 = M.summ(x), M.summ(x2); S[fc, k] = x; b = S[fc, 0]; e = np.log1p(x * b.std() / x.std()) - np.log1p(b); q = e.rolling(21).sum().iloc[20::21]; rows.append([f"{fc:.0f}x", k or "none", s["yr"], s["sr"], s["dd"], s2["yr"], s2["sr"], round(e.mean() * 36500, 1), round(q.mean() / q.std() * len(q) ** .5, 1) if k else 0, s["years"], " ".join(f"{100*(1-o[n].mean()):.0f}" for n in N6)])
t = pd.DataFrame(rows, columns=["coins", "line", "yr", "sharpe", "fall", "yr_2xcost", "sh_2x", "gain_equal_swings", "t", "years", "pct_out"]); print(N6); print(t.to_string(index=False)); t.to_csv(D / "s11.csv", index=False); log([["s11 chain", f"{r[0]} {r[1]}", r[2], f"Sharpe {r[3]}"] for r in rows])
x = S[1., 1.25]; print({k: v for k, v in M.colours(x).items()}); pd.DataFrame(dict(date=x.index.date, ret=x.to_numpy())).to_csv(ME / "returns_fall_alarm.csv", index=False); x = S[1., 0]; pd.DataFrame(dict(date=x.index.date, ret=x.to_numpy())).to_csv(ME / "returns_without_alarm.csv", index=False)

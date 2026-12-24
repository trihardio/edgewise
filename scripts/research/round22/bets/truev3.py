"""Frozen part eight: TruEV priced from the published recipe, so that August can be judged too. truev3.py"""
from truevlib import *
W0 = np.array([.848, 0., 0.])
def fair8(v, HR=22, cols=("HG=F", "PA=F", "PL=F"), n0=20, known=15, rng=None, first=2):
    hh, live = copper(cols); T = np.arange(0, 30); X = pd.DataFrame(hh.reindex(v.index + pd.Timedelta(hours=HR)).to_numpy(), v.index); dX, dy = X.diff(), v.diff(); ok = (v.index.to_series().diff() <= pd.Timedelta(days=4)); c0 = hh.iloc[:, 0].diff(); lv = live > 0; out = []; days = list(v.index); alt = dict(zip(days, rng.permutation(days[first:]).tolist() + days[:first])) if rng is not None else {}
    lam = n0 * (dX ** 2).iloc[1:20].mean().mean()  # scale of a day's move, only sets how fast the recipe is left
    for i, d in enumerate(days):
        if i < first: continue
        sh = np.sqrt((c0[d - pd.Timedelta(days=20):d - pd.Timedelta(hours=1)][lv] ** 2).mean()); left = np.array([lv.reindex(pd.date_range(d + pd.Timedelta(hours=int(t) + 1), d + pd.Timedelta(hours=HR), freq="h")).sum() for t in T]); F, S = np.zeros(30), np.zeros(30)
        for late, j in ((True, i - 1), (False, i - 2)):  # last index value that is public
            tr = [m for m in range(1, j + 1) if ok.iloc[m]]; Z, y = dX.iloc[tr].to_numpy(), dy.iloc[tr].to_numpy(); w = W0 + np.linalg.solve(Z.T @ Z + lam * np.eye(3), Z.T @ (y - Z @ W0)) if tr else W0; s0 = np.sqrt((10 * .006 ** 2 + ((y - Z @ w) ** 2).sum()) / (10 + len(tr)))
            if alt: a = days.index(pd.Timestamp(alt[d])); a = max(a, i - j); u, base = days[a], X.iloc[a - (i - j)].to_numpy()
            else: u, base = d, X.iloc[j].to_numpy()
            now = hh.reindex(np.minimum(u + pd.to_timedelta(T, unit="h"), u + pd.Timedelta(hours=HR))).to_numpy(); k = (T >= known) == late; F[k] = (v.iloc[j] + (now - base) @ w)[k]; S[k] = np.sqrt((1 if late else 2) * s0 ** 2 + (w[0] * sh) ** 2 * left)[k]
        out.append(pd.DataFrame({"d": d, "tau": T, "F": F, "s": S, "w": w[0], "s0": s0}))
    return pd.concat(out, ignore_index=True)
if __name__ == "__main__":
    x = markets(); v = index(x); q = quotes_(x); f = fair8(v); j = chance(q, f); print(f.groupby(f.d.dt.month)[["w", "s0"]].mean().round(4).T.to_string())
    A = j[j.d <= "2026-09-07"]; print("AUGUST days with quotes", A.d.nunique(), A.d.min().date(), A.d.max().date())
    for n, J in (("AUGUST (fresh)", A), ("8 SEP to 22 DEC", j[j.d >= "2026-09-08"])):
        two = J[(J.bid > 0) & (J.ask < 1) & J.tau.between(1, 23)]; print(f"== {n}: log loss quote {loss(two.mid, two.yes).mean():.3f} copper {loss(two.P, two.yes).mean():.3f} spread {100 * (two.ask - two.bid).mean():.0f}c")
        for a, b in ((1, 23), (1, 12), (13, 23)):
            z = J[J.k.between(a, b)]; line(f"hours {a}-{b} edge 5c", bets(z, .05, p="P")); line("   an hour later", bets(z, .05, p="P", late=True)); line("   3c worse", bets(z, .05, slip=.03, p="P"))
        z = J[J.k.between(1, 23)]; line("hours 1-23 edge 10c", bets(z, .1, p="P")); line("   by side", bets(z, .05, p="P"), "side")

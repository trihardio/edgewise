"""Rolling book: every January pick rule weights from earlier years' net results only, trade the next year."""
import numpy as np, pandas as pd, lib as L, rules, warnings; warnings.filterwarnings("ignore")

def pick(Y, year, how):
    """Weights over rules from net daily pnl before `year` (scaled to equal vol). Rows must end the year before."""
    H = Y[:str(year - 1)].dropna(how="all")
    H = H.loc[:, H.notna().sum() > 1000]
    s = H.mean() / H.std() * L.ANN
    if how == "equal_pos": w = (s > 0).astype(float)
    elif how == "sharpe": w = s.clip(lower=0) ** 2
    elif how == "best5": w = (s.rank(ascending=False) <= 5).astype(float)
    elif how == "best1": w = (s.rank(ascending=False) <= 1).astype(float)
    elif how == "mv":                       # tangency with half the off-diagonal correlation removed, no shorts by iteration
        Z = H.fillna(0) / H.std(); C = Z.corr().to_numpy(); C = .5 * C + .5 * np.eye(len(C)); n = np.arange(len(C)); w = np.zeros(len(C))
        while len(n):
            x = np.linalg.solve(C[np.ix_(n, n)], s.to_numpy()[n])
            if (x >= 0).all(): w[n] = x; break
            n = n[x > 0]
        w = pd.Series(w, H.columns)
    return w / w.sum() if w.sum() > 0 else w

def combine(b, F, Y, how, first=1985):
    out = None; hist = {}
    yrs = range(first, b.px.index[-1].year + 1)
    acc = np.zeros(b.px.shape); wt = np.zeros(b.px.shape)
    for y in yrs:
        w = pick(Y, y, how); hist[y] = w[w > 0]; sel = b.px.index.year == y
        for n, a in w[w > 0].items():
            x = F[n].to_numpy()[sel]; ok = np.isfinite(x)
            acc[sel] += np.where(ok, x, 0) * a; wt[sel] += ok * a
    f = pd.DataFrame(np.where(wt > .3, acc / np.where(wt > .3, wt, 1), np.nan), b.px.index, b.px.columns)
    return f, hist

def decorrelate(b, pos, shrink=.5, look=500, every=5, power=.5):
    """Agnostic risk parity (Benichou et al.): multiply risk positions by C^-power, C from the past `look` days."""
    Z = b.z.rolling(3).sum().fillna(0).to_numpy(); P = pos.fillna(0).to_numpy(); out = P.copy(); M = None; live = pos.notna().to_numpy()
    for t in range(300, len(P)):
        if t % every == 0:
            X = Z[max(0, t - look + 1):t + 1]; a = (live[t]) & (np.abs(X).sum(0) > 0) & ((X != 0).mean(0) > .5)
            i = np.flatnonzero(a)
            if len(i) > 2:
                C = np.corrcoef(X[:, i].T); C = (1 - shrink) * C + shrink * np.eye(len(i))
                e, V = np.linalg.eigh(C); M = (i, (V * e ** -power) @ V.T)
        if M is not None:
            i, K = M; o = np.zeros(P.shape[1]); o[i] = K @ P[t, i]; out[t] = o
    return pd.DataFrame(out, pos.index, pos.columns)

def runpos(b, pos, k=1.0, lag=2):
    one = pd.DataFrame(1.0, pos.index, pos.columns)
    return b.run(pos.where(b.live.rolling(5, min_periods=1).max() > 0), k=k, lag=lag, w=one)

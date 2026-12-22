"""Yearly walk-forward models on the long table. Each January: train on rows whose label had fully ended before the year began, score the year.
Labels: rN = return from the next open to the close N sessions later, ranked within the day; xN = the same, log, less
the day's mean, cut at -0.5 and +1.2; tN = 1 when it lands in the day's best tenth; tr = log return of the trade a trailing exit would
have made (3 ATR(22) under the 22-session high close, or under the 100-day average, 250 sessions at most), a direct 'what is this entry worth'."""
import sys, pathlib, time, warnings
sys.dont_write_bytecode = True; warnings.filterwarnings("ignore")
ME = pathlib.Path(__file__).resolve().parent; D = ME / "data"; sys.path.append(str(ME.parent / "ml_crypto/data/pylib"))   # lightgbm, installed there by the crypto lab
import numpy as np, pandas as pd, lightgbm as lgb
Y0, Y1 = 2010, 2026


def px():
    z = np.load(D / "px.npz"); p = {k: z[k] for k in z.files}; p["idx"] = pd.DatetimeIndex(p["idx"]); return p


def trail_label(p, wide=3.0, cap=250):
    Cf = pd.DataFrame(p["Cf"]); H, L = pd.DataFrame(p["H"]), pd.DataFrame(p["L"]); pc = Cf.shift(1); t = np.fmax((H - L).to_numpy(), np.fmax((H - pc).abs().to_numpy(), (L - pc).abs().to_numpy()))
    a = pd.DataFrame(t).ewm(alpha=1 / 22, min_periods=22, ignore_na=True).mean().to_numpy("float32"); h = Cf.rolling(22, min_periods=20).max().to_numpy("float32"); ma = Cf.rolling(100, min_periods=90).mean().to_numpy("float32")
    C = p["Cf"]; ex = (C < h - wide * a) | (C < ma); n, s = C.shape; nx = np.full(s, n - 1); out = np.full((n, s), n - 1, "int32")
    for i in range(n - 1, -1, -1): nx = np.where(ex[i], i, nx); out[i] = nx                       # first exit close at or after i
    O = np.where(np.isfinite(p["O"]), p["O"], C); i = np.arange(n - 2); xi = np.minimum(np.minimum(out[i + 1], i[:, None] + cap) + 1, n - 1); y = np.full((n, s), np.nan, "float32"); e = np.full((n, s), n, "int32")
    y[i] = np.log(np.take_along_axis(O, xi, 0) / O[i + 1]); e[i] = xi; y[~np.isfinite(y)] = np.nan; return y, e


def labels(p, L, spec):
    i, j = L.i.to_numpy(), L.j.to_numpy(); n = len(p["idx"])
    if spec == "tr": y, e = trail_label(p); return np.clip(y[i, j], -.4, 1.2), e[i, j], "abs"
    h = int(spec[1:].rstrip("n")); O = np.where(np.isfinite(p["O"]), p["O"], p["Cf"]); e = i + h; ok = e < n; y = np.full(len(i), np.nan, "float32"); y[ok] = p["Cf"][e[ok], j[ok]] / O[i[ok] + 1, j[ok]] - 1
    return y, e, {"r": "rank", "x": "excess", "t": "top"}[spec[0]]


def fit(kind, X, y, w, seed=0):
    if kind == "ridge":
        Z = np.nan_to_num(X - .5, nan=0.); Z = Z / 0.29; A = (Z * w[:, None]).T @ Z + 2000 * np.eye(Z.shape[1]) * w.mean(); b = np.linalg.solve(A, (Z * w[:, None]).T @ (y - np.average(y, weights=w))); return lambda Q: np.nan_to_num(Q - .5, nan=0.) / .29 @ b
    pr = dict(objective="regression", learning_rate=.03, num_leaves=15, min_data_in_leaf=max(100, len(y) // 300), feature_fraction=.4, bagging_fraction=.5, bagging_freq=1, lambda_l2=20, verbose=-1, num_threads=2, max_bin=63)
    ms = [lgb.train(pr | dict(seed=s + seed), lgb.Dataset(X, y, weight=w), 250) for s in range(3)]; f = lambda Q: np.mean([m.predict(Q) for m in ms], axis=0); f.imp = np.mean([m.feature_importance("gain") for m in ms], axis=0); return f


def roll(p, L, cols, spec, kind, step=5, window=None, y0=Y0, rows=None):
    y, e, how = labels(p, L, spec); i = L.i.to_numpy(); yr = p["idx"].year.to_numpy(); out = np.full(len(L), np.nan, "float32"); g = pd.Series(y); G = lambda q: q.groupby(i)
    if how == "abs": r = y
    elif how == "excess": lo = np.clip(np.log1p(g.clip(lower=-.95)), -.5, 1.2); r = (lo - G(lo).transform("mean")).to_numpy("float32")        # keeps the size of a big winner
    else: r = G(g).rank(pct=True); r = (r - .5 if how == "rank" else (r > .9).where(r.notna())).to_numpy("float32")
    X = L[cols].to_numpy("float32"); n = pd.Series(1., g.index).groupby(i).transform("sum").to_numpy(); imp = None
    for Y in range(y0, Y1 + 1):
        a = np.searchsorted(yr, Y); k = (e < a) & np.isfinite(r) & (i % step == 0) & (n >= 20)
        if window: k &= i >= np.searchsorted(yr, Y - window)
        if rows is not None: k &= rows
        q = yr[i] == Y
        if k.sum() < 2000: continue
        f = fit(kind, X[k], r[k], (1 / n[k]) / (1 / n[k]).mean()); out[q] = f(X[q]); imp = getattr(f, "imp", imp)
    return out, y, imp


def judge(p, L, s, y, top=10, step=5):
    """Mean daily rank IC and the top names' forward return over the universe's, by year."""
    i = L.i.to_numpy(); d = pd.DataFrame(dict(i=i, s=s, y=y)).dropna(); d = d[d.i % step == 0]; ic = d.groupby("i").apply(lambda q: q.s.corr(q.y, method="spearman"))
    t = d.sort_values(["i", "s"], ascending=[True, False]).groupby("i").head(top).groupby("i").y.mean() - d.groupby("i").y.mean(); Y = p["idx"].year.to_numpy()
    return dict(ic=round(ic.mean(), 4), icir=round(ic.mean() / ic.std(), 2), top=round(100 * t.mean(), 2), yr_top=(100 * t.groupby(Y[t.index]).mean()).round(1).to_dict())


if __name__ == "__main__":
    p = px(); L = pd.read_parquet(D / "long.parquet"); cols = [c for c in L if c not in "ij"]; rk = [c for c in cols if not c.startswith("m_") and L[c].max() <= 1.0001]
    todo = sys.argv[1:] or ["ridge:r20", "ridge:r60", "lgb:r5", "lgb:r20", "lgb:r60", "lgb:tr", "ridge:tr"]
    for t in todo:
        kind, spec, *w = t.split(":"); w = int(w[0]) if w else None; t0 = time.time(); use = rk if kind == "ridge" else (cols if spec == "tr" else [c for c in cols if not c.startswith("m_")])
        s, y, imp = roll(p, L, use, spec, kind, window=w); np.save(D / f"pred_{kind}_{spec}{'' if w is None else 'w%d' % w}.npy", s); print(t, len(use), judge(p, L, s, y), f"{time.time() - t0:.0f}s", flush=True)
        if imp is not None: print("   last year's gain:", " ".join(np.array(use)[np.argsort(-imp)[:14]]), flush=True)

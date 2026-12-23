"""Herds without names: stocks whose market-adjusted returns moved together over the last 250 sessions. Is a strong stock better when it runs with a tight herd that is also rising?"""
from ln import *
p = load("2005-01-01", ("O", "Cf", "U", "v20", "br")); idx, U = p["idx"], p["U"]; T, N = U.shape; C = pd.DataFrame(p["Cf"]); r = np.clip(C.pct_change().to_numpy("float32"), -.35, .35); mk = np.nanmedian(np.where(U, r, np.nan), 1); e = r - np.nan_to_num(mk)[:, None]; e = np.where(np.isfinite(e), e, np.nan)
m50 = C.rolling(50, min_periods=45).mean().to_numpy(); up = np.where(np.isfinite(m50), p["Cf"] > m50, np.nan); lg = np.log(p["Cf"]); m20 = np.vstack([np.full((20, N), np.nan), lg[20:] - lg[:-20]]); m60 = np.vstack([np.full((60, N), np.nan), lg[60:] - lg[:-60]])
K = {k: np.full((T, N), np.nan, "float32") for k in ("tight", "hup", "h20", "h60", "tight120")}
for t0 in range(260, T, 21):
    b = slice(t0, min(T, t0 + 21)); u = np.where(U[t0 - 1])[0]
    for win, nm in ((250, "tight"), (120, "tight120")):
        w = e[t0 - win:t0][:, u]; g = (np.isfinite(w).mean(0) > .7) & (np.nanstd(w, 0) > .005) & (np.nanmean(np.abs(w) < 1e-6, 0) < .5); v = u[g]
        if len(v) < 25: continue
        z = np.nan_to_num(w[:, g]); z = (z - z.mean(0)) / z.std(0); c = z.T @ z / win; np.fill_diagonal(c, -1); o = np.argsort(-c, 1)[:, :4]; K[nm][b, v] = np.take_along_axis(c, o, 1).mean(1)[None]
        if win == 250:
            for A, k in ((up, "hup"), (m20, "h20"), (m60, "h60")): x = A[b][:, v]; K[k][b, v] = np.nanmean(x[:, o], 2)
np.savez_compressed(D / "herd.npz", **K); L = np.load(D / "breadth.npz")["L"]; F = {h: exc(p, np.clip(fwd(p, h), -.8, 1.5)) for h in (20, 60)}
tr = pd.DataFrame(np.where(U, K["tight"], np.nan)).rank(axis=1, pct=True).to_numpy(); tr2 = pd.DataFrame(np.where(U, K["tight120"], np.nan)).rank(axis=1, pct=True).to_numpy(); n = 0
def ev(lab, q, base=None):
    global n
    o = []
    for h in (20, 60):
        m = (L if base is None else base) & q & np.isfinite(F[h]); last = np.full(N, -999); keep = np.zeros_like(m); n += 1
        for t in np.where(m.any(1))[0]: j = np.where(m[t] & (t - last >= h))[0]; keep[t, j] = True; last[j] = t
        x = F[h][keep]; y = np.asarray(idx.year[np.where(keep)[0]]); g = pd.Series(x).groupby(y).mean(); mth = pd.Series(x).groupby(np.asarray(idx.to_period("M")[np.where(keep)[0]])).mean(); o.append(f"h{h} n{keep.sum()} {100 * x.mean():+.1f}% med {100 * np.median(x):+.1f} t{mth.mean() / mth.std() * len(mth) ** .5:+.1f} yrs+ {(g > 0).sum()}/{len(g)} | -13:{100 * x[y <= 2013].mean():+.1f} 14-19:{100 * x[(y > 2013) & (y < 2020)].mean():+.1f} 20-:{100 * x[y >= 2020].mean():+.1f}")
    print(f"{lab:<26}", " || ".join(o), flush=True)
for a, b in ((0, .5), (.5, .8), (.8, .9), (.9, 1.01)): ev(f"tight {a}-{b}", (tr > a) & (tr <= b))
for a, b in ((.8, .9), (.9, 1.01)): ev(f"tight120 {a}-{b}", (tr2 > a) & (tr2 <= b))
ev("tight>.8 herd up", (tr > .8) & (K["hup"] >= .75)); ev("tight>.8 herd down", (tr > .8) & (K["hup"] <= .25)); ev("loose herd up", (tr <= .5) & (K["hup"] >= .75)); ev("loose herd down", (tr <= .5) & (K["hup"] <= .25))
base = U & (p["br"] > .4)[:, None]; ev("any stock, tight>.9 up", (tr > .9) & (K["hup"] >= .75), base); ev("any stock, tight>.9", (tr > .9), base)
log("e3_herd", n, "learned herds: tightness and trend")

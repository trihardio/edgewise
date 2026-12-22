"""Trade the SAME close: at 15:30 New York time guess today's NAV from yesterday's NAV and ETF moves, rank on the 15:30 price, fill at the 16:00 close.
Model weights come only from daily data before each year. Clean test window: hourly bars 2024-02 to 2026-12-21."""
import cef_book as K_; from cef_book import *; from cef_fill import at; from cef_hedge import betas, E as ETF
SUB = ("z60", "z250", "dev60", "dev250", "disc", "chg1", "chg5", "rev5", "navmom", "nav5", "off_high")
def live_feats(q1=None, A1=None, na1=None):
    """Facts with the last value replaced by an intraday estimate (None = the true close)."""
    q1, A1, na1 = (q if q1 is None else q1), (A if A1 is None else A1), (na if na1 is None else na1); f = {}
    for n, mp in ((60, 36), (250, 150)): mean = q.shift(1).rolling(n - 1, min_periods=mp).mean() * (n - 1) / n + q1 / n; f[f"z{n}"] = (mean - q1) / q.rolling(n, min_periods=mp).std().shift(1); f[f"dev{n}"] = mean - q1
    f["disc"] = -q1; f["chg1"] = q.shift(1) - q1; f["chg5"] = q.shift(5) - q1; f["rev5"] = 1 - A1 / A.shift(5); f["navmom"] = na1 / na.shift(60) - 1; f["nav5"] = na1 / na.shift(5) - 1; f["off_high"] = A1 / A.shift(1).rolling(250, min_periods=120).max() - 1
    return f
def flat(f, u):
    c = {}
    for k in SUB: v = f[k].where(u); c["r_" + k] = v.rank(axis=1, pct=True) - .5; c["x_" + k] = v.sub(v.mean(axis=1), axis=0).clip(-.15, .15) if k[0] != "z" else v.clip(-4, 4) / 40
    return np.stack([np.nan_to_num(c[k].to_numpy("float32")) for k in c], 2)
def fit(Xt, Y, years):
    W = {}; y0 = Y.to_numpy()
    for y in years:
        e = idx.searchsorted(pd.Timestamp(y, 1, 1)) - 15; g = np.isfinite(y0[:e]) & okv[:e]; Z = Xt[:e][g]; mu, sd = Z.mean(0), Z.std(0) + 1e-9; Z = (Z - mu) / sd; W[y] = (mu, sd, np.linalg.solve(Z.T @ Z + .01 * len(Z) * np.eye(Z.shape[1]), Z.T @ y0[:e][g].clip(-.1, .1)))
    return W
def score(Xq, W):
    o = np.full(Xq.shape[:2], np.nan)
    for y, (mu, sd, w) in W.items(): b = idx.year == y; o[b] = ((Xq[b] - mu) / sd) @ w
    return pd.DataFrame(o, idx, C.columns)
if __name__ == "__main__":
    win = slice("2024-02-05", None); H = 10; s = r.rolling(H).sum().shift(-H).where(ok); Y = s.sub(s.mean(axis=1), axis=0); X0 = flat(live_feats(), ok); W = fit(X0, Y, range(2024, 2027)); u1 = ok.shift(1, fill_value=False)
    he = {k: pd.read_parquet(yh.H / f"cef60/{k}.parquet") for k in ("SPY", "TLT", "HYG")}; et = pd.DataFrame({k: v[(v.index.hour == 15) & (v.index.minute == 30)].open.pipe(lambda z: z.set_axis(z.index.tz_localize(None).normalize())) for k, v in he.items()}).reindex(idx); raw = pd.DataFrame({k: yh.get(k, "us").close for k in he}).reindex(idx); g = (et / raw.shift(1) - 1).fillna(0).clip(-.1, .1)
    nhat = N.shift(1) * (1 + np.einsum("tjk,tk->tj", np.nan_to_num(betas()), g.to_numpy())); p = at(1530); p = p.where(p.notna(), at(1430)); q1 = p / nhat - 1; q1 = q1.where(q1.abs() < .45)
    print("NAV guess error, median abs %", round(100 * float((nhat / N - 1).loc[win].where(ok).abs().stack().median()), 3), "against no guess", round(100 * float((N.shift(1) / N - 1).loc[win].where(ok).abs().stack().median()), 3))
    f1 = live_feats(q1, A * p / C, na * nhat / N); S1 = score(flat(f1, u1), W); S1.to_pickle(yh.H / "cef_live_score.pkl"); S0 = score(X0, W); K_.s0 = idx.searchsorted(pd.Timestamp("2024-02-01"))
    # book() decides at t and fills at close t+1: shift the scores back a day so that a 15:30 decision on day t fills at close t
    for nm, S in (("15:30 guess, same close", S1.shift(-1)), ("full facts, next close", S0), ("impossible: true close and NAV, same close", S0.shift(-1))):
        for kc in (1., 2.): print(f"{nm:44} costs x{kc:.0f}", "  ".join("K%d %.1f%%/y sr %.2f dd %.0f" % (k, a[1], a[0], a[2]) for k in (5, 10, 20) for a in [stat(book(None, k, .005, "C", kc, sig=S)[0].loc[win])]))
    print(yrs(book(None, 10, .005, "C", 1., sig=S1.shift(-1))[0].loc[win]), "avg fund", yrs(AVG.loc[win]), "SPY", yrs(SPY.loc[win]))

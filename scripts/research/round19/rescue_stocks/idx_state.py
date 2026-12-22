"""IDX Trend State Book: no chart signal. Candidate at a close = stock over its 50-day average, 50-day over 200-day, up more than 25% in 252 sessions, Rp 1 bn+ a day, while over half of the liquid stocks are above their own 50-day average.
Same 144 versions, slots, exits and January choice as idx_final.py. IDX_SRC=_off = the exchange's own files. Writes data/state<src>.npz, returns_idx_trend_state_book.csv."""
from idx_final import *
sf = HERE / f"data/state{OFF}.npz"; X = {"t60tr3": (60, 3, None), "t126ma100": (126, 4, "m100"), "t250ma200": (250, 5, "m200"), "t250ma100": (250, 0, "m100")}
if not sf.exists():
    I = ind(Z); T = (Z["Cf"] > m50) & (m50 > m200) & (Z["Cf"] / c.shift(252).to_numpy() > 1.25) & Z["base"] & (B.br > .5)[:, None]; E = np.argwhere(T)
    r = Z["Cf"] / np.vstack([Z["Cf"][:1], Z["Cf"][:-1]]) - 1; mk = np.nan_to_num(np.nanmean(np.where(Z["base"], r, np.nan), 1))[:, None] * np.ones_like(r); M = lambda x, n: roll(x, n, "mean", n // 2)
    beta = (M(r * mk, 250) - M(r, 250) * M(mk, 250)) / (M(mk * mk, 250) - M(mk, 250) ** 2); res = r - np.clip(beta, 0, 3) * mk; sr = roll(res, 120, "std", 60); cs = np.cumsum(np.nan_to_num(res), 0); L = lambda x, n: np.vstack([np.full((n, x.shape[1]), np.nan), x[:-n]])
    o = {"ev": E, "R_resmom": ((L(cs, 10) - L(cs, 250)) / sr)[E[:, 0], E[:, 1]], "R_lowvol": (-I["a14"] / Z["Cf"])[E[:, 0], E[:, 1]]}
    for v, a in X.items():
        Q = np.full((len(E), 4), np.nan)
        for i, (t, j) in enumerate(E):
            w = trade(Z, I, t, j, *a, stop=3.)
            if w: Q[i] = w
        o["X_" + v] = Q
    np.savez(sf, **o)
u = np.load(sf); B.q = {k: u[k] for k in u.files}; B.ev = E = B.q["ev"]; rk = lambda x: pd.Series(np.where(np.isfinite(x), x, np.nan)).groupby(E[:, 0]).rank(pct=True).to_numpy(); B.q["R_reslow"] = rk(B.q["R_resmom"]) + rk(B.q["R_lowvol"]); pools["state"] = np.ones(len(E), bool)
join = lambda R, P, ys: pd.concat([(lambda w: w / w.shift(1, fill_value=1.) - 1)((1 + R.loc[R.index.year == y, P[y]]).cumprod().mean(axis=1)) for y in ys])
def jit(P, ys, start, n=40):
    out = []; use = sorted(set(sum((P[y] for y in ys), [])))
    for s in range(n): pools["state"] = np.random.default_rng(s).random(len(E)) > .2; out.append(join(grid("state", cols=use, start=start), P, ys))
    pools["state"] = np.ones(len(E), bool); a = pd.DataFrame([st(x) for x in out]); return a.cagr.quantile([.05, .5, .95]).round(1).tolist(), a.sh.quantile([.05, .5, .95]).round(2).tolist(), a.dd.quantile([.05, .5, .95]).round(0).tolist()
if __name__ == "__main__":
    pf = HERE / "data/state_picks.json"
    if not OFF:
        R = grid("state"); r, P = chain(R); json.dump({str(k): v for k, v in P.items()}, open(pf, "w")); r.rename("ret").rename_axis("date").to_csv(HERE / "returns_idx_trend_state_book.csv"); by = (1 + r).groupby(r.index.year).prod()
        print("state", fmt(r), "|", yr(r)); print("costs x2", fmt(chain(R, picks=P, T=grid("state", 2.0))[0]), "| without best year", f"{100 * (by.drop(by.idxmax()).prod() ** (1 / (len(by) - 1)) - 1):.1f}%"); w = pd.read_csv(HERE / "returns_idx_rescue_book.csv", index_col=0, parse_dates=True).ret; print("corr with rescue book", round(r.corr(w), 2), "| half each", fmt((r + w) / 2)); print({y: p[:2] for y, p in P.items() if y > 2022})
        print("a fifth of candidates missed: CAGR, Sharpe, drawdown 5/50/95%", *jit(P, range(2008, 2027), "2003-01-01", 25))
    else:
        P = {int(k): v for k, v in json.load(open(pf)).items()}; ys = range(2023, 2027); r = join(grid("state", start="2022-12-01"), P, ys); print("exchange files", fmt(r), yr(r)); print("missed fifth", *jit(P, ys, "2022-12-01"))

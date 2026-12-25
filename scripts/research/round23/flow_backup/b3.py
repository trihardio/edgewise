"""Attack on the Backup Book (20% swings, gross at most 2). All sizes now use returns that ended a full day before the trade."""
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from b1 import *
z = np.load(D / "nonflow.npz"); sh1 = lambda W: np.vstack([np.zeros((1, W.shape[1])), W[:-1]]); tr = np.load(D / "flow_parts.npz")["trend"]; days1 = pd.DatetimeIndex(z["days"])
with contextlib.redirect_stdout(io.StringIO()): X_ = {"nonflow": put(sh1(z["raw"]), days1, z["cols"], "n"), "trend": put(sh1(tr), days1, z["cols"], "t"), "gate101": put(Z["W_J_101"], Z["idx"], Z["cols"], "g"), "fadeB": y["fade Binance crowd"].astype(float), "leanB": y["lean Binance"].astype(float)}; Bm = BK.load("ml_book"); X_["mlbook"] = put(Bm["W"], Bm["d"], Bm["cols"], "m"); del Bm
CORE = list(P_); A_ = {k: V.ban(w, bad) for k, w in (P_ | X_).items()}; ret = pd.DataFrame({k: V.account(w, .0005) for k, w in A_.items()}); on = pd.DataFrame({k: pd.Series(np.abs(w).sum(1) > 0, d) for k, w in A_.items()}).reindex(ret.index); ret = ret.where(on)
IV = (1 / ret.rolling(120, min_periods=60).std().shift(2)).where(on)
def build(ks, pick=None):
    w = IV[ks].copy()
    if pick is not None: w = w * pick[ks].reindex(w.index).fillna(0)
    w = w.div(w.sum(axis=1).replace(0, np.nan), axis=0).reindex(d).fillna(0); return sum(w[k].to_numpy()[:, None] * A_[k] for k in ks)
def scale(M_, tv=.20, mg=2.):
    b = V.account(M_, .0005); k = (tv / 365 ** .5 / b.rolling(60, min_periods=40).std().shift(2)).ewm(span=5).mean().reindex(d).fillna(0).to_numpy(); return M_ * np.minimum(k, mg / np.maximum(np.abs(M_).sum(1), .05))[:, None]
S0, S1 = "2022-06", "2026-11-30"; rows = []; R0 = {}
def rep(nm, W, two=True): a = V.account(W, .0005)[S0:S1]; a2 = V.account(W, .0005, 2.)[S0:S1] if two else None; s = line(nm, a, a2); rows.append(["backup attack", nm, round(s["cagr"], 1), round(s["sh"], 2), round(s["dd"], 1), ""]); R0[nm] = a; return a
if __name__ == "__main__":
    W0 = scale(build(CORE)); a0 = rep("the five parts", W0); np.savez_compressed(D / "b3_w.npz", W=W0.astype(np.float32))
    for k in CORE: rep("  without " + k, scale(build([q for q in CORE if q != k])), False)
    rep("crowd parts only (lean, fade, gate)", scale(build(["lean", "fade", "gate"]))); rep("all eleven parts, no choice", scale(build(list(A_))))
    for nm, pool in (("eleven", list(A_)), ("five", CORE)):
        for rule in ("above 0", "best half"):
            pk = pd.DataFrame(0., ret.index, pool)
            for a, b in zip(pd.date_range("2022-01-01", "2026-07-01", freq="6MS"), pd.date_range("2022-07-01", "2027-01-01", freq="6MS")):
                h = ret.loc[:a - pd.Timedelta(days=2), pool]; s = h.apply(lambda v: sh(v.dropna()) if v.notna().sum() >= 120 else np.nan); g = s > 0 if rule == "above 0" else s >= s.median(); pk.loc[(pk.index >= a) & (pk.index < b), g[g].index] = 1.
            rep(f"half-year choice from {nm}, {rule}", scale(build(pool, pk))); print("      ", {str(a.date())[:7]: " ".join(k for k in pool if pk.loc[a, k] > 0) for a in pd.to_datetime(["2022-07-01", "2024-01-01", "2026-07-01"])})
    rep("  a day late", sh1(W0), False); rep("  gross 1.5 at most, 15% swings", scale(build(CORE), .15, 1.5)); pc = V.account(W0, .0005, detail=True)[3]; t = (d >= S0) & (d <= S1); o = np.argsort(-pc[t].sum(0)); print("best coins", " ".join(f"{V.C[i][:-4]}:{100*pc[t].sum(0)[i]:.0f}" for i in o[:8]), "of", round(100 * pc[t].sum()))
    for n in (5, 10, 20): W = W0.copy(); W[:, o[:n]] = 0; rep(f"  without its {n} best coins", W, False)
    rng = np.random.default_rng(1); live = V.M & V.CAN; nl = []; G0 = V.account(W0, .0005, 0.)[S0:S1]
    for _ in range(25):
        W = np.zeros(W0.shape)
        for y0 in range(2022, 2027):
            for hh in (1, 7): q = (d.year == y0) & ((d.month > 6) == (hh == 7)); c = np.flatnonzero(np.abs(W0[q]).sum(0) > 0); p = rng.permutation(c); W[np.ix_(q, p)] = W0[np.ix_(q, c)]
        nl.append(sh(V.account(W, .0005, 0.)[S0:S1]))
    print("same weights on other coins, before costs: Sharpe median", round(np.median(nl), 2), "best of 25", round(max(nl), 2), "| the book before costs", round(sh(G0), 2)); print("green days, weeks, months", *(round(100 * float((((1 + a0).resample(f).prod() - 1) > 0).mean())) for f in ("D", "W", "ME")), "worst day", round(100 * a0.min(), 1), a0.idxmin().date(), "worst month", round(100 * ((1 + a0).resample("ME").prod() - 1).min(), 1), "without best year", round(st(a0[a0.index.year != 2025])["cagr"], 1), "days", len(a0), "t", round(tst(a0), 1)); pd.DataFrame(R0).to_parquet(D / "b3.parquet"); log(rows)

"""Recovery Leaders rebuilt from its words on the repaired table (round 22 idx_dead), as voters whose wishes are added up in one account (engine of round22/idx_books_2, reviewed there).
Rule: the market was weak within the last W sessions and is not weak now; buy a liquid stock that closes above its earlier H-session closing high; sell on a close under its average or stop.
Versions 128: W 20 40 60 90; H 120 250; weak = IHSG label of the app (under its 50/200-day averages) or breadth (under 30% above the 50-day average, now over 50%);
slots 5 10; exit 50-day average or 3-ATR stop, or 100-day average or 3-ATR trail; strength over 0 or 0.7. recovery.py -> data/rec_*.csv, out through stdout."""
import sys, itertools, pathlib; sys.dont_write_bytecode = True
ME = pathlib.Path(__file__).resolve().parent; RR = ME.parents[1]; sys.path.insert(0, str(RR / "round22/idx_books_2"))
import numpy as np, pandas as pd
import eng; from eng import D, st, yrs, line
def setup():
    s = D("new"); g = s.a; z = np.load(RR / "round22/idx_dead/data/mirror/new/scripts/research/round20/review_idx_improve/data/panel.npz")
    s.vw = np.asarray(z["vw"], "float32"); s.X = pd.Series(np.asarray(z["X"], float)); s.pool = np.array(s.g("pool")); s.F = np.asarray(g["F"], "float32"); s.C_ = np.asarray(g["C"], "float32"); F = pd.DataFrame(np.asarray(g["C"], "float32")).ffill(limit=60); s.s50 = F.rolling(50, min_periods=50).mean().to_numpy("float32")
    s.hi = {h: F.rolling(h, min_periods=int(h * .8)).max().shift(1).to_numpy("float32") for h in (120, 250)}; s.br_ = np.asarray(s.br)
    x50, x200 = s.X.rolling(50).mean(), s.X.rolling(200).mean(); lab = np.where((s.X > x200) & (x50 > x200), 1, np.where((s.X < x200) & (x50 < x200), -1, 0)); s.lab = lab
    s.weak = {"ihsg": lab < 0, "br": s.br_ < .3}; s.fine = {"ihsg": lab >= 0, "br": s.br_ > .5}; return s
VER = list(itertools.product((20, 40, 60, 90), (120, 250), ("ihsg", "br"), (5, 10), ("ma50", "ma100"), (0., .7)))
def window(s, W, k): return (pd.Series(s.weak[k]).rolling(W, min_periods=1).max().to_numpy() > 0) & s.fine[k]
def voter(s, v, sig=None, a="2009-06-01"):
    """T x N wished weights at each close. A name bought on the signal of close t is wished from t on."""
    W, H, k, K, ex, q = v; on = window(s, W, k); C, smp, a14, a22, hi22 = s.C_, s.a["smp"], s.a["a14"], s.a["a22"], s.a["hi22"]; ma = s.s50 if ex == "ma50" else s.a["ma100"]; out = np.zeros((s.T, s.N), "float32"); held = {}
    for t in range(s.at(a), s.T):
        for j in list(held):
            e, stop, t0, last = held[j]; c = C[t, j]
            if not np.isfinite(c):
                if t - last > 60: del held[j]
                continue
            tr = max(stop, hi22[t, j] - 3 * a22[t, j]) if ex == "ma100" else stop
            if c < ma[t, j] or c <= tr or (ex == "ma50" and t - t0 >= 60): del held[j]
            else: held[j] = (e, tr, t0, t)
        if on[t] and len(held) < K:
            j = np.flatnonzero(s.pool[t] & (C[t] > s.hi[H][t]) & (C[t] > s.s50[t]) & (np.nan_to_num(smp[t]) >= q)) if sig is None else sig(t)
            for i in j[np.argsort(-np.nan_to_num(smp[t, j]), kind="stable")] if sig is None else j:
                if i in held or len(held) >= K: continue
                held[i] = (C[t, i], C[t, i] - 3 * a14[t, i], t, t)
        for j in held: out[t, j] = 1 / K
    return out
def fills(s, mode):
    """mode open; mean = every order of 2020 to 2024 at the day's average price"""
    O = np.array(s.g("O")); m = s.yr == 0 if mode == "open" else np.isin(s.yr, range(2020, 2025)); v = s.vw[m]; O[m] = np.where(np.isfinite(v) & (v > 0), v, O[m]); s.a["O"] = np.ascontiguousarray(O, "float32"); s.m.O = s.a["O"].ctypes.data
if __name__ == "__main__":
    s = setup(); print("days in a window (as written)", window(s, 40, "ihsg")[s.at("2010-01-01"):].sum(), "breadth", window(s, 40, "br")[s.at("2010-01-01"):].sum())
    r = s.vw / np.where(np.isfinite(s.a["O"]), s.a["O"], np.nan) - 1; print("day's average price over the table's open, median by year", {int(y): round(100 * float(np.nanmedian(r[(s.yr == y)][s.pool[s.yr == y]])), 2) for y in range(2019, 2027)})
    R, S = {}, np.zeros((s.T, s.N), "float32"); aw = (40, 250, "ihsg", 10, "ma50", 0.)
    for i, v in enumerate(VER):
        W = voter(s, v); S += W / len(VER); R[i] = s.account(W)["ret"]
        if v == aw: np.save(ME / "data/rec_aw.npy", W)
    np.save(ME / "data/rec_mean.npy", S); R = pd.DataFrame(R); R.astype("float32").to_parquet(ME / "data/rec_versions.parquet"); X = R["2010":]; cash = s.ser(s.rate)
    sh = {y: ((X[:str(y - 1)] - np.asarray(cash[X[:str(y - 1)].index])[:, None]).mean() / X[:str(y - 1)].std()).idxmax() for y in range(2013, 2027)}; print("picks", {y: VER[i] for y, i in sh.items()})
    ch = pd.concat([X[i][str(y)] for y, i in sh.items()]); y0 = "2013"; i = VER.index(aw)
    print("versions since 2013: median a year", round(np.median([st(R[k], None, y0)["cagr"] for k in R]), 1)); line("picked each January", ch, None, y0); line("as written, ten slots", R[i], None, y0)
    b = s.account(S, band=.005); line("all 128 in one account", b["ret"], None, y0); print("   invested", b["inv"][s.at(y0):].mean().round(2), "turnover a year", (b["turn"][s.at(y0):].mean() * 243).round(1)); b["ret"].to_frame("ret").to_csv(ME / "data/rec_mean.csv", index_label="date")
    aW = np.load(ME / "data/rec_aw.npy")
    for n, w, bd in (("as written", aW, .01), ("all in one", S, .005)):
        line(f"{n}, 2x costs", s.account(w, cx=2., band=bd)["ret"], None, y0); fills(s, "mean"); line(f"{n}, average price 2020-24", s.account(w, band=bd)["ret"], None, y0); line(f"{n}, the same, 2x costs", s.account(w, cx=2., band=bd)["ret"], None, y0); fills(s, "open")
        x = s.account(w, band=bd, lag=1)["ret"]; line(f"{n}, one session late", x, None, y0)
    line("cash", cash, None, y0); rng = np.random.default_rng(1); on = window(s, 40, "ihsg"); Q = []
    n = [int((s.pool[t] & (s.C_[t] > s.hi[250][t])).sum()) for t in range(s.T)]
    for k in range(20):
        w = voter(s, aw, lambda t: rng.permutation(np.flatnonzero(s.pool[t] & (s.C_[t] > s.s50[t])))[:n[t]]); Q.append(st(s.account(w)["ret"], None, y0))
    q = pd.DataFrame(Q); print("random stocks above their 50-day average, same days, same exits (20): a year", q.cagr.round(1).describe()[["mean", "min", "max"]].to_dict(), "Sharpe", q.sh.round(2).describe()[["mean", "max"]].to_dict())

"""FINAL kick-off short. Each January a ridge regression learns from all earlier matches how far a club's token falls in the 6 and 24 hours after kick-off. Before each match: trade only if the
expected fall beats the cost known at that moment. Sell where others hit the bid in the last 10 minutes, cover where others lifted the offer after 6 or 24 hours. Dollar limits: Binance's borrow cap and 2% of the day's volume.
Differences from fan5: cost uses the entry-time spread only, and the all-club memory only uses kick-offs that ended their 6 hours."""
import sys
sys.argv = ["fan4.py"]; from fan4 import *
CAP = dict(PSG=5000, CITY=5000, ATM=1000, JUV=5000, ACM=5000, ASR=1000, SANTOS=2000, ALPINE=4000); PERP = dict(SANTOS="2024-10-28", ASR="2025-05-06", ALPINE="2025-07-01")
KN = ["ucl", "ucl_ko", "uel", "big", "cup", "league", "f1"]; G = pd.read_parquet(D / "fan_G.parquet"); G = G[G.kind != "friendly"].copy(); G["fresh"] = True; G["y"] = G.h0.dt.year; Z = pd.concat([Z, G]).sort_values("h0").reset_index(drop=True); Z["fresh"] = Z.fresh.fillna(False).astype(bool)
Z["mem"] = Z.groupby("tok").r6.transform(lambda x: x.shift(1).rolling(12, min_periods=4).mean()).fillna(-.01)
own = Z[~Z.fresh].groupby("h0").r6.mean().rolling(60, min_periods=20).mean(); own.index = own.index + pd.Timedelta(hours=7); Z = pd.merge_asof(Z, own.rename("mem_all").reset_index(), on="h0"); Z["mem_all"] = Z.mem_all.fillna(-.01)
def feats(Z): return np.column_stack([(Z.kind == k).astype(float) for k in KN] + [Z.ru24.clip(-.3, .3), Z.ru72.clip(-.4, .4), Z.ru72.clip(0, .4) * Z.kind.str.startswith("ucl"), Z.vr.clip(-2, 3), Z.dv, (Z.ha == "home").astype(float), Z.mem.clip(-.05, .05), Z.mem_all.clip(-.05, .05)])
X_ = feats(Z); y = Z.h0.dt.year.values; Z["cost"] = [np.nan if fr else 2 * side[t].values[int(i)] + BOR / 4 for t, i, fr in zip(Z.tok, Z.i, Z.fresh)]
for b in EX: Z[f"n{b}"] = np.where(Z.fresh, np.nan, -Z[f"u{b}"] - [0 if fr else side[t].values[int(i)] + side[t].values[int(i) + b] for t, i, fr in zip(Z.tok, Z.i, Z.fresh)] - BOR * b / 24)
W_ = {}
for b in (6, 24):
    Z[f"pred{b}"] = np.nan; t = (-Z[f"u{b}"]).clip(-.15, .2).values
    for k in range(2022, 2028):
        tr = (y < k) & ~Z.fresh.values; mu, sd = X_[tr].mean(0), X_[tr].std(0) + 1e-6; A_ = (X_ - mu) / sd; w = np.linalg.solve(A_[tr].T @ A_[tr] + 100 * np.eye(X_.shape[1]), A_[tr].T @ (t[tr] - t[tr].mean())); W_[(b, k)] = (t[tr].mean(), w, mu, sd)
        if k < 2027: Z.loc[y == k, f"pred{b}"] = (t[tr].mean() + A_ @ w)[y == k]
if __name__ == "__main__":
    fr = Z[Z.fresh & Z.pred6.notna()]; print("NEVER-USED CLUBS (Gate), by expected fall, gross fall after kick-off (t):")
    for b in (6, 24):
        for lo, hi in ((-1, .005), (.005, .015), (.015, .03), (.03, 1)):
            q = fr[(fr[f"pred{b}"] > lo) & (fr[f"pred{b}"] <= hi)]; g = (-q[f"u{b}"]).groupby(q.h0.dt.floor("D")).mean(); print(f"  {b} h, expected {lo}..{hi}: n {len(q)} fall {100*g.mean():+.2f}% (t {g.mean()/g.std()*len(g)**.5:+.1f})", end=";")
        print()
    T_ = S.merge(Z[~Z.fresh][["tok", "h0", "pred6", "pred24", "cost"]], on=["tok", "h0"], how="left"); T_["vol24"] = [v[t].values[int(i) - 25:int(i) - 1].sum() for t, i in zip(T_.tok, T_.i)]
    T_["cap"] = [min(1e9 if (t in PERP and h >= pd.Timestamp(PERP[t], tz="UTC")) else CAP[t] * p, .02 * q) if p == p else 0 for t, h, p, q in zip(T_.tok, T_.h0, T_.p0, T_.vol24)]
    U = Z[~Z.fresh & (Z.kind != "friendly")]
    def ebook(X, b, thr, col, w=.25, prop=False, acct=None, mult=1.):
        e = X[f"pred{b}"] - X.cost; q = X[(e > thr) & X[col].notna()].copy(); q["w"] = np.clip(e[q.index] / .02, .3, 2) * w if prop else w; d = q.h0.dt.tz_localize(None).dt.floor("D"); g = q.groupby(d).w.transform("sum"); q["w"] *= np.minimum(1, (.5 if b == 24 else 1.) / g)
        if acct: q["w"] = np.minimum(q.w, q.cap / acct)
        return (q[col] * q.w).groupby(d).sum().reindex(du.tz_localize(None)).fillna(0), q
    opts = [(b, thr, p) for b in (6, 24) for thr in (-.002, 0, .003, .006, .01, .02) for p in (False, True)]; paper = {c: ebook(U, c[0], c[1], f"n{c[0]}", prop=c[2])[0] for c in opts}
    def picks(k, how): s = {c: (lambda r: r.mean() / (r.std() + 1e-9))(paper[c]["2022":str(k - 1)]) for c in opts}; return sorted(s, key=s.get)[::-1][:how]
    def roll(how=4, acct=None, w=.25, mult=1., slip=0., T_=T_, drop=None):
        X = T_.copy()
        for b in EX: X[f"t{b}"] = net(X, b, mult) - slip
        if drop is not None: X = X[~drop(X)]
        out, tr = [], []
        for k in (2024, 2025, 2026):
            z = [ebook(X, c[0], c[1], f"t{c[0]}", w, c[2], acct) for c in picks(k, how)]; r = sum(a for a, _ in z) / how; out.append(r[r.index.year == k]); tr += [q[q.h0.dt.year == k].assign(b=c[0], pnl=q.w * q[f"t{c[0]}"] / how) for (a, q), c in zip(z, picks(k, how))]
        return pd.concat(out)["2024-01-19":"2026-12-21"], pd.concat(tr)
    for k in (2024, 2025, 2026, 2027): print(k, "rules", picks(k, 4))
    r0, tr = roll(); print("ROLLING, no dollar limit:", st(r0), yrs(r0)); one = tr.drop_duplicates(["tok", "h0"]); print("matches traded", len(one), "days", one.h0.dt.floor("D").nunique(), "net a trade", round(100 * (tr.pnl / (tr.w / 4)).mean(), 2), "%, win", round(100 * (tr.pnl > 0).mean()), "% by club", one.tok.value_counts().to_dict())
    for nm, kw in (("one rule", dict(how=1)), ("all 24 rules", dict(how=24)), ("fees and borrow x2", dict(mult=2)), ("extra 0.5% slippage a trade", dict(slip=.005)), ("extra 1% slippage a trade", dict(slip=.01)), ("without Champions League knock-outs", dict(drop=lambda X: X.kind == "ucl_ko")), ("without PSG", dict(drop=lambda X: X.tok == "PSG")), ("only perps", dict(drop=lambda X: ~np.array([t in PERP and h >= pd.Timestamp(PERP[t], tz="UTC") for t, h in zip(X.tok, X.h0)])))): r, _ = roll(**kw); print(f"  {nm:36s}", st(r), yrs(r))
    for a in (2000, 5000, 10000, 25000, 100000): r, q = roll(acct=a); print(f"account ${a:6d}, borrow cap and 2% of volume:", st(r), yrs(r), "dollars a year", round(a * r.mean() * 365)); 
    r, q = roll(acct=5000); r.index = r.index.strftime("%Y-%m-%d"); pd.DataFrame(dict(date=r.index, ret=r.values)).to_csv(Path(__file__).parent / "returns_kickoff_short.csv", index=False)
    rng = np.random.default_rng(0); lk = []   # luck: same number of trades a year, picked at random among all shortable matches
    for _ in range(300):
        X = T_.copy(); X["pred6"] = X.groupby("y").pred6.transform(lambda s: rng.permutation(s.values)); X["pred24"] = X.groupby("y").pred24.transform(lambda s: rng.permutation(s.values)); lk.append((1 + roll(T_=X)[0]).prod() - 1)
    print("same trades on random matches: mean", round(100 * np.mean(lk), 1), "95th", round(100 * np.quantile(lk, .95), 1), "real total", round(100 * ((1 + r0).prod() - 1), 1)); tot = {k: g.pnl.sum() for k, g in tr.groupby(tr.h0.dt.floor("D"))}; s = sorted(tot.values())[::-1]; print("sum of returns", round(100 * sum(s), 1), "without the best 5 days", round(100 * sum(s[5:]), 1), "10 days", round(100 * sum(s[10:]), 1), "of", len(s)); print("weights 2027", {n: round(float(100 * a), 2) for n, a in zip(KN + ["ru24", "ru72", "ru72xucl", "vr", "dv", "home", "mem", "mem_all"], W_[(24, 2027)][1])}); tr.to_parquet(D / "fan_trades.parquet")

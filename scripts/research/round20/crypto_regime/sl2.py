"""Is it luck, is it something simpler, and does it fit the nine? Also daily returns for same.py."""
from sl1 import *
T = pd.read_parquet(D / "sl_trades.parquet"); R = books(); m = pd.read_csv(D / "mix_base.csv", index_col=0, parse_dates=True).ret
r, pk, V = roll(T); fx = week(T, SETS["all3"], ">.5"); on = (r != 0).astype(int); print("episodes in 2021-26:", int((on.diff() == 1).sum()), "in 2019-26 (all3 >.5):", int(((fx != 0).astype(int).diff() == 1).sum()), "wins", round((fx[fx != 0] > 0).mean(), 2), "rolling wins", round((r[r != 0] > 0).mean(), 2))
rng = np.random.default_rng(7); st = state_all().dropna(); z1, z2 = [], []
for i in range(400):
    s = pd.Series(np.roll(st.to_numpy(), rng.integers(90, len(st) - 90)), st.index); Q = T.copy(); Q["st"] = s.reindex(Q.d).to_numpy(); Q = Q.dropna(subset=["st"]); z1.append(ws(week(Q, SETS["all3"], ">.5"))["sr"])
    if i < 150: z2.append(ws(roll(Q)[0])["sr"])
a, b = ws(fx)["sr"], ws(r)["sr"]; print(f"slid state: fixed real {a:.2f} median {np.median(z1):.2f} 95th {np.quantile(z1, .95):.2f} p {np.mean(np.array(z1) >= a):.3f} | rolling real {b:.2f} median {np.median(z2):.2f} 95th {np.quantile(z2, .95):.2f} p {np.mean(np.array(z2) >= b):.3f}")
F = pd.read_parquet(D / "facts.parquet"); pr = lambda s: s.rolling(730, min_periods=180).rank(pct=True).shift(1); K = dict(state=state_all(), realised_vol=pr(F.btcvol30), realised_vol10=pr(F.btcvol10), btc_fell_30d=pr(-F.btc30), below_high=pr(-F.btcdd), low_breadth=pr(-F.breadth30), liquidity=pr(F.liq), low_disp=pr(-F.disp7), alt_vol=pr(F.altvol30))
for k, s in K.items(): Q = T.copy(); Q["st"] = s.reindex(Q.d).to_numpy(); Q = Q.dropna(subset=["st"]); Q = Q[Q.d >= "2020-09"]; wlog(f"second key = {k}", week(Q, SETS["all3"], ">.5")["2020-09":], "seller_key")
Q = T[T.k == "IB"].copy(); Q["pnl"] = Q.gross - Q.cost; Z = pd.DataFrame({k: s.reindex(Q.d).to_numpy() for k, s in K.items() if k in ("state", "realised_vol", "btc_fell_30d", "low_disp")}, index=Q.index).assign(dvol=Q.dv); ok = Z.notna().all(axis=1); A = np.c_[np.ones(ok.sum()), Z[ok] - .5]; y = Q.pnl[ok] * 100; b_, *_ = np.linalg.lstsq(A, y, rcond=None); e = y - A @ b_; se = np.sqrt(np.diag(np.linalg.inv(A.T @ A)) * e.var() * 2); print("iron fly % per trade on all keys at once (coins counted as one):", {c: (round(v, 2), "t", round(v / s, 1)) for c, v, s in zip(["const", *Z.columns], b_, se)})
W = pd.read_pickle(D / "op6.pkl"); S_ = state_all(); o = 0
def daily(pick):
    ks = {"IB": ("IB50/10", 7), "IC": ("IC30/10", 7), "PS": ("-PS30/10", 7)}; out = {}
    for s in ks:
        for th in KEY:
            t = 0
            for c in ("BTC", "ETH"): fr, ix, d = W[c]; w = np.minimum(np.nan_to_num(KEY[th](d[fr])), np.nan_to_num(KEY[th](S_.reindex(ix).to_numpy()[fr]))); t = t + pd.Series(w @ W[(1., c, *ks[s])] / 2, ix)
            out[s, th] = t
    g = lambda s, th: sum(out[x, th] for x in SETS[s]) / len(SETS[s]); return pd.concat([g(*pick[y])[str(y)] for y in range(2021, 2027)]), g("all3", ">.5"), g("IB", ">.5")
d, d3, dib = daily(pk); log("seller_daily", "rolling picks, lab engine, daily marks", d); log("seller_daily", "all3 >.5, daily marks, 2019-07 on", d3["2019-07":"2026-12-21"]); log("seller_daily", "iron fly >.5, daily marks, 2019-07 on", dib["2019-07":"2026-12-21"])
wk = lambda x: x.rolling(7).sum().iloc[::7]
for nm, x in (("rolling", d), ("iron fly", dib)):
    J = pd.concat([m, x, R.opt], axis=1).dropna(); a, b = J.iloc[:, 0], J.iloc[:, 1]; h = pr(F.corr90).reindex(J.index); print(nm, "corr with the mix daily %.2f weekly %.2f, with round 19 options %.2f; mean bp a day when as-one high/low third: %.1f / %.1f, the mix %.1f / %.1f" % (a.corr(b), wk(a).corr(wk(b)), b.corr(J.iloc[:, 2]), 1e4 * b[h > 2 / 3].mean(), 1e4 * b[h < 1 / 3].mean(), 1e4 * a[h > 2 / 3].mean(), 1e4 * a[h < 1 / 3].mean()), {w: round(stat((1 - w) * a / a.std() + w * b / b.std())["sr"], 2) for w in (0, .1, .2, .3)})
d.rename("ret").rename_axis("date").round(8).to_csv(D / "returns_seller_friday.csv")

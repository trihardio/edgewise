"""Unlock Jump Short: what stands behind the average: episodes, luck, leave one out, no hindsight in the small set."""
exec(open("scripts/research/round23/all_versions/unlock.py", encoding="utf-8").read().split("out = {}")[0])
out = {}; C = lambda r: r["2022":]
F4 = [g for g in Gd if g[3] == "alt" and g[2] == 30 and g[1] == .2]; print(F4); lv = acct(top(1)); a = acct(F4); b = acct(Gd); a2 = acct(F4, 2.)
show("live", C(lv)); show("five horizons", C(a), C(a2)); show("all 80", C(b)); save("unlock_short_five", C(a)); save("unlock_short_live", C(lv)); save("unlock_short_all80", C(b))
W = sum(Wv[g] for g in F4) / 4; m = idx.year >= 2022; on = W > 1e-9; st_ = on & ~np.vstack([on[:1] * False, on[:-1]]); print("episodes since 2022:", int(st_[m].sum()), "coins", int((on & m[:, None]).any(0).sum()), "by year", {int(y): int(st_[idx.year == y].sum()) for y in range(2022, 2027)})
hh = hr["alt"] - .0015 * ht; pc = -(W * (ret - ff)) + W * hh[:, None]; s = pd.Series(pc[m].sum(0), unl.S.columns).sort_values(ascending=False); s = s[s != 0]; print("profit by coin, best", s.head(5).round(3).to_dict(), "worst", s.tail(4).round(3).to_dict(), "sum", round(s.sum(), 3), "without best 3", round(s.iloc[3:].sum(), 3), "coins won", int((s > 0).sum()), "of", len(s))
rng = np.random.default_rng(3); A_ = [g for g in Gd if g[3] == "alt" and g[2] == 30]
for k in (1, 4, 10): q = [st(C(acct([Gd[i] for i in rng.choice(80, k, False)]))) for _ in range(60)]; print(k, "random versions: a year 10/50/90%", np.percentile([x["cagr"] for x in q], [10, 50, 90]).round(1), "sharpe", np.percentile([x["sharpe"] for x in q], [10, 50, 90]).round(2), "fall", np.percentile([x["dd"] for x in q], [10, 50, 90]).round(1))
for j in (.1, .15, .3): v = [g for g in A_ if g[1] == j]; show(f"five horizons at a {j:.0%} jump", C(acct(v)), C(acct(v, 2.))); trial("unlock_short", f"five horizons at {j}", 4, st(C(acct(v))))
v16 = A_; show("horizons x jumps, 16", C(acct(v16)), C(acct(v16, 2.)))
# luck: the same shorts on coins with a schedule but on days dealt from another coin's calendar (episodes shifted in time)
z = []; avail = c.notna().to_numpy() & (unl.q[unl.S.columns].rolling(14, min_periods=5).median().shift() > 2e6).to_numpy(); K0 = {g: Wv[g] for g in F4}
for _ in range(100):
    p = rng.permutation(W.shape[1]); w = W[:, p] * avail; r_ = -(w * (ret - ff)).sum(1) - np.abs(np.diff(w, axis=0, prepend=0 * w[:1])).dot(side) + w.sum(1) * hh; z.append(st(C(pd.Series(r_, idx.tz_localize(None))))["cagr"])
print("same shorts dealt to other coins with a schedule: a year", np.percentile(z, [5, 50, 95, 100]).round(1))

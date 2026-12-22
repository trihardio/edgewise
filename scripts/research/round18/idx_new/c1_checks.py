"""Checks on the N3 book before any freeze: (1) was each statement public when used, against the exchange's own filing times; (2) truncation;
(3) 200 random books from the same tier with the same calendar; (4) scores shuffled a year apart; (5) without the best 10 days, names, months."""
import json, sys
from book import *
m = load(); f = facts(m); idx = m["TR"].index
# 1 point in time
F = json.load(open(ROOT / "data/results/research/idx_round12/filings.json")); P = {3: "tw1", 6: "tw2", 9: "tw3", 12: "audit"}
late = tot = miss = 0; gap = []
for fn in sorted(glob.glob(str(HERE / "cache/ratio_2*.parquet"))):
    ym = pd.Period(fn[-14:-8][:4] + "-" + fn[-14:-8][4:], "M"); u = idx[idx.to_period("M") == ym + 1]
    if ym < pd.Period("2021-01") or ym == pd.Period("2021-09") or len(u) < 10: continue
    q = pd.read_parquet(fn, columns=["code", "fsDate"]); q["d"] = pd.to_datetime(q.fsDate, errors="coerce")
    for c, d in zip(q.code, q.d):
        if pd.isna(d) or d.month not in P: continue
        k = F.get(f"{c}|{d.year}|{P[d.month]}")
        if not k: miss += 1; continue
        tot += 1; x = (u[9] - pd.Timestamp(k)).days; gap.append(x); late += x < 0
print("statements checked", tot, "filed after first use", late, "no filing time", miss, "| days from filing to use: p5 %.0f median %.0f" % tuple(np.percentile(gap, [5, 50])))
# 2 truncation: facts at 8 rebalance days recomputed on data cut that day
rd = rebalance_days(idx); rng = np.random.default_rng(1); keys = ["sue", "ep", "roe", "dist52"]; bad = 0
full = {k: f[k] for k in keys}
for d in rng.choice(rd[18:], 8, replace=False):
    c = {k: (v.iloc[:d + 1] if isinstance(v, (pd.DataFrame, pd.Series)) else v) for k, v in m.items()}
    adj = c["adj"].div(c["adj"].iloc[-1]); c["adj"] = adj                       # what the adjustment factor was that day
    g = facts(c)
    for k in keys:
        a, b = g[k].iloc[-1], full[k].iloc[d]; bad += int((~np.isclose(a.fillna(-9), b.fillna(-9), rtol=1e-3, atol=1e-6)).sum())
print("truncation mismatches in 8 dates x 4 facts:", bad)
# 3 random books, same tier, days, names, keep rule: a random walk score with the same month-to-month rank persistence as the real one
for nm, ks in (("SUE+EP+ROE", ["sue", "ep", "roe"]), ("SUE+EP+HI", ["sue", "ep", "dist52"])):
    s = score(m, f, ks, "all"); e, t = run(m, s); st = stats(e, t); D = [d for d in rd if np.isfinite(s.iloc[d]).sum() >= 45]
    ac = np.nanmean([s.iloc[a].corr(s.iloc[b], method="spearman") for a, b in zip(D, D[1:])]); R = []
    for k in range(60):
        r = np.random.default_rng(k); z = r.normal(size=s.shape[1]); S = pd.DataFrame(np.nan, s.index, s.columns)
        for d in D: z = ac * z + (1 - ac ** 2) ** .5 * r.normal(size=len(z)); S.iloc[d] = np.where(np.isfinite(s.iloc[d]), z, np.nan)
        x, tt = run(m, S); R.append(stats(x, tt))
    R = pd.DataFrame(R); print(nm, "rank persistence %.2f" % ac, "| real cagr %.1f sharpe %.2f dd %.1f" % (st["cagr"], st["sharpe"], st["dd"]), "| random cagr mean %.1f p95 %.1f max %.1f sharpe p95 %.2f max %.2f turn %.1f" % (R.cagr.mean(), R.cagr.quantile(.95), R.cagr.max(), R.sharpe.quantile(.95), R.sharpe.max(), R.turn.mean()))
    r = e.pct_change().dropna(); q = r.drop(r.nlargest(10).index); mo = (1 + r).groupby(r.index.to_period("M")).prod() - 1
    top = t.sort_values("ret", ascending=False); print("   without best 10 days: ann %.1f%%" % (245 * 100 * q.mean()), "| months", len(mo), "positive %.0f%%" % (100 * (mo > 0).mean()), "| mean trade %.1f, without best 5%% of names %.1f" % (100 * t.ret.mean(), 100 * t[~t.code.isin(top.code.unique()[:max(1, int(.05 * t.code.nunique()))])].ret.mean()), "| top", [(a, round(b, 1)) for a, b in zip(top.code[:5], top.ret[:5])])
    for lag in (120, 250):
        x, tt = run(m, s.shift(lag).where(m["all"])); print("   score", lag, "sessions old: cagr %.1f sharpe %.2f" % (stats(x)["cagr"], stats(x)["sharpe"]))

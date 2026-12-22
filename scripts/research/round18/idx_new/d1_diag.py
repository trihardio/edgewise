"""After the one read: diagnostics only, nothing is chosen or changed from here. What carries F2, how concentrated, and how sure."""
import json, math
from scipy.stats import norm
from book import *
END = pd.Timestamp("2026-12-12"); m = load(END); f = facts(m, END); idx = m["TR"].index; bull, bear = m["bull"], m["bear"]; TIER = m["ret"].where(m["all"].shift(2).fillna(False).astype(bool)).mean(axis=1)
W = {"design": (None, SEAL), "sealed": (SEAL, None)}
def cut(e, w): a, b = W[w]; r = e.pct_change().dropna(); return r[(r.index < b)] if w == "design" else r[r.index >= a]
sh = lambda r: r.mean() / r.std() * 245 ** .5
print("== parts: each window started fresh")
for nm, ks in (("SUE", ["sue"]), ("EP", ["ep"]), ("HI only", ["dist52"]), ("SUE+EP", ["sue", "ep"]), ("F2", ["sue", "ep", "dist52"])):
    s = score(m, f, ks, "all"); s = s.where(f["sue"].notna() & f["ep"].notna())                    # same eligible names for every part
    for w in W:
        s2 = s[s.index < SEAL] if w == "design" else s; mm = {k: (v[v.index < SEAL] if w == "design" and isinstance(v, (pd.DataFrame, pd.Series)) else v) for k, v in m.items()}
        e, t = run(mm, s2, start=W[w][0]); r = e.pct_change().dropna(); x = r - TIER.reindex(r.index); a = stats(e, t); y = (1 + r).groupby(r.index.year).prod().sub(1).mul(100).round(0).astype(int).to_dict()
        print(f"{nm:8s}{w:7s} cagr {a['cagr']:6.1f} sharpe {a['sharpe']:.2f} dd {a['dd']:.1f} over tier {24500 * x.mean():.0f}%/yr t {x.mean() / x.std() * len(x) ** .5:.1f} not bull {24500 * r[~bull.reindex(r.index)].mean():+.0f} trade {a['mean_tr']:.1f}% win {a['win']:.0f}", y)
        if nm == "F2":
            q = t.groupby("code").ret.sum().sort_values(); keep = t[~t.code.isin(q.index[-max(1, math.ceil(.05 * len(q))):])]; los = t.ret[t.ret < 0]
            T = len(r); sr = r.mean() / r.std(); se = math.sqrt((1 - r.skew() * sr + (r.kurt() + 2) / 4 * sr ** 2) / (T - 1)); N = 43; z = (1 - .5772) * norm.ppf(1 - 1 / N) + .5772 * norm.ppf(1 - 1 / (N * math.e))
            print(f"   names {len(q)}, mean trade without best 5% of names {100 * keep.ret.mean():.1f}%, mean loser {100 * los.mean():.1f}%, mean trade / mean loser {t.ret.mean() / -los.mean():.2f}, break-even win {100 * -los.mean() / (-los.mean() + t.ret[t.ret > 0].mean()):.0f}%, worst {100 * t.ret.min():.0f}%, hold {np.median(t.o - t.i):.0f} sessions, daily t {sr * T ** .5:.2f}, best-of-{N} luck t {z:.2f}, deflated prob {norm.cdf((sr - z * se) / se):.2f}")
            qx = x.groupby(x.index.to_period("Q")).sum().mul(100).round(0).astype(int); print("   quarterly excess", {str(k): int(v) for k, v in qx.items()}); mo = (1 + r).groupby(r.index.to_period("M")).prod() - 1; print("   months positive %.0f%%, worst month %.1f%%" % (100 * (mo > 0).mean(), 100 * mo.min()))
F = json.load(open(ROOT / "data/results/research/idx_round12/filings.json")); P = {3: "tw1", 6: "tw2", 9: "tw3", 12: "audit"}; tot = late = 0
for fn in sorted(glob.glob(str(HERE / "cache/ratio_202[56]*.parquet"))):
    ym = pd.Period(fn[-14:-10] + "-" + fn[-10:-8], "M"); u = idx[idx.to_period("M") == ym + 1]; q = pd.read_parquet(fn, columns=["code", "fsDate"]); q["d"] = pd.to_datetime(q.fsDate, errors="coerce")
    if len(u) < 10 or str(ym) == "2025-12": continue
    for c, d in zip(q.code, q.d):
        k = F.get(f"{c}|{d.year}|{P[d.month]}") if pd.notna(d) and d.month in P else None
        if k: tot += 1; late += pd.Timestamp(k) > u[9]
print("2025-26 statements", tot, "with last filing time after first use", late)
s = score(m, f, ["sue", "ep", "dist52"], "all"); print("last session", idx[-1].date(), "| next decision on the 10th session of the month; F2 top 15 at the last rebalance:", [idx[rebalance_days(idx)[-1]].date().isoformat()] + list(s.iloc[rebalance_days(idx)[-1]].dropna().sort_values(ascending=False).index[:15]))

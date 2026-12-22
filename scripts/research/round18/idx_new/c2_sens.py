"""Design sensitivity, nothing chosen here: statements used one month later; statements whose last filing time is after first use dropped;
no dividends; stocks traded Rp 2 bn+ a day; trades at the close two sessions after the decision."""
import json, xlib
from book import *
m = load(); idx = m["TR"].index; f = facts(m); K = {"F1 SUE+EP+ROE": ["sue", "ep", "roe"], "F2 SUE+EP+HI": ["sue", "ep", "dist52"]}
def show(nm, mm, ff, tier="all"):
    for k, v in K.items():
        s = score(mm, ff, v, tier); e, t = run(mm, s); a = stats(e, t); r = e.pct_change().dropna(); o = odd(r.index)
        x = (r - mm["ret"].where(mm["all"].shift(2).fillna(False).astype(bool)).mean(axis=1).reindex(r.index)); print(f"{nm:34s} {k:14s} cagr {a['cagr']:.1f} sharpe {a['sharpe']:.2f} dd {a['dd']:.1f} | over tier: ann {24500 * x.mean():.1f}% t {x.mean() / x.std() * len(x) ** .5:.1f} odd {24500 * x[o].mean():.0f} even {24500 * x[~o].mean():.0f}")
show("as designed", m, f)
g = dict(f);
for k in ("sue", "ep", "roe"): g[k] = f[k].shift(21)
show("statements one month later", m, g)
F = json.load(open(ROOT / "data/results/research/idx_round12/filings.json")); P = {3: "tw1", 6: "tw2", 9: "tw3", 12: "audit"}; mask = pd.DataFrame(False, idx, m["R"].columns)
for fn in sorted(glob.glob(str(HERE / "cache/ratio_2*.parquet"))):
    ym = pd.Period(fn[-14:-8][:4] + "-" + fn[-14:-8][4:], "M"); u = idx[idx.to_period("M") == ym + 1]; w = idx[idx.to_period("M") == ym + 2]
    if ym < pd.Period("2021-01") or len(u) < 10: continue
    q = pd.read_parquet(fn, columns=["code", "fsDate"]); q["d"] = pd.to_datetime(q.fsDate, errors="coerce")
    bad = [c for c, d in zip(q.code, q.d) if pd.notna(d) and d.month in P and (k := F.get(f"{c}|{d.year}|{P[d.month]}")) and pd.Timestamp(k) > u[9] and c in mask]
    mask.loc[u[9]:(w[8] if len(w) > 8 else idx[-1]), bad] = True
g = dict(f)
for k in ("sue", "ep", "roe"): g[k] = f[k].where(~mask)
show("late or amended filings dropped", m, g)
n = dict(m); Pf = m["P"].ffill(limit=60); n["TR"] = Pf; show("no dividends", n, f)
n = dict(m); n["b2"] = m["all"] & (m["v20"] >= 2e9); show("Rp 2 bn+ a day", n, f, "b2")
n = dict(m);
for k in ("TR", "R", "prev", "high", "low", "volume"): n[k] = m[k].shift(-1)
show("filled one session later", n, f)

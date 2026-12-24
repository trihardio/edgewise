"""1. The claim: rolling yearly choice of the state file, single Rp 100 million accounts, file sizing and ten slots. 2. Yearly choice of the two
crypto short files. 3. One row per rule file for the report (data/table.json)."""
import itertools

from idx_grid import *  # noqa: F403

f = lambda s, p=242: {k: round(float(v), 2) for k, v in stats(s, p).items()}; Y = lambda s: {y: round(float(v), 1) for y, v in years(s).items()}
def green(s): s = s["2013":] if s.index[0].year < 2013 else s; w = lambda q: round(100 * float((s.groupby(s.index.to_period(q)).apply(lambda x: (1 + x).prod() - 1) > 0).mean())); return dict(days=round(100 * float((s > 0).mean())), days_invested=round(100 * float((s[s != 0] > 0).mean())), weeks=w("W"), months=w("M"), worst_day=round(100 * float(s.min()), 1), worst=str(s.idxmin().date()))  # noqa: E302, E704
if __name__ == "__main__" and "idx" in sys.argv:
    m = panel(); T = Table(m); g, X, a14, S = prepare(m); z = exit_lines(m); C = m["C"].to_numpy(float); Cf = m["C"].ffill(); hi = Cf.rolling(250, min_periods=250).max().to_numpy(float); r5 = (Cf / Cf.shift(5) - 1).to_numpy(float); trend = (z["ma50"] > z["ma200"]) & (C > z["ma50"]) & (r5 < .2)
    plain = dict(tstop=None, soft=None, be=None, parts=[], locks=[], trail=None, stp=None); names = list(itertools.product(["none", "notbear", "br40", "br50"], [1., 2., 3., 4.], [.9, .95], EXITS[2:4])); sh = lambda q: np.nan_to_num(q.mean(0) / np.where(q.std(0) > 0, q.std(0), np.inf) * 242 ** .5)
    TR = [trades(T, dict(ent=trend & (C >= n[2] * hi) & (S > n[1]) & g[n[0]][:, None], xl=X[n[3]][0], sd=X[n[3]][1] * a14), plain, every=True) for n in names]
    for nm, kw in (("file sizing 2% / 10%", dict(risk=.02, wmax=.1)), ("ten slots of 10%", dict(slots=10, wmax=.1, risk=9.)), ("paper bot sizing 1% / 20%", dict(risk=.01, wmax=.2))):
        R = [np.array([account(T, t, seed=i, **kw).to_numpy() for t in TR]).T for i in range(7)]; dd = T.days[T.days >= "2010-01-01"]; yr = dd.year.to_numpy(); M = sum(R) / 7; pk = {y: int(sh(M[yr < y]).argmax()) for y in range(2013, 2028)}
        ch = [pd.Series(np.concatenate([r[yr == y, pk[y]] for y in range(2013, 2027)]), dd[yr >= 2013], name="ret") for r in R]; o = np.argsort([f(s)["cagr"] for s in ch]); s = ch[o[3]]; print(nm, "| rolling, 7 single accounts", sorted(f(q)["cagr"] for q in ch), "| median one", f(s), "2022 on", f(s["2022":]), Y(s), "| without 2025", f(s[s.index.year != 2025]), "| green", green(s), "| version for", {y: names[p] for y, p in pk.items() if y in (2013, 2018, 2023, 2026, 2027)}, flush=True)
        if nm.startswith("file"): s.rename_axis("date").to_csv(HERE / "returns_year_high_leaders.csv"); n_ = pk[2026]; r = [account(T, trades(T, dict(ent=trend & (C >= names[n_][2] * hi) & (S > names[n_][1]) & g[names[n_][0]][:, None], xl=X[names[n_][3]][0], sd=X[names[n_][3]][1] * a14), plain, every=True, cost=c_), seed=1, **kw)["2013":] for c_ in (1., 2., 3.)]; print("   costs x1, x2, x3:", [f(q) for q in r])
        d = s.to_numpy(); rg = np.random.default_rng(0); B = np.array([np.concatenate([d[a:a + 60] for a in rg.integers(0, len(d) - 60, 20)]) for _ in range(2000)]); e = np.cumprod(1 + B, 1); print("   five years ahead from its own 60-day blocks: ever half under a peak", round(100 * float(((e / np.maximum.accumulate(e, 1)).min(1) < .5).mean()), 1), "% | median a year", round(100 * float(np.median(e[:, -1]) ** (242 / 1200) - 1), 1), "| loses money", round(100 * float((e[:, -1] < 1).mean()), 1), "%", flush=True)
if __name__ == "__main__" and "short" in sys.argv:
    for w, y0 in (("delist", 2024), ("listing", 2023)):
        R = pd.read_parquet(DATA / f"base_{w}.parquet").fillna(0); yr = R.index.year; sh = lambda q: (q.mean() / q.std()).fillna(0); pk = {y: sh(R[yr < y]).idxmax() for y in range(y0, 2028)}; s = pd.concat([R.loc[yr == y, pk[y]] for y in range(y0, 2027)]); b = R["file"][yr >= y0]
        print(w, "rolling", f(s, 365), Y(s), "| file on the same days", f(b, 365), Y(b), "| picks", pk, "| green", green(s)); s.index = s.index.tz_localize(None); s.rename("ret").rename_axis("date").to_csv(HERE / f"returns_{w}_rolling.csv")
        print("   every version on those days:", {c: (f(R[c][yr >= y0], 365)["cagr"], f(R[c][yr >= y0], 365)["sh"]) for c in R})

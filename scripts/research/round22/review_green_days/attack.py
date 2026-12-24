"""Attacks on the three accounts. Arg: which part (fixed, early, size, drift, stress, random, plan). Everything uses own code; books in dollars, Filing Drift and IDX books from round 22's repaired files where 'fixed' is used."""
import sys, warnings; warnings.filterwarnings("ignore")
from var import *
NAKED = {"listing1", "kick"}; ASIA = {"myq", "hkq", "sgq"}
FX1, FX2 = P["F1"], P["F2"]


def fixed_panels():
    f = D / "S1.parquet"
    if not f.exists(): swap(FX1, 1).to_parquet(f); swap(FX2, 2).to_parquet(D / "S2.parquet")
    return pd.read_parquet(f), pd.read_parquet(D / "S2.parquet")


def drift(R, W, a, start="2022-01-01", end="2026-11-30", cost=1):
    """Books are not reset to their units every day: each runs on its own money inside the month and is brought back on the 1st, and every correction is paid for (0.1%, IDX 0.4%, times cost)."""
    U = W.rolling(12).mean().loc[start:end]; ns = list(U.columns); pl = np.array([T.pl[n] for n in ns]); lev = np.array([max(T.g[n], 1.) if T.pl[n] == "cr" else 1. for n in ns]); fee = np.where(pl == "id", .004, .001) * lev; us = pl == "us"; out = []; prev = None; tot = 1.; c = money_per_unit(ns, a)
    for d, w in U.iterrows():
        w = w.to_numpy(); X = R.loc[d:min(d + pd.offsets.MonthEnd(0), pd.Timestamp(end)), ns].fillna(0); x = X.to_numpy() - np.where(us, .055 / 365 * (1 - c), 0) * (a["us"] > 1); g = np.cumprod(1 + x, 0) * w; eq = 1 + g.sum(1) - w.sum()
        if prev is not None: eq = eq * (1 - cost * (np.abs(w - prev) * fee).sum())
        out.append(pd.Series(tot * eq, X.index)); tot = out[-1].iloc[-1]; prev = g[-1] / eq[-1] * 1.
    x = pd.concat(out); return x / x.shift(1).fillna(1.) - 1


def line(tag, r): g = green(r); print(f"{tag:58s} {g['yr']:5.1f} sr {g['sr']:.2f} (months {g['srm']:.2f}) fall {g['dd']:4.1f} green {g['d']:.1f}/{g['w']:.1f}/{g['m']:.1f} wm {g['wm']:.1f} exb {g['exb']:.1f} [{g['years']}]", flush=True)


part = sys.argv[1]
if part == "fixed":                             # the corrected accounts: dollars, repaired books, and a hedged list that holds only books that are long against short
    S1, S2 = fixed_panels(); hd = LABH - NAKED
    for tag, pool in (("fixed", set(POOL)), ("fixed, no Asia outside IDX", set(POOL) - ASIA)):
        raw = raw_months(S2, pool, hd); pd.to_pickle(raw, D / f"raw_{'fixed' if tag == 'fixed' else 'noasia'}.pkl")
        for n, a in ACC.items():
            W = W_of(raw, a, pool); W.to_pickle(D / f"W_{'fixed' if tag == 'fixed' else 'noasia'}_{n}.pkl")
            for c, R in ((1, S1), (2, S2)):
                r = run(R, W, a, cost=c); line(f"{tag} {n} {c}x", r)
                if tag == "fixed": r.rename("ret").to_csv(H / (f"returns_{n}_corrected.csv" if c == 1 else f"data/returns_{n}_corrected_2x.csv"), index_label="date", float_format="%.8f")
if part == "paper":                             # only books that have a paper account today (config/paper_books.yaml). Flow Book and New Listing Short of round 18 may stand in until 2022 is over, when their successors have a year of history
    S1, S2 = fixed_panels(); OFF = ASIA | {"tcarry", "macro", "six", "reportv", "slowidr", "slowusd", "btc4", "drain", "etf", "voteplus", "listing1", "flow1"}; hd = LABH - NAKED
    for tag, pool, no in (("on paper", set(POOL) - OFF, set()), ("on paper, less the books round 20 would not hold", set(POOL) - OFF, {"kick", "prize", "paper"})):
        raw = raw_months(S2, (pool - no) | {"flow1", "listing1"}, hd, last="2022-12-01") | raw_months(S2, pool - no, hd, first="2023-01-01"); pd.to_pickle(raw, D / f"raw_paper{len(no)}.pkl")
        for n, a in ACC.items():
            W = W_of(raw, a, (pool - no) | {"flow1", "listing1"}); W.to_pickle(D / f"W_paper{len(no)}_{n}.pkl")
            for c, R in ((1, S1), (2, S2)): r = run(R, W, a, cost=c); line(f"{tag} {n} {c}x", r); r.rename("ret").to_csv(D / f"r_paper{len(no)}_{n}_{c}x.csv", index_label="date", float_format="%.8f")
            print("     units December 2026", W.iloc[-12:].mean().sort_values(ascending=False).head(12).round(3).to_dict())
if part == "early":                             # the same procedure in years the lab never shows; IDX, US and Asia books only, because crypto books start in 2020 or later
    raw = raw_months(FX2, set(POOL), LABH, "2012-01-01", "2020-12-01"); more = pd.read_pickle(D / "raw_dollars.pkl"); raw |= {k: v for k, v in more.items() if k.year == 2021}
    for n, a in ACC.items():
        W = W_of(raw, a, POOL)
        for c, R in ((1, FX1), (2, FX2)): line(f"2013-2021 {n} {c}x", run(R, W, a, "2013-01-01", "2021-12-31", c)); line(f"   2017-2021 {n} {c}x", run(R, W, a, "2017-01-01", "2021-12-31", c))
        print("   units mid 2018", W.loc["2017-07":"2018-06"].mean().sort_values(ascending=False).head(6).round(2).to_dict())
    print("one book alone, Sharpe over cash at 2x costs, 5-day blocks: before 2022 | since 2022")
    for n in sorted(POOL):
        s = FX2[n].dropna(); b, k = s[:"2021-12-31"], s["2022":"2026-11-30"]; q = lambda z: (z.mean() * 365 - (0 if T.pl[n] == "cr" else CASH)) / (z.rolling(5).sum().std() * 73 ** .5)
        if len(b) > 1000: print(f"{n:9s} {len(b)/365:4.1f}y {q(b):5.2f} | {q(k):5.2f}   mean {100*b.mean()*365:5.1f} | {100*k.mean()*365:5.1f}")
if part == "size":                              # what fits a $50,000 account: every month only the books that get $500 or $1,000, their place's money shared among them
    S1, S2 = fixed_panels()
    for n, a in ACC.items():
        W = pd.read_pickle(D / f"W_noasia_{n}.pkl"); U = W.rolling(12).mean().dropna(); c = pd.Series(money_per_unit(list(U), a), U.columns); M = U * c; pl = T.pl[U.columns]
        for tag, lo, top in (("all", 0, 99), ("$500 and up", .01, 99), ("$1,000 and up", .02, 99), ("best 12 by money", 0, 12), ("best 6 by money", 0, 6)):
            K = M.where((M >= lo) & (M.rank(axis=1, ascending=False) <= top), 0.)
            for p in ("cr", "id", "us"): k = pl[pl == p].index; K[k] = K[k].mul((M[k].sum(axis=1) / K[k].sum(axis=1).replace(0, np.nan)).fillna(0), axis=0)
            K = K.clip(upper=.35); K["kick"] = K["kick"].clip(upper=.1 * c["kick"]); V = K / c
            for cst, R in ((1, S1), (2, S2)): line(f"{n}, {tag}, {(K.loc['2022':] > 0).sum(axis=1).mean():.0f} books {cst}x", run(R, V, a, cost=cst, hold=1))
if part == "drift":
    S1, S2 = fixed_panels()
    for n, a in ACC.items():
        W = pd.read_pickle(D / f"W_fixed_{n}.pkl")
        for c, R in ((1, S1), (2, S2)): line(f"{n}, no free daily reset {c}x", drift(R, W, a, cost=c))
if part == "stress":
    S1, S2 = fixed_panels(); f = S1.fasth; b, k = f["2016":"2021-12-31"].mean() * 365, f["2022":"2026-11-30"].mean() * 365; print("hedged Filing Drift, mean a year: 2016-21", round(100 * b, 1), "2022-26", round(100 * k, 1), "Sharpe", round(f["2016":"2021-12-31"].mean() / f["2016":"2021-12-31"].std() * 365 ** .5, 2), round(f["2022":].mean() / f["2022":].std() * 365 ** .5, 2))
    for n, a in ACC.items():
        W = pd.read_pickle(D / f"W_fixed_{n}.pkl"); U = W.rolling(12).mean().loc["2022":"2026-11-30"].mean(); print(n, "mean units of Filing Drift", round(U.fasth, 3))
        for c, R in ((1, S1), (2, S2)):
            Z = R.copy(); on = Z.fasth["2022":] != 0; Z.loc["2022":, "fasth"] = Z.fasth["2022":] - on * (k - b) / 365 / on.mean(); line(f"{n}, Filing Drift at its 2016-21 pace {c}x", run(Z, W, a, cost=c))
            Z = R.copy(); m = Z["2022":"2026-11-30"].mean(); base = pd.Series({q: 0. if T.pl[q] == "cr" else CASH / 365 for q in Z}); x = Z.loc["2022":]; Z.loc["2022":] = x - (x != 0) * ((m - base).clip(lower=0) / 2 / (x != 0).mean()); line(f"{n}, every book keeps half of what it beat cash by {c}x", run(Z, W, a, cost=c))
            r = run(R, W, a, cost=c); rng = np.random.default_rng(1); v = r.to_numpy(); L = 42; q = []
            for _ in range(2000): i = (rng.integers(0, len(v), len(v) // L + 1)[:, None] + np.arange(L)).ravel()[:len(v)] % len(v); z = v[i]; q.append((z.mean() / z.std() * 365 ** .5, 100 * (np.prod(1 + z) ** (365 / len(z)) - 1)))
            print("    resampled in blocks of 42 days, 5% / 95%: Sharpe", np.percentile([x[0] for x in q], [5, 95]).round(2), "a year", np.percentile([x[1] for x in q], [5, 95]).round(1))
        print(f"    December 2026, 1 to 20, own units, normal costs, all books with figures: {100*float((S1.loc['2026-12-01':'2026-12-20', W.columns].fillna(0) @ W.rolling(12).mean().loc['2026-12-01']).sum()):+.2f}%")
if part == "random":                            # does hiring by past Sharpe matter: 24 random books that are a year old, same weights and money rules, drawn each January
    S1, S2 = fixed_panels(); rng = np.random.default_rng(5); Cs, ok = {}, {}
    for y in range(2022, 2027): h = S2[sorted(POOL)].loc[:f"{y-1}-12-31"]; ok[y] = [q for q in h if h[q].notna().sum() >= 365]; X = h[ok[y]].apply(lambda s: s.dropna().rolling(5).sum()); Cs[y] = X.cov(min_periods=200) * 73
    for n in ("greenest", "richest"):
        a = ACC[n]; res = []
        for _ in range(150):
            o = {}
            for y in range(2022, 2027):
                ns = list(rng.choice(ok[y], min(24, len(ok[y])), replace=False)); v = Cs[y].loc[ns, ns].to_numpy(); s = np.sqrt(np.diag(v)); K = .7 * np.nan_to_num(v / np.outer(s, s)); np.fill_diagonal(K, 1.); e, V = np.linalg.eigh(K); K = (V * np.maximum(e, .02)) @ V.T; s = np.maximum(s, .03); C = K * np.outer(s, s); c = money_per_unit(ns, a)
                o[pd.Timestamp(f"{y}-01-01")] = pd.concat([pd.Series(fit({"erc": lambda: erc(C), "mv": lambda: minvar(C), "eq": lambda: 1 / c, "sq": lambda: 1 / c / s ** .5}[r](), ns, a)[0], ns) for r in a["rec"]], axis=1).mean(axis=1)
            W = pd.DataFrame(o).T.reindex(columns=sorted(POOL)).fillna(0); g = green(run(S2, W, a, cost=2, hold=1)); res.append((g["yr"], g["sr"], g["d"], g["w"], g["m"], g["dd"]))
        q = np.percentile(res, [5, 50, 95], axis=0).round(2); print(n, "150 random accounts, 2x costs, 5/50/95%: a year", q[:, 0], "Sharpe", q[:, 1], "days", q[:, 2], "weeks", q[:, 3], "months", q[:, 4], "fall", q[:, 5], flush=True)
if part == "plan":                              # what is left after the round's own cut for luck, computed again: lowest of three figures a book, times the units of January 2027
    S1, _ = fixed_panels(); U = pd.read_csv(G22 / "green_days/units_2027.csv", index_col=0)
    r = S1[:"2026-11-30"]; yrs = r.notna().sum() / 365; m = r.mean() * 365; m5 = r["2022":].mean() * 365; mu = np.minimum(m, m5); vol = r.rolling(5).sum().std() * 73 ** .5
    pl = pd.Series({}, dtype=float)
    for q in U.index: base = 0 if T.pl[q] == "cr" else CASH; a = base + (mu[q] - base) * yrs[q] / (yrs[q] + 2) * T.h[q] if mu[q] > base else mu[q]; b = m[q] - 1.75 * vol[q] / yrs[q] ** .5; c = T.exp[q] / 100 if pd.notna(T.exp[q]) else 9.; pl[q] = min(a, b, c)
    CR = dict(flow1=.27, flow2=.27, flowv=.27, listing2=.46, lean=.28, leanv=.28, leanokx=.28, picker=.37, reopen=.14, calmbull=.35, btc4=.17, six=.28, shared=.22)
    for n in ("greenest", "balanced", "richest"):
        u = U[n]; us = u[[q for q in u.index if T.pl[q] == "us"]].sum(); fin = 0 if n == "greenest" else us * (1 - 1 / 1.5) * .055; a = ACC[n]; cr = [q for q in u.index if T.pl[q] == "cr"]; crm = float((u[cr] * money_per_unit(cr, a)).sum()); loss = float(sum(u[q] * CR.get(q, .3) for q in cr))
        print(n, "planned growth", round(100 * float((u * pl).sum() - fin), 1), "% a year; tested mean of the same units since 2022", round(100 * float((u * m5[u.index]).sum() - fin), 1), "; money on exchanges", round(100 * crm, 1), "% ; crash", round(100 * loss, 1), "% of the account =", round(100 * loss / crm), "% of the exchange money; biggest shares of the plan", (u * pl).sort_values(ascending=False).head(5).mul(100).round(2).to_dict())
if part == "strict":                            # as "paper", without the two round 18 stand-ins: nothing but books that have a paper account today, in every year
    S1, S2 = fixed_panels(); pool = set(POOL) - ASIA - {"tcarry", "macro", "six", "reportv", "slowidr", "slowusd", "btc4", "drain", "etf", "voteplus", "listing1", "flow1"}
    for tag, no in (("strict", set()), ("strict, less kick, prize, paper sellers", {"kick", "prize", "paper"})):
        raw = raw_months(S2, pool - no, LABH - NAKED)
        for n, a in ACC.items():
            W = W_of(raw, a, pool - no)
            for c, R in ((1, S1), (2, S2)): line(f"{tag} {n} {c}x", run(R, W, a, cost=c))
            u = W.rolling(12).mean().loc["2022-06-01"]; print("     June 2022 units", u.sort_values(ascending=False).head(8).round(3).to_dict(), "December 2026", round(100 * float((S1.loc["2026-12-01":"2026-12-20", W.columns].fillna(0) @ W.rolling(12).mean().loc["2026-12-01"]).sum()), 2), "%")
if part == "save":                              # daily returns and next month's units of the version that can be run: books with a paper account today, less the three round 20 would not hold
    S1, S2 = fixed_panels(); pool = set(POOL) - ASIA - {"tcarry", "macro", "six", "reportv", "slowidr", "slowusd", "btc4", "drain", "etf", "voteplus", "listing1", "flow1", "kick", "prize", "paper"}; raw = raw_months(S2, pool, LABH - NAKED, last="2027-01-01"); o = {}
    for n, a in ACC.items():
        W = W_of(raw, a, pool); u = W.iloc[-12:].mean(); u = u[u > .001]; o[n] = u; o[n + ", % of money"] = 100 * u * pd.Series(money_per_unit(list(u.index), a), u.index)
        for c, R in ((1, S1), (2, S2)): r = run(R, W, a, cost=c); r.rename("ret").to_csv(H / (f"returns_{n}_on_paper.csv" if c == 1 else f"data/returns_{n}_on_paper_2x.csv"), index_label="date", float_format="%.8f"); line(f"{n} on paper {c}x", r)
        L = pd.read_csv(G22 / f"green_days/returns_{n}.csv", index_col=0, parse_dates=True).ret; print("    daily correlation with the lab", round(float(np.corrcoef(run(S1, W, a), L)[0, 1]), 3), "money used", round(float(o[n + ", % of money"].sum()), 1))
    t = pd.DataFrame(o).fillna(0).sort_values("greenest", ascending=False).round(4); t.rename_axis("book").to_csv(H / "units_2027_on_paper.csv"); print(t.head(14).to_string())

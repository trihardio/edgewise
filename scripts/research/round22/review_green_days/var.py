"""Second step: the same own code (rb.py) with the lab's lists of books, then one change at a time. Args: names of the variants to run (default all)."""
import sys, functools
from rb import *
G22 = H.parent; RS = H.parents[1]
BAD, SOLD = {"insider", "mlbook", "lockup"}, {"volopt", "asone", "calmnot"}
POOL = set(T.index) - {"twmain", "twtpex", "twpub", "phys", "grain", "farm", "carry", "carry3", "crashnet", "cascade", "pickerv"} - BAD - SOLD
LABH = {"fasth", "flow1", "flow2", "flowv", "shared", "picker", "lean", "leanv", "leanokx", "six", "miner", "teamexit", "kick", "paper", "unlock", "listing1", "listing2", "upgrade", "prize", "venue", "reopen"}
P = {k: pd.read_parquet(D / f"{k}.parquet") for k in ("P1", "P2", "F1", "F2")}
fl = pd.read_parquet(RS / "round21/review_portfolio/Rc.parquet", columns=["flowlist"]).flowlist
for q in P.values(): k = q.index > q.flowv.last_valid_index(); q.loc[k, "flowv"] = fl.reindex(q.index)[k]


def swap(q, cost):
    """Books replaced by better measured versions of the same book: Filing Drift hedged on the repaired US table with the measured cost of the IWM short and 10 bps worse opening fills, IDX books on the table with its dead companies."""
    from pan import one, fx
    q = q.copy(); f = pd.read_csv(G22 / "us_books_2/returns_filing_drift_paper_base_hedged.csv"); s = pd.Series(f.iloc[:, 1].to_numpy(float), pd.to_datetime(f.iloc[:, 0])).fillna(0); s = s.reindex(pd.date_range(s.index[0], s.index[-1])).fillna(0); on = s != 0; s = s - on * (.009 + (.064 if cost == 2 else 0)) / 365 / on.mean(); q["fasth"] = s.reindex(q.index)
    F = fx()["IDR"]
    for n, file in dict(idx9="nine_do_not_hold", vote="vote_book", nthree="neural_three", nrank="neural_rank", leaders="52w_leaders", pyramid="leaders_five", state="trend_state", rescue="rescue_pool").items():
        d = pd.read_csv(G22 / f"idx_dead/returns_{file}_repaired.csv"); s = pd.Series(d.iloc[:, 1].to_numpy(float), pd.to_datetime(d.iloc[:, 0])).fillna(0); s = s.reindex(pd.date_range(s.index[0], s.index[-1])).fillna(0)
        if cost == 2: g = np.log1p(one(T.file[n])).mean() * 365; k = g - np.log1p(T.c2[n] / 100) if pd.notna(T.c2[n]) else .3 * g; on = s != 0; s = s - on * max(0, k) / 365 / on.mean()
        q[n] = ((1 + s) * (1 + F.reindex(s.index).fillna(0)) - 1).reindex(q.index)
    return q


def raw_months(R2, pool, hedged, first="2021-01-01", last="2026-12-01"):
    """{day: [(names, 5-day vol, erc, minvar)]} for the six menus, from earlier days only."""
    o = {}
    for d in pd.date_range(first, last, freq="MS"):
        h2 = R2.loc[:d - pd.Timedelta(days=1)]; L = []
        for only in (pool, pool & hedged):
            big = menu(h2, only, 45); S = h2[big].apply(lambda s: s.dropna().rolling(5).sum()); C0 = S.cov(min_periods=200) * 73
            for size in (12, 24, 45):
                ns = big[:size]
                if not ns or (size > 12 and len(big) <= size // 2): L.append(L[-1] if ns else None); continue
                v = C0.loc[ns, ns].to_numpy(); s = np.sqrt(np.diag(v)); K = .7 * np.nan_to_num(v / np.outer(s, s)); np.fill_diagonal(K, 1.); e, V = np.linalg.eigh(K); K = (V * np.maximum(e, .02)) @ V.T; s = np.maximum(s, .03); C = K * np.outer(s, s); L.append((ns, s, erc(C), minvar(C)))
        o[d] = L
    return o


def W_of(raw, a, pool, lists=(0, 1), book=.35):
    o = {}
    for d, L in raw.items():
        z = []
        for i, q in enumerate(L):
            if q is None or i // 3 not in lists: continue
            ns, s, e, m = q; c = money_per_unit(ns, a)
            for r in a["rec"]: z.append(pd.Series(fit({"erc": e, "mv": m, "eq": 1 / c, "sq": 1 / c / s ** .5}[r], ns, a, book)[0], ns))
        o[d] = pd.concat(z, axis=1).reindex(sorted(pool)).fillna(0).mean(axis=1) if z else pd.Series(0., sorted(pool))
    return pd.DataFrame(o).T


def both(tag, W, a, R1, R2, **k):
    g1, g2 = green(run(R1, W, a, cost=1, **k)), green(run(R2, W, a, cost=2, **k)); f = lambda g: f"{g['yr']:5.1f} sr {g['sr']:.2f} (months {g['srm']:.2f}) fall {g['dd']:4.1f} green {g['d']:.1f}/{g['w']:.1f}/{g['m']:.1f} exb {g['exb']:.1f} [{g['years']}]"
    print(f"{tag:44s} 1x {f(g1)}\n{'':44s} 2x {f(g2)}", flush=True)


if __name__ == "__main__":
    want = sys.argv[1:] or ["lab", "dollars", "naked", "review", "nofd", "lists", "swap", "score1x"]
    for v in want:
        pool, hd, R1, R2 = set(POOL), set(LABH), P["F1"], P["F2"]
        if v == "lab": R1, R2 = P["P1"], P["P2"]
        if v == "naked": hd -= {"listing1"}
        if v == "review": pool |= BAD | {"asone"}; hd |= {"mlbook", "lockup"}
        if v == "nofd": pool -= {"fasth", "fast", "filing"}
        if v == "swap": R1, R2 = swap(R1, 1), swap(R2, 2)
        raw = raw_months(R1 if v == "score1x" else R2, pool, hd); pd.to_pickle(raw, D / f"raw_{v}.pkl")
        for n, a in ACC.items():
            W = W_of(raw, a, pool); W.to_pickle(D / f"W_{v}_{n}.pkl"); both(f"{v} {n}", W, a, R1, R2)
            for c, R in ((1, R1), (2, R2)): run(R, W, a, cost=c).rename("ret").to_csv(D / f"r_{v}_{n}_{c}x.csv", index_label="date")
            if v == "lab": L = pd.read_csv(G22 / f"green_days/returns_{n}.csv", index_col=0, parse_dates=True).ret; print("    correlation with the lab's file", round(float(np.corrcoef(run(R1, W, a), L)[0, 1]), 4)); u = W.iloc[-12:].mean(); print("    units held in December 2026", u.sort_values(ascending=False).head(12).round(3).to_dict())
            if v == "lists": both(f"  only the list of all books, {n}", W_of(raw, a, pool, (0,)), a, R1, R2); both(f"  only the hedged list, {n}", W_of(raw, a, pool, (1,)), a, R1, R2)

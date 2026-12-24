"""Round 21 portfolio lab. Round 20's simulator (../../round20/portfolio/mix.py) with the round 21 books added and the round 20 reviewer's corrections to the forward paths built in.

RULES WRITTEN BEFORE ANY COMBINATION WAS RUN (2026-12-24, 13:07)
Books    survivors_1300.json with the reviewers' corrected returns. Labs still in review enter as "pending": measured, never funded.
Same bet Weekly correlation of 0.7 or more with a book on paper. A same bet may only REPLACE its twin.
Plan     Round 20's rule, unchanged: lowest of (a) cash + (mean - cash) x T/(T+2) x h, (b) mean less 1.75 standard errors, (c) the reviewer's number.
         One repair: round 20 shrank crypto books towards 4% cash per 1x. Perp positions earn no interest, so at 2x that planned money nobody pays. Crypto now shrinks towards 0, as in round 19.
In       A new book gets money only if it adds 0.5 points or more of planned growth at the same bad-case fall, its plan beats cash by 4 points, it has a year of history, its reviewer does not
         say "do not swap / do not fund", and it fits a $50,000 account. Everything else is named with the reason.
Weights  Round 20's: each January, earlier days only, equal risk, correlations halved, no book calmer than 8% a year. Money by place capped. Crypto positions at most 3x crypto money at the peak.
Forward  3-year paths, blocks of 42 days, 2016-26. Half of the crypto crash days also start 20 February to 31 March 2020 in the stock books. Books of one place share 80% of the error in their mean.
"""
import sys, json
from pathlib import Path
import numpy as np, pandas as pd
P = Path(__file__).resolve().parent; R21 = P.parent; sys.path.insert(0, str(R21.parent / "round20/portfolio"))
import mix as M
from mix import summ, chain, alloc, plan_table, pots, notional, PLACES, CASH, FIN, END
V = "../round21/review_"; L = "../round21/"
# file, place, peak gross per unit (crypto), h, 2x-cost return a year (reviewer), yearly drag not in the series, number the reviewer says to expect, currency
NEW21 = dict(
    voteplus=(V + "idx_fast_strength/returns_vote_book_plus_corrected.csv", "id", 0, .5, None, 0, None, "IDR"),
    idx9=(V + "vetoes/returns_idx_nine_books_corrected.csv", "id", 0, .4, 39.9, 0, None, "IDR"),
    reportv=(L + "idx_reports/returns_report_vote_book.csv", "id", 0, .4, 16.7, 0, 17, "IDR"),
    slowusd=(V + "slow_money/data/dollar.csv", "us", 0, .65, 9.9, 0, None, "USD"),
    slowidr=(V + "slow_money/data/rupiah_basket3off.csv", "id", 0, .5, 11.0, 0, None, "IDR"),
    btc4=(V + "slow_money/data/btc_allhistory.csv", "cr", 1., .3, 44.0, 0, None, "USD"),
    crowd=(L + "etf_flows/returns_crowd_clock.csv", "us", 0, .5, 14.5, 0, 14.5, "USD"),
    twpub=(V + "monthly_sales/returns_tw_sales_publication_corrected.csv", "us", 0, .6, 27.4, 0, 20, "TWD"),
    shared=(V + "one_account/returns_shared_coin_account_corrected.csv", "cr", 1.3, .5, 16.0, 0, None, "USD"),
    calmbull=(V + "calm_coins/returns_calm_in_bulls_corrected.csv", "cr", 1., .4, 5.4, 0, None, "USD"),
    flowv=("SPLICE:flow2:" + L + "vetoes/returns_flow_v2_with_do_not_hold_list.csv", "cr", 1.5, .75, 29.9, 0, None, "USD"),
    leanv=("SPLICE:lean:" + L + "vetoes/returns_big_money_lean_with_do_not_hold_list.csv", "cr", 1., .5, 37.0, 0, 21, "USD"),
    pickerv=("SPLICE:picker:" + L + "vetoes/returns_winner_picker_with_do_not_hold_list.csv", "cr", 1., .4, 23.0, 0, None, "USD"),
    leanokx=(V + "more_venues/returns_lean_okx_listed_rebuilt.csv", "cr", 1., .5, 56.1, 0, 20, "USD"),
    carry3=(V + "more_venues/returns_carry_third_per_exchange_rebuilt.csv", "cr", 1., .6, 10.0, 0, 9, "USD"),
    reopen=(V + "coin_calendar/returns_reopen_fade_corrected.csv", "cr", 2., .4, 10.9, 0, 10, "USD"),
    calmnot=(L + "index_options/returns_calm_not_asleep.csv", "us", 0, .5, 6.5, 0, None, "USD"),
    auction=(L + "calendar_money/returns_auction_clock.csv", "us", 0, .65, 6.3, 0, None, "USD"),
    grain=(L + "physical_weekly/returns_grain_flow.csv", "us", 0, .5, 8.0, -.04, 9, "USD"),                 # quoted above bills: bills added back
    farm=(V + "physical_weekly/returns_farm_suppliers_corrected.csv", "us", 0, .5, 8.0, -.04, None, "USD"))  # same
NEW21 |= dict(                                                          # reviewed at 13:08 and 13:12, after survivors_1300.json was written
    fast=(V + "filing_drift_2/returns_fast_corrected.csv", "us", 0, .5, 19.3, 0, None, "USD"),
    fasth=(V + "filing_drift_2/returns_fast_hedged_corrected.csv", "us", 0, .5, 17.3, 0, None, "USD"),
    myq=(V + "reachable_asia/returns_my_quality_corrected.csv", "us", 0, .5, 9.6, 0, None, "MYR"),
    hkq=(V + "reachable_asia/returns_hk_quality_corrected.csv", "us", 0, .5, 5.0, 0, None, "HKD"),
    sgq=(V + "reachable_asia/returns_sg_quality_corrected.csv", "us", 0, .4, 6.0, 0, 5, "SGD"))
PENDING = dict(six=(V + "hourly_miner/returns_six_corrected.csv", "cr", 1., .5, None, 0, None, "USD"))
ALL = M.S | NEW21 | PENDING; NAMES = list(ALL)
M.PL = pd.Series({n: ALL[n][1] for n in NAMES}); M.G = pd.Series({n: float(ALL[n][2]) for n in NAMES}); M.STAND |= {"flowv": "flow1"}
# lost per 1x at the worst prices of 2025-10-10. shared: c_crash.py. The do-not-hold lists are given no credit. Others: guesses from the same day's coin moves
M.CRASH |= dict(flowv=.27, leanv=.28, pickerv=.37, leanokx=.28, carry3=.05, reopen=.14, calmbull=.35, btc4=.17, six=.28, shared=.22)
CRASH, PL = M.CRASH, M.PL
BIG = {"twpub", "twmain", "twtpex", "grain", "farm", "phys"}             # needs about $90,000-100,000 or contracts too big for the account


def load(cost=1):
    x = M.load(cost); x1 = M.load(1) if cost == 2 else x; e = pd.read_csv(M.L19.H / "data/ecb.csv", usecols=["CURRENCY", "TIME_PERIOD", "OBS_VALUE"]).pivot(index="TIME_PERIOD", columns="CURRENCY", values="OBS_VALUE"); e.index = pd.to_datetime(e.index)
    f = {"IDR": M.fx().pct_change(), "TWD": M.twd().pct_change()} | {c: (e.USD / e[c]).reindex(pd.date_range(e.index[0], "2026-12-23")).ffill().pct_change() for c in ("MYR", "HKD", "SGD") if c in e}; o = {}
    for n, v in (NEW21 | PENDING).items():
        base, file = (v[0].split(":")[1:] if v[0].startswith("SPLICE") else (None, v[0])); d = pd.read_csv(R21.parent / "round19" / file)
        s = pd.Series(d.iloc[:, 1].to_numpy(float), pd.DatetimeIndex(pd.to_datetime(d.iloc[:, 0], utc=True, format="mixed")).tz_localize(None).normalize().as_unit("ns")); s = (1 + s.fillna(0)).groupby(level=0).prod() - 1
        ix = pd.date_range(s.index[0], s.index[-1]); s = s.reindex(ix).fillna(0.); drag = v[5]
        if cost == 2 and base is None: g = np.log1p(s).mean() * 365; drag += max(0, g - (np.log1p(v[4] / 100) if v[4] is not None else g * .7))
        s = s - drag / 365; c = f.get(v[7]); s = s if c is None else (1 + s) * (1 + c.reindex(ix).fillna(0)) - 1
        if cost == 2 and base: s = s + (x[base] - x1[base]).reindex(ix).fillna(0)       # the review: the list gains as much at 2x costs, so its book pays the same extra as the book without it
        o[n] = s if base is None else pd.concat([x[base].dropna().loc[:s.index[0] - pd.Timedelta(days=1)], s])
    return pd.concat([x, pd.DataFrame(o)], axis=1).sort_index()


def plan(R):
    S0 = dict(M.S); M.S.update(NEW21 | PENDING); n0 = M.N; M.N = NAMES
    try: T = plan_table(R[NAMES])
    finally: M.S.clear(); M.S.update(S0); M.N = n0
    k = T.place == "cr"; T.loc[k, "a"] = np.where(T["mean"] > 0, T["mean"] * T.years / (T.years + 2) * pd.Series({n: ALL[n][3] for n in NAMES}), T["mean"])[k]; T["plan"] = T[["a", "b", "c"]].min(axis=1); T["psr"] = (T.plan - CASH * ~k) / T.vol; return T


def forward(D, T, w, m, fu=1., case="plan", crash=.1, joint=.5, fail=.015, block=42, twin=.8, N=8000, days=1095, seed=7):
    """Round 20's paths with its reviewer's three corrections. twin: correlation of the errors in the planned means inside one place (0.3 between places)."""
    rng = np.random.default_rng(seed); b = list(w.index); pl = PL[b].to_numpy(); x = D[b].to_numpy(np.float32); x = x - x.mean(0); t = T.loc[b]; n = len(x)
    mu = t["mean"].to_numpy() if case == "tested" else t["plan"].to_numpy() if case == "plan" else np.where(pl == "cr", t["plan"] / 2, np.where(t["plan"] > CASH, CASH + (t["plan"] - CASH) / 2, t["plan"])).astype(float)
    new = rng.random((N, days)) < 1 / block; new[:, 0] = True; s = rng.integers(0, n, (N, days)); at = np.maximum.accumulate(np.where(new, np.arange(days), 0), 1); i = ((np.take_along_axis(s, at, 1) + np.arange(days) - at) % n).astype(np.int32); del new, s, at
    hit = rng.random((N, days)) < crash / 365; j = i.copy(); p0 = D.index.get_loc(pd.Timestamp("2020-02-20"))
    for a, d in zip(*np.nonzero(hit & (rng.random((N, days)) < joint))): k = min(41, days - d); j[a, d:d + k] = p0 + np.arange(k)
    loss = -min(1., sum(w[q] * CRASH.get(q, .3) for q in b if PL[q] == "cr") / max(m["cr"], 1e-9)); out = np.where(rng.random((N, 2)) < 1 - (1 - fail) ** 3, rng.integers(0, days, (N, 2)), days + 1)
    C = np.where(pl[:, None] == pl, twin, .3); np.fill_diagonal(C, 1.); Z = rng.standard_normal((N, len(b))) @ np.linalg.cholesky(C).T; mm = mu + (0 if case == "tested" else 1) * Z * (t["vol"] / np.sqrt(t["years"] + 2)).to_numpy()
    r3 = {}
    for p in PLACES:
        o = pl == p
        if m[p] <= 0: continue
        ww = w.to_numpy()[o] / m[p]; r = (x[:, o] @ ww.astype(np.float32))[i if p == "cr" else j] + (mm[:, o] @ ww / 365)[:, None].astype(np.float32) - ((fu - 1) * FIN / 365 if p == "us" else 0)
        if p == "cr" and case != "tested": r = np.where(hit, loss, r)
        r3[p] = np.maximum(r, -1).astype(np.float32)
    val = np.ones(N); W = np.empty((N, days), np.float32)
    for y in range(days // 365):
        s = slice(y * 365, (y + 1) * 365); tot = np.full((N, 365), 1 - m.sum())
        for p, r in r3.items():
            e = m[p] * np.cumprod(1 + r[:, s], 1)
            if p == "cr" and case != "tested":
                for k in (0, 1): e = e * np.where((out[:, k] // 365 == y)[:, None] & (np.arange(s.start, s.stop) >= out[:, k][:, None]), .5, 1.)
            tot = tot + e
        W[:, s] = val[:, None] * tot; val = W[:, s.stop - 1].astype(float)
    pk = np.maximum(np.maximum.accumulate(W, 1), 1); dd = 100 * (1 - W / pk).max(1); mo = np.column_stack([np.ones(N), W[:, 29::30]]); mr = 100 * (mo[:, 1:] / mo[:, :-1] - 1).min(1); g = 100 * (np.maximum(val, 1e-9) ** (1 / 3) - 1); q = lambda v, a: round(float(np.percentile(v, a)), 1)
    return dict(yr=q(g, 50), lo=q(g, 5), hi=q(g, 95), dd=q(dd, 50), dd_bad=q(dd, 95), wm=q(mr, 50), wm_bad=q(mr, 5), half=round(100 * float((dd >= 50).mean()), 1), down=round(100 * float((val < 1).mean()), 1), crash_day=round(100 * loss * m["cr"], 1))


R20A = ["flow2", "lean", "vote", "nthree", "engineA", "filing"]; R20M = ["flow2", "lean", "vote", "nthree", "engineA"]
C35, C40 = dict(cr=.35, id=.35, us=.4), dict(cr=.5, id=.4, us=.4)

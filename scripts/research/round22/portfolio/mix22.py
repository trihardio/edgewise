"""Round 22 portfolio lab: books, planned returns, weights, account simulator, forward paths. One simulator for old and new. It is round 21's (mix21.py with its reviewer's repairs), written out in one file.

RULES WRITTEN BEFORE ANY COMBINATION WAS RUN (2026-12-25, 00:41)
Books    All 33 claims with the reviewers' corrected returns, plus the books of rounds 19 to 21. IDX books of round 19 to 21 come from the table with its dead companies (idx_dead).
Pairs    A changed book is compared with its old version from the SAME simulator: pairs_idx.py and pairs_coin.py rerun the reviewers' engines, review_us_dead gives both forms of Filing Drift.
Now      A book counts now when its price source works and a paper account runs today (a change to a running account counts). Everything else is "later" and never enters the main accounts.
Family   One of each: Lean (five forms), Filing Drift (four), Vote Book (with Vote Plus, both Nine Books and New Three's voters), Neural Three, year-high (Leaders, Year-High Leaders), Report Day or Week,
         Venue Fade, Crash Net, Flow Book (with Flow Machine and the Shared Coin Account), Winner Picker. A weekly correlation of 0.7 or more also makes a twin.
Plan     Round 21's rule, unchanged. Lowest of (a) cash + (mean - cash) x T/(T+2) x h, mean = lower of all years and 2022-26, crypto shrinks to 0 and not to cash, (b) mean less 1.75 standard errors,
         (c) the number the reviewer says to expect (the middle of his range). h = hindsight factor, set here before any run. A new version of a book gets the h of its old version.
In       Adds 0.5 points or more of planned growth at the same bad-case fall, plan beats cash by 4 points, a year of history, a yearly chain, reviewer does not say "do not fund", fits $50,000.
Weights  Each January from earlier days only: equal risk, correlations halved, no book calmer than 8% a year. Caps by place. Crypto positions at most 3x the crypto money. Crash Net is never levered.
Forward  3-year paths in joint blocks of 42 days, 2016-26. Every path draws its own uncertain means. One crypto crash day in ten years at the worst prices of 10 October 2025 (Crash Net loses 53%), half of them start
         20 February to 31 March 2020 in the stock books. Each of two exchanges fails with 1.5% a year and takes half of the crypto money.
"""
import sys, warnings
from pathlib import Path
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
P = Path(__file__).resolve().parent; R22 = P.parent; RS = R22.parent; sys.path += [str(RS / "round21/portfolio"), str(RS / "round20/portfolio")]          # at the END: those folders also hold p1.py to p7.py, and importing one of them runs it
import mix21 as Q
from mix import erc, cov, fx, CASH, FIN, FLOOR, PLACES
from lib import stat
END = "2026-11-30"; V = "review_"; C35, C40 = dict(cr=.35, id=.35, us=.4), dict(cr=.5, id=.4, us=.4)
# file (or pairs table:column), place, peak gross per unit (crypto), h, 2x-cost return a year (None: a 2x series exists), yearly drag, number to expect, currency, now or later
NEW = dict(
    lean_hist=("pairs_lean:lean_old", "cr", 1., .5, None, 0, .21, "USD", "now"),                                             # the live rule from November 2023: past swings only
    lean_old=("pairs_lean:lean_old", "cr", 1., .5, None, 0, .21, "USD", "now"),                                              # the same from 1 July 2024, where the new forms start: equal length, equal cut for luck
    lean_all=("pairs_lean:lean_all", "cr", .75, .5, None, 0, .20, "USD", "now"),
    lean_two=("pairs_lean:lean_two", "cr", .9, .5, None, 0, .275, "USD", "now"),
    leanokx2=("pairs_lean:leanokx_old", "cr", 1., .5, None, 0, .20, "USD", "now"),
    crowdf=(V + "coin_books_2/returns_crowd_fade_rebuilt.csv", "cr", .95, .4, 33.5, 0, .20, "USD", "later"),
    gate=(V + "crypto_new/returns_gate_crowd_strict_rebuilt_lab_rounding.csv", "cr", .65, .4, 24.7, 0, .14, "USD", "later"),
    pickbook=("review_refill/returns_coin_pick_book_one_account.csv", "cr", 1., .5, 18.7, 0, .275, "USD", "later"),
    venue_old=("pairs_events:venue_old", "cr", 2., .6, 6.8, 0, None, "USD", "now"),
    venue_new=("returns_venue_fade_one_account.csv", "cr", 2., .6, 13.2, 0, None, "USD", "now"),                                # one account. The reviewed series was a mean of 128 pots refilled every night (vf_sim.py, M.mean(1)), which nobody can hold
    crash_old=("pairs_events:crash_old", "cr", 1., .6, 17.3, 0, .06, "USD", "now"),
    crash_new=("review_refill/returns_crash_net_384_reviewer_one_account.csv", "cr", 1., .6, 26.4, 0, .06, "USD", "now"),
    wsnap_new=(V + "wildcard/returns_weekend_snapback_new_exits_rebuilt.csv", "cr", 1., .4, None, 0, None, "USD", "now"),
    wsnap2=(V + "wildcard/returns_weekend_snapback_2_rebuilt.csv", "cr", 1., .4, None, 0, None, "USD", "later"),
    vote_old=("pairs_idx:vote_old", "id", 0, .5, None, 0, .222, "IDR", "now"),
    vote_new=("pairs_idx:vote_new", "id", 0, .5, None, 0, .213, "IDR", "now"),
    vote_new1=("pairs_idx:vote_new1", "id", 0, .5, None, 0, .233, "IDR", "now"),
    **{f"three_old{k}": (f"pairs_idx:three_old{k}", "id", 0, .5, None, 0, .278, "IDR", "now") for k in range(5)},
    three_new=("pairs_idx:three_new", "id", 0, .5, None, 0, .278, "IDR", "now"),
    leaders_r=("idx_dead/returns_52w_leaders_repaired.csv", "id", 0, .6, 25.5, 0, .20, "IDR", "now"),
    pyramid_r=("idx_dead/returns_leaders_five_repaired.csv", "id", 0, .5, 33.9, 0, .227, "IDR", "now"),
    nrank_r=("idx_dead/returns_neural_rank_repaired.csv", "id", 0, .65, 23.4, 0, .225, "IDR", "now"),
    state_r=("idx_dead/returns_trend_state_repaired.csv", "id", 0, .65, 11.8, 0, .10, "IDR", "now"),
    rescue_r=("idx_dead/returns_rescue_pool_repaired.csv", "id", 0, .5, 10.3, 0, .065, "IDR", "now"),
    nine_r=("idx_dead/returns_nine_books_repaired.csv", "id", 0, .4, 30.0, 0, .193, "IDR", "now"),
    ninelist_r=("idx_dead/returns_nine_do_not_hold_repaired.csv", "id", 0, .4, 35.0, 0, .264, "IDR", "now"),
    newthree=("review_refill/returns_new_three_one_account.csv", "id", 0, .5, 11.8, 0, .107, "IDR", "later"),
    yhl=(V + "rule_files/returns_year_high_leaders_corrected.csv", "id", 0, .5, 22.7, 0, .235, "IDR", "later"),
    nqday=(V + "nq_day/returns_nasdaq_day_book.csv", "us", 0, .6, 22.2, 0, .155, "USD", "later"),
    oap=(V + "ndx_stocks_in_play/returns_opening_auction_pairs_corrected.csv", "us", 0, .3, 7.8, 0, None, "USD", "later"),
    ovn=(V + "ndx_stocks_in_play/returns_overnight_auction_pairs_corrected.csv", "us", 0, .25, 5.4, 0, None, "USD", "later"),
    strongest=(V + "ndx_rotation/returns_strongest_few_corrected.csv", "us", 0, .4, 35.7, 0, None, "USD", "later"),
    scare=(V + "sure_calls/returns_after_a_scare_rebuild.csv", "us", 0, .5, 3.3, 0, None, "USD", "later"),
    cmix=("review_refill/returns_commodity_mix_no_curve_one_account.csv", "us", 0, .5, 8.0, -.04, .07, "USD", "later"),          # quoted over bills: bills added back, as for Grain Flow
    china=("review_refill/returns_china_commodity_ranks_one_account.csv", "us", 0, .4, 7.6, -.04, None, "USD", "later"),
    overlooked=("review_refill/returns_overlooked_results_hedged_one_account.csv", "us", 0, .5, 5.0, 0, .10, "USD", "later"),
    echo=(V + "ndx_earnings/returns_echo_rebuild.csv", "us", 0, .5, 7.2, 0, .105, "USD", "later"),
    notice=(V + "ndx_rules/returns_notice_night_corrected.csv", "us", 0, .5, 3.2, 0, None, "USD", "later"),
    thrown=(V + "ndx_rules/returns_thrown_out_rebuild.csv", "us", 0, .3, 20.0, 0, None, "USD", "later"),
    repday=(V + "us_books_2/returns_report_day_all_names_corrected.csv", "us", 0, .5, 5.1, 0, .124, "USD", "later"),
    repweek=("review_refill/returns_report_week_hedged_one_account.csv", "us", 0, .5, 7.0, 0, .11, "USD", "later"))
X2_DEAD = dict(paper_hedged=13.9, fresh_hedged=19.7, fresh=24.2)                                                              # 2x-cost returns of review_us_dead
FD = dict(fast_x=("fd1:l_h0", "us", 0, .5, 17.3, 0, None, "USD", "now"), fresh_x=("fd1:l_hL", "us", 0, .5, 24.1, 0, None, "USD", "now"))       # stand-ins until review_us_dead is ready
DEAD = R22 / "review_us_dead"; dead_in = lambda k: f"review_us_dead/returns_filing_drift_{k}_dead_in.csv"
READY = (DEAD / "report.md").exists() and (R22 / dead_in("fresh_hedged")).exists()                                                  # with the dead companies put back: nine-seed fit, old and new form from one simulator
if READY: FD |= {n: (dead_in(k), "us", 0, .5, X2_DEAD[k], 0, None, "USD", "now") for n, k in (("fast_d", "paper_hedged"), ("fresh_d", "fresh_hedged"), ("freshplain_d", "fresh"))}
R21 = dict(flowc=(None, "cr", 1.5, .75, 29.9, 0, None, "USD", "now"), leanc=(None, "cr", 1., .5, 37., 0, .21, "USD", "now"))       # round 21 reviewer's corrected list books
OLD = {n: (*v, "now") for n, v in Q.ALL.items() if n not in ("flowv", "leanv", "flowc", "leanc")}; ALL = OLD | R21 | NEW | FD; NAMES = list(ALL)
PL = pd.Series({n: ALL[n][1] for n in NAMES}); G = pd.Series({n: float(ALL[n][2]) for n in NAMES}); WHEN = pd.Series({n: ALL[n][8] for n in NAMES})
CRASH = dict(Q.CRASH) | dict(flowc=.27, leanc=.28, lean_old=.28, lean_all=.28, lean_two=.28, leanokx2=.28, crash_old=.53, crash_new=.53, crashnet=.53, venue_old=.30, venue_new=.30)       # crash.py measures the others and rewrites these from data/crash.csv
if (P / "data/crash.csv").exists(): CRASH |= pd.read_csv(P / "data/crash.csv", index_col=0).lost.to_dict()
SHUT = dict(crash_old=.034, crash_new=.034, crashnet=.034)              # what Crash Net had really lost at the end of that day: the 53% is a mark inside the day. It counts in the worst fall, not in the growth
GAPS = dict(nine_r="vote_old", ninelist_r="vote_old", idx9="vote_old")   # tested from 2022 only: their days before that come from their twin, so that March 2020 is in
PROXY = dict(flowc="flow1", flow2="flow1", listing2="listing1", lean_old="lean_hist", lean_all="lean_hist", lean_two="lean_hist", leanokx2="lean_hist")         # past swings for the January weights only, never returns
NOLEV = {"crash_old", "crash_new", "crashnet"}; TOP = dict(kick=.1)
FAMILY = [{"lean", "leanc", "leanokx", "leanokx2", "lean_hist", "lean_old", "lean_all", "lean_two", "crowdf"}, {"filing", "fast", "fasth", "fast_x", "fresh_x", "fast_d", "fresh_d", "freshplain_d"}, {"vote", "voteplus", "vote_old", "vote_new", "vote_new1", "idx9", "nine_r", "ninelist_r"},
          {"nthree", "three_new"} | {f"three_old{k}" for k in range(5)}, {"leaders", "leaders_r", "yhl", "pyramid", "pyramid_r"}, {"repday", "repweek"}, {"venue", "venue_old", "venue_new"}, {"crashnet", "crash_old", "crash_new"}, {"flow1", "flow2", "flowc", "shared"}, {"picker", "pickerv"}]
FO, FN = ("fast_d", "fresh_d") if READY else ("fast_x", "fresh_x")
B6 = ["flowc", "lean_old", "vote_old", "three_old", "engineA", FO]                                                                 # round 21's six books, every one as this round's simulators measure it
N6 = ["flowc", "lean_two", "vote_new1", "three_new", "engineA", FN]                                                               # the same six with this round's changes
S6 = ["flowc", "leanc", "vote", "nthree", "engineA", "fasth"]


def day(d):
    s = pd.Series(d.iloc[:, 1].to_numpy(float), pd.DatetimeIndex(pd.to_datetime(d.iloc[:, 0], utc=True, format="mixed")).tz_localize(None).normalize().as_unit("ns")).dropna()
    s = (1 + s).groupby(level=0).prod() - 1; return s.reindex(pd.date_range(s.index[0], s.index[-1])).fillna(0.)


def load(cost=1):
    """Calendar-day dollar returns after costs, NaN outside a book's own dates. cost=2: the reviewer's 2x series, or a flat charge that lands on his 2x figure."""
    x = Q.load(cost); x1 = Q.load(1) if cost == 2 else x; rc = pd.read_parquet(RS / "round21/review_portfolio/Rc.parquet"); f = fx().pct_change()
    o = {n: rc[n].dropna() + (x[b] - x1[b]).reindex(rc[n].dropna().index).fillna(0) for n, b in (("flowc", "flow2"), ("leanc", "lean"))}            # the list gains as much at 2x costs (round 21's review)
    fd = np.load(R22 / "review_us_books_2/data/fd1.npz"); when = pd.read_csv(R22 / "review_us_books_2/returns_filing_drift_fresh_hedged_rebuilt.csv").date
    for n, v in (NEW | FD).items():
        a, _, c = v[0].partition(":"); two = False
        if a == "fd1": d = pd.DataFrame(dict(d=when, r=fd[c][-len(when):]))
        elif c: t = pd.read_parquet(P / f"data/{a}.parquet"); two = cost == 2 and c + "_x2" in t; t = t[c + "_x2" if two else c].dropna(); d = pd.DataFrame(dict(d=t.index.astype(str), r=t.to_numpy()))
        else: d = pd.read_csv(R22 / v[0])
        s = day(d) - v[5] / 365; s = s["2024-07-01":] if n in ("lean_old", "leanokx2") else s
        if cost == 2 and not two: g = np.log1p(s).mean() * 365; s = s - max(0, g - (g * .7 if v[4] is None else np.log1p(v[4] / 100))) / 365
        o[n] = (1 + s) * (1 + f.reindex(s.index).fillna(0)) - 1 if v[7] == "IDR" else s
    return pd.concat([x.drop(columns=["flowv", "leanv"]), pd.DataFrame(o)], axis=1).sort_index()


def summ(x):
    m = (1 + x).groupby([x.index.year, x.index.month]).prod() - 1; y = (1 + x).groupby(x.index.year).prod() - 1; k = x.index.year != y.idxmax(); s = stat(x)
    return dict(yr=round(float(s["yr"]), 1), sr=round(float(s["sr"]), 2), dd=round(float(s["dd"]), 1), wm=round(float(100 * m.min()), 1), exbest=round(float(100 * ((1 + x[k]).prod() ** (365 / max(k.sum(), 1)) - 1)), 1), years=" ".join(f"{100*v:+.0f}" for v in y))


def plan(R, names=None):
    names = names or [n for n in NAMES if n in R]; r = R.loc[:END, names]; T = r.notna().sum() / 365; m = r.mean() * 365; r5 = r["2022":]; mu = np.minimum(m, r5.mean() * 365); vol = r5.rolling(5).sum().std() * 73 ** .5; se = r.rolling(5).sum().std() * 73 ** .5 / T ** .5
    k = PL[names] == "cr"; c0 = np.where(k, 0., CASH); h = pd.Series({n: ALL[n][3] for n in names}); a = c0 + (mu - c0) * T / (T + 2) * h; a = a.where(mu > c0, mu); c = pd.Series({n: np.nan if ALL[n][6] is None else (ALL[n][6] / 100 if ALL[n][6] > 1 else ALL[n][6]) for n in names})
    t = pd.DataFrame(dict(place=PL[names], when=WHEN[names], years=T, mean=mu, vol=vol, sr=mu / vol, a=a, b=m - 1.75 * se, c=c)); t["plan"] = t[["a", "b", "c"]].min(axis=1); t["psr"] = (t.plan - c0) / t.vol; return t


def alloc(R, year, menu, cap, fc=1., fu=1., how="E", days=364):
    """Units per dollar of the account and the money in each place, from data before 1 January of `year`. how: E equal risk, S equal risk tilted by the past Sharpe cut for luck, N equal money."""
    h = R.loc[:f"{year-1}-12-31"]; src = {}
    for n in menu:
        for c in (n, PROXY.get(n)):
            if c in h and h[c].notna().sum() >= days: src[n] = c; break
    ns = list(src); X = pd.DataFrame({n: h[src[n]] for n in ns}); C = cov(X); s = np.sqrt(np.diag(C)); k = np.maximum(s, FLOOR) / s; C = C * np.outer(k, k); w = pd.Series(1 / len(ns) if how == "N" else erc(C), ns)
    if how == "S": T = X.notna().sum() / 365; w = w * np.clip(X.mean() * 365 / (np.maximum(s, FLOOR)) * T / (T + 2), .25, 3)
    w /= w.sum(); pl = PL[ns]; top = pd.Series({n: TOP.get(n, 1.) for n in ns})
    for _ in range(100):
        w = np.minimum(w, top); m = w.groupby(pl).sum(); over = [p for p in m.index if m[p] > cap[p] + 1e-9]
        for p in over: w[pl == p] *= cap[p] / m[p]
        if w.sum() > 1 - 1e-6: break
        q = pl.map(lambda p: w[pl == p].sum() < cap[p] - 1e-9) & (w < top - 1e-9)
        if not q.any(): break
        w[q] *= 1 + (1 - w.sum()) / w[q].sum()
    m = w.groupby(pl).sum().reindex(PLACES).fillna(0); w[(pl == "cr") & ~w.index.isin(NOLEV)] *= fc; w[pl == "us"] *= fu; return w, m


def gross(w, m): c = w[PL[w.index] == "cr"]; return float((c * G[c.index]).sum() / m["cr"]) if m["cr"] > 0 else 0.


def lost(w, m, shut={}): return min(1., sum(w[n] * shut.get(n, CRASH.get(n, .3)) for n in w.index if PL[n] == "cr") / max(m["cr"], 1e-9))


def pots(R, w, m, fu=1.):
    X = R[w.index].fillna(0).to_numpy(); Z = np.column_stack([X @ (w * (PL[w.index] == p)).to_numpy() / m[p] if m[p] > 0 else np.zeros(len(X)) for p in PLACES]); Z[:, 2] -= (fu - 1) * FIN / 365; return Z


def chain(R, menu, cap, fc=1., fu=1., vt=None, years=range(2022, 2027), end=END, how="E", vtcost=.001):
    """Money moves between the places each January (0.5% for rupiah, 0.1% else). vt: the most a place may be scaled up by the volatility target; every resize pays vtcost on what it trades."""
    out, prev, tot = [], None, 1.
    for y in years:
        w, m = alloc(R, y, menu[y] if isinstance(menu, dict) else menu, cap, fc, fu, how); a, b = f"{y}-01-01", min(pd.Timestamp(f"{y}-12-31"), pd.Timestamp(end)); Z = pd.DataFrame(pots(R, w, m, fu), R.index); X = Z[a:b].to_numpy()
        if vt:
            z = (Z[:a].iloc[:-1].tail(365).std() / Z.rolling(60).std().shift(1)).clip(.4, vt)[a:b].fillna(1.); z[1] = z[1].clip(upper=1.); z = z.to_numpy().copy(); c = np.ones(3); g = np.array([max(gross(w, m), 1), 1, 1 + fu])
            fee = np.zeros_like(z)
            for i in range(len(z)): n = np.where(abs(z[i] / c - 1) > .15, z[i], c); fee[i] = abs(n - c) * g * vtcost; c = n; z[i] = c
            X = X * z - fee - np.maximum(z - 1, 0) * np.array([0, 0, FIN / 365])
        E = np.cumprod(1 + np.maximum(X, -1), axis=0) * m.to_numpy(); t = E.sum(1) + 1 - m.sum()
        if prev is not None: t = t * (1 - (abs(m.to_numpy() - prev) * [.001, .005, .001]).sum())
        out.append(pd.Series(tot * t, Z[a:b].index)); tot = out[-1].iloc[-1]; prev = E[-1] / t[-1]
    x = pd.concat(out); return x.pct_change().fillna(x.iloc[0] - 1)


def dense(R, names, start="2016-01-01", seed=20):
    """2016-26 without holes. Before 2022 all crypto books draw the same days of July 2024 to November 2026, so that their link stays; any other gap is filled from the book's own days."""
    rng = np.random.default_rng(seed); X = R.loc[start:END, names].copy()
    def blocks(n, k): new = rng.random(k) < 1 / 21; new[0] = True; s = rng.integers(0, n, k); at = np.maximum.accumulate(np.where(new, np.arange(k), 0)); return (s[at] + np.arange(k) - at) % n
    cr = [n for n in names if PL[n] == "cr"]; q = R.loc["2024-07-01":END, cr].bfill().fillna(0); k = int((X.index < "2022-01-01").sum()); X.iloc[:k, [X.columns.get_loc(c) for c in cr]] = q.to_numpy()[blocks(len(q), k)]
    for n, k in GAPS.items():
        if n in X: X[n] = X[n].fillna(R.loc[start:END, k])
    for n in X:
        gap = X[n].isna().to_numpy()
        if gap.any(): own = R[n][:END].dropna().to_numpy(); X.loc[gap, n] = own[blocks(len(own), gap.sum())]
    return X


def run(red):
    """longest run of True along axis 1"""
    r = b = np.zeros(len(red), np.int32)
    for t in range(red.shape[1]): r = np.where(red[:, t], r + 1, 0); b = np.maximum(b, r)
    return b


def forward(D, T, w, m, fu=1., case="plan", crash=.1, joint=.5, fail=.015, block=42, twin=.8, N=8000, days=1095, seed=7, green=False, drag=None):
    """3-year paths. case: tested (history's own mean), plan, half (half of the planned edge). drag: yearly cost taken off each book's plan (for 2x costs)."""
    rng = np.random.default_rng(seed); b = list(w.index); pl = PL[b].to_numpy(); x = D[b].to_numpy(np.float32); x = x - x.mean(0); t = T.loc[b]; n = len(x); p, c0 = t["plan"].to_numpy(), np.where(pl == "cr", 0, CASH)
    mu = t["mean"].to_numpy() if case == "tested" else p if case == "plan" else np.where(p > c0, c0 + (p - c0) / 2, p).astype(float); mu = mu if drag is None else mu - drag[b].to_numpy()
    new = rng.random((N, days)) < 1 / block; new[:, 0] = True; s = rng.integers(0, n, (N, days)); at = np.maximum.accumulate(np.where(new, np.arange(days), 0), 1); i = ((np.take_along_axis(s, at, 1) + np.arange(days) - at) % n).astype(np.int32); del new, s, at
    hit = rng.random((N, days)) < crash / 365; j = i.copy(); p0 = D.index.get_loc(pd.Timestamp("2020-02-20"))
    for a, d in zip(*np.nonzero(hit & (rng.random((N, days)) < joint))): k = min(41, days - d); j[a, d:d + k] = p0 + np.arange(k)
    deep = lost(w, m); loss = -lost(w, m, SHUT); out = np.where(rng.random((N, 2)) < 1 - (1 - fail) ** 3, rng.integers(0, days, (N, 2)), days + 1)
    C = np.where(pl[:, None] == pl, twin, .3); np.fill_diagonal(C, 1.); mm = mu + (0 if case == "tested" else 1) * (rng.standard_normal((N, len(b))) @ np.linalg.cholesky(C).T) * (t["vol"] / np.sqrt(t["years"] + 2)).to_numpy(); r3 = {}
    for q in PLACES:
        o = pl == q
        if m[q] <= 0: continue
        ww = w.to_numpy()[o] / m[q]; r = (x[:, o] @ ww.astype(np.float32))[i if q == "cr" else j] + (mm[:, o] @ ww / 365)[:, None].astype(np.float32) - ((fu - 1) * FIN / 365 if q == "us" else 0)
        if q == "cr" and case != "tested": r = np.where(hit, loss, r)
        r3[q] = np.maximum(r, -1).astype(np.float32)
    val = np.ones(N); W = np.empty((N, days), np.float32); coin = np.zeros((N, days), np.float32)
    for y in range(days // 365):
        s = slice(y * 365, (y + 1) * 365); tot = np.full((N, 365), 1 - m.sum())
        for q, r in r3.items():
            e = m[q] * np.cumprod(1 + r[:, s], 1)
            if q == "cr" and case != "tested":
                for k in (0, 1): e = e * np.where((out[:, k] // 365 == y)[:, None] & (np.arange(s.start, s.stop) >= out[:, k][:, None]), .5, 1.)
            if q == "cr": coin[:, s] = val[:, None] * e
            tot = tot + e
        W[:, s] = val[:, None] * tot; val = W[:, s.stop - 1].astype(float)
    pk = np.maximum(np.maximum.accumulate(W, 1), 1); fall = 1 - W / pk; fall = np.where(hit, 1 - (W - (deep + loss) / max(1 + loss, .01) * coin) / pk, fall) if case != "tested" and deep + loss > 1e-9 else fall; dd = 100 * fall.max(1); at = lambda k: (lambda z: z[:, 1:] / z[:, :-1] - 1)(np.column_stack([np.ones(N), W[:, k - 1::k]])); mo = at(30); mr = 100 * mo.min(1); g = 100 * (np.maximum(val, 1e-9) ** (1 / 3) - 1); q = lambda v, a: round(float(np.percentile(v, a)), 1)
    o = dict(yr=q(g, 50), lo=q(g, 5), hi=q(g, 95), dd=q(dd, 50), dd_bad=q(dd, 95), wm=q(mr, 50), wm_bad=q(mr, 5), half=round(100 * float((dd >= 50).mean()), 1), down=round(100 * float((val < 1).mean()), 1), crash_day=round(-100 * deep * m["cr"], 1))
    if green:
        d, k = at(1), at(7)
        for a, z in (("day", d), ("week", k), ("month", mo)): r = run(z <= 0); o |= {f"g_{a}": round(100 * float((z > 0).mean()), 1), f"run_{a}": q(r, 50), f"run_{a}_bad": q(r, 95)}
        o |= dict(wd=q(100 * d.min(1), 50), wd_bad=q(100 * d.min(1), 5), ww=q(100 * k.min(1), 50))
    return o


def colours(x):
    """green days, weeks and months of a tested chain, worst day, longest red runs"""
    f = lambda k: (1 + x).resample(k).prod() - 1; d, w, m = x, f("W"), f("ME"); r = lambda z: int(run((z.to_numpy() <= 0)[None, :])[0])
    return dict(days=round(100 * float((d > 0).mean()), 1), weeks=round(100 * float((w > 0).mean()), 1), months=round(100 * float((m > 0).mean()), 1), worst_day=round(100 * float(d.min()), 1), worst_day_on=str(d.idxmin().date()), run_days=r(d), run_weeks=r(w), run_months=r(m))


def boot(d, n=4000, L=42, seed=21):
    """yearly mean of daily differences in joint blocks of 42 days: 5% and 95%"""
    x = d.to_numpy(); k = int(np.ceil(len(x) / L)); s = np.random.default_rng(seed).integers(0, len(x), (n, k)); y = x[(s[:, :, None] + np.arange(L)).reshape(n, -1)[:, :len(x)] % len(x)].mean(1) * 36500; return round(float(np.percentile(y, 5)), 1), round(float(np.percentile(y, 95)), 1)


def monthly(R, menu, cap, fc=1., fu=1., years=range(2022, 2027)):
    """The same account without free daily resets: books run on inside the month, and the reset on the first day of each month is paid (crypto 0.15%, IDX 0.5%, US 0.2% of what it trades)."""
    cur, out = 1., []
    for y in years:
        w, m = alloc(R, y, menu, cap, fc, fu); r = R.loc[f"{y}-01-01":min(pd.Timestamp(f"{y}-12-31"), pd.Timestamp(END)), w.index].fillna(0); tot = 1 - m.sum()
        for p in PLACES:
            if m[p] <= 0: continue
            b = [n for n in w.index if PL[n] == p]; pot, v, st = m[p], [], None
            for _, q in r[b].groupby(r.index.month): want = w[b] / m[p] * pot; fee = 0 if st is None else (want - st).abs().sum() * dict(cr=.0015, id=.005, us=.002)[p]; e = (1 + q).cumprod(); u = pot - fee + ((e - 1) * want).sum(axis=1) - (pot * (fu - 1) * FIN / 365 * np.arange(1, len(q) + 1) if p == "us" else 0); v.append(u); pot = max(u.iloc[-1], 0); st = e.iloc[-1] * want
            tot = tot + pd.concat(v)
        out.append(cur * tot); cur = out[-1].iloc[-1]
    v = pd.concat(out); return v / v.shift(1).fillna(1.) - 1


KEYS = ("yr", "lo", "hi", "dd", "dd_bad", "wm", "wm_bad", "half", "down")
def row(R, R2, D, T, name, menu, cap=C40, fc=1., fu=1., N=6000, seeds=(7, 8), vt=None, green=False):
    """Tested chain and planned paths of one account. three_old means one weekday of five: every number is the average over the five."""
    if "three_old" in menu:
        z = [row(R, R2, D, T, name, [f"three_old{k}" if n == "three_old" else n for n in menu], cap, fc, fu, N, seeds, vt, green) for k in range(5)]; o = {k: (round(float(np.mean([q[k] for q in z])), 2) if isinstance(z[0][k], (int, float)) else z[0][k]) for k in z[0] if k != "x"}; o["x"] = pd.concat([q["x"] for q in z], axis=1).mean(axis=1)
        o["years"] = " ".join(f"{np.mean([float(q['years'].split()[i]) for q in z]):+.0f}" for i in range(5)); return o
    x = chain(R, menu, cap, fc, fu, vt); s = summ(x); w, m = alloc(R, 2027, menu, cap, fc, fu); f = pd.DataFrame([forward(D, T, w, m, fu, N=N, seed=k, green=green) for k in seeds]).mean(); h = forward(D, T, w, m, fu, "half", N=N)
    return dict(name=name, fc=fc, fu=fu, L=round(float(w.sum()), 2), money="/".join(f"{100*v:.0f}" for v in m), gross=round(gross(w, m), 1), **s, x2=summ(chain(R2, menu, cap, fc, fu, vt))["yr"], plan=round(f.yr, 1), lo=round(f.lo, 1), hi=round(f.hi, 1), fall=round(f.dd, 1), bad=round(f.dd_bad, 1), wmbad=round(f.wm_bad, 1), half=round(f.half, 1), down=round(f.down, 1), h_yr=h["yr"], h_half=h["half"], lost=round(100 * lost(w, m)), **({k: round(float(f[k]), 1) for k in f.index if k.startswith(("g_", "run_", "wd", "ww"))} if green else {}), x=x)


def added(r, b): return round(((r["plan"] - 4) / r["bad"] / ((b["plan"] - 4) / b["bad"]) - 1) * (b["plan"] - 4), 1)            # points of planned growth a year at the bad-case fall of b


def gain(x, b):
    """tested gain over b at equal swings: points a year, 5 to 95% in blocks, t of 21-day sums"""
    d = np.log1p(x * b.std() / x.std()) - np.log1p(b); q = d.rolling(21).sum().iloc[20::21]; lo, hi = boot(d); return dict(gain=round(float(d.mean() * 36500), 1), glo=lo, ghi=hi, t=round(float(q.mean() / q.std() * len(q) ** .5), 1) if q.std() > 0 else 0.)


def table(rows, f): q = pd.DataFrame([{k: v for k, v in r.items() if k != "x"} for r in rows]); q.to_csv(P / f, index=False); return q


def data():
    R, R2 = (pd.read_parquet(P / f"data/{k}.parquet") for k in ("R", "R2")); T = plan(R); T["x2"] = (np.log1p(R.loc[:END, T.index]).mean() - np.log1p(R2.loc[:END, T.index]).mean()) * 365          # x2: what double costs take a year
    return R, R2, T, dense(R, [n for n in NAMES if n in R])

"""Round 20 portfolio lab: books, dollar returns, planned returns, weights, account simulator, forward paths.

RULES WRITTEN BEFORE ANY COMBINATION WAS RUN (2026-12-24)
Books    Every round 20 claim a reviewer marked HOLDS or WEAKER, with the reviewer's own returns, plus the round 19 books of ../../round19/portfolio/lib.py.
Same bet Weekly or daily correlation of 0.7 or more: one bet. Keep the one with the higher planned return per unit of risk.
Plan     Yearly return to plan with = the LOWEST of: (a) cash + (mean - cash) x T/(T+2) x h, mean = lower of all years and 2022-26, h = hindsight factor judged from the
         review (round 19's rule); (b) mean of all years less 1.75 standard errors (luck of the best tenth of noise); (c) the number the reviewer says to expect, where he gives one.
Menu     A book gets money only if planned return beats cash by 4 points, the reviewer does not say "do not fund", it has a year of history, and it fits the account size.
Weights  Each January, data before that day only: equal risk with correlations halved, 5-day covariance, shrunk 30%. Money caps by place. Crypto notional at most 3x the
         crypto money AT ALL TIMES (round 19 broke its own limit). IDX never borrows. US broker money may borrow up to 1.5x at 5.5%.
Proof    Chain of the years 2022 to 30 November 2026. Shown twice: with the fixed menu (chosen today, so with hindsight) and with books also picked each January from earlier years.
Forward  3-year paths, joint days in blocks of 21 on average, drawn from 2016-26 so that 2018 and March 2020 are in. A book that did not exist yet gets blocks of its own later
         days. One crypto crash day in ten years closes every crypto book at the worst prices of 2025-10-10. Each of two exchanges fails with 1.5% a year.
"""
import sys, warnings
from pathlib import Path
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
H = Path(__file__).resolve().parent; R20 = H.parent; P19 = R20.parent / "round19/portfolio"; sys.path.insert(0, str(P19))
import lib as L19
from lib import stat, erc, cov, fx
END, CASH, FIN = "2026-11-30", .04, .055
V = "../round20/review_"
# file, place, peak gross per unit (crypto), h, 2x-cost return a year (reviewer), drag a year not in the series, number the reviewer says to expect, currency
NEW = dict(
    lean=(V + "insider_crypto/returns_big_money_lean_average_rebuilt.csv", "cr", 1.0, .5, 34.0, 0, 20, "USD"),
    teamexit=(V + "insider_crypto/returns_team_fund_exit_corrected.csv", "cr", 1.0, .35, 25.1, 0, None, "USD"),
    kick=(V + "wildcard/returns_kickoff_short_corrected.csv", "cr", 1.0, .5, 25.0, 0, 21, "USD"),
    upgrade=(V + "wildcard/returns_upgrade_fade_corrected.csv", "cr", 2.0, .4, 8.1, 0, 7.5, "USD"),
    prize=(V + "wildcard/returns_prize_fade_corrected.csv", "cr", 2.0, .2, 22.1, 0, None, "USD"),
    crashnet=(V + "statarb/returns_crash_net_rebuilt.csv", "cr", 1.0, .6, 17.3, 0, None, "USD"),
    carry=(V + "carry/returns_small_coin_carry_corrected.csv", "cr", 1.0, .6, 10.0, 0, 10.1, "USD"),
    asone=(V + "crypto_regime/returns_as_one_seller_corrected.csv", "cr", 1.0, .6, 5.5, 0, None, "USD"),
    miner=(V + "alpha_miner/returns_miner_all_corrected.csv", "cr", 1.0, .5, 13.9, 0, None, "USD"),
    drain=(V + "onchain/returns_exchange_drain_rebuilt.csv", "cr", 1.0, .4, .2, 0, None, "USD"),
    etf=(V + "onchain/returns_etf_flow_follow_rebuilt.csv", "cr", 1.0, .4, -4.3, 0, None, "USD"),
    wcoin=(V + "attention/data/coin_chain.csv", "cr", 1.0, .4, None, 0, None, "USD"),
    vote=(V + "idx_improve/returns_rebuilt_idx_vote_book.csv", "id", 0, .5, None, 0, None, "IDR"),
    qopen=(V + "idx_ownership/returns_quarter_opener_rebuilt.csv", "id", 0, .4, 9.8, 0, 9, "IDR"),
    widx=(V + "attention/data/idx_chain_own.csv", "id", 0, .5, None, 0, None, "IDR"),
    wshield=(V + "us_arb/returns_winter_shield_rebuilt.csv", "us", 0, .65, 16.4, .016, 19, "USD"),
    sshield=(V + "us_arb/returns_snapback_shield_rebuilt.csv", "us", 0, .7, 12.0, .013, 13, "USD"),
    filing=(V + "us_fundamentals/returns_filing_drift_corrected.csv", "us", 0, .5, 13.6, 0, None, "USD"),
    twmain=(V + "asia_stocks/returns_tw_sales_main_corrected.csv", "us", 0, .6, 17.9, 0, 16.5, "TWD"),
    twtpex=(V + "asia_stocks/returns_tw_sales_tpex_corrected.csv", "us", 0, .5, 21.7, 0, None, "TWD"),
    wus=(V + "attention/data/us_chain.csv", "us", 0, .3, None, 0, None, "USD"),
    paper=(V + "us_text/returns_paper_sellers_corrected.csv", "us", 0, .4, .5, 0, None, "USD"),
    phys=(V + "macro_new/returns_physical_book_rebuilt.csv", "us", 0, .5, 3.5, -.04, None, "USD"))     # quoted above bills: bills added back
OLD = {n: (*v[:2], v[2] if v[1] == "cr" else 0, *v[3:], None, "IDR" if v[1] == "id" else "USD") for n, v in L19.S.items() if n not in ("v10", "altv4")}
STAND = {"flow2": "flow1", "listing2": "listing1"}                     # round 18 versions stand in for 2022, when the new ones have no year of history yet
OLD["cef"] = (*OLD["cef"][:5], .013, *OLD["cef"][6:])     # dividend tax only: from 2022 on no dead fund is missing (round 19 took 4.3 points). Same for the two shields
S = OLD | NEW; N = list(S); PL = pd.Series({n: S[n][1] for n in N}); G = pd.Series({n: float(S[n][2]) for n in N})
PLACES = ["cr", "id", "us"]


def twd():
    """Yahoo's TWD=X has slipped decimals (3.67 for 31.7): drop whatever is 2.5% off its 11-day median."""
    x = pd.read_csv(H / "data/twd.csv", index_col=0, parse_dates=True).twd; x = x[(x / x.rolling(11, center=True, min_periods=5).median() - 1).abs() < .025]
    return (1 / x).reindex(pd.date_range(x.index[0], "2026-12-23")).ffill()


def load(cost=1):
    """Calendar-day dollar returns, NaN outside a book's own dates. cost=2: a flat daily charge that lands on the reviewer's 2x-cost return."""
    f = {"IDR": fx().pct_change(), "TWD": twd().pct_change(), "USD": None}; o = {}
    for n in N:
        d = pd.read_parquet(L19.R18 / f"{S[n][0][4:]}.parquet")[["ret"]].reset_index() if S[n][0].startswith("R18:") else pd.read_csv(R20.parent / "round19" / S[n][0]); s = pd.Series(d.iloc[:, 1].to_numpy(float), pd.DatetimeIndex(pd.to_datetime(d.iloc[:, 0], utc=True, format="mixed")).tz_localize(None).normalize().as_unit("ns"))
        s = (1 + s.fillna(0)).groupby(level=0).prod() - 1; ix = pd.date_range(s.index[0], s.index[-1]); s = s.reindex(ix).fillna(0.); drag = S[n][5]
        if cost == 2:
            g = np.log1p(s).mean() * 365; k = np.log1p(S[n][4] / 100) if S[n][4] is not None else g * .7; drag += max(0, g - k)      # no 2x figure in the review: assume it takes 30%
        s = s - drag / 365; c = f[S[n][7]]
        o[n] = s if c is None else (1 + s) * (1 + c.reindex(ix).fillna(0)) - 1
    return pd.DataFrame(o).sort_index()


def summ(x):
    m = (1 + x).groupby([x.index.year, x.index.month]).prod() - 1; y = (1 + x).groupby(x.index.year).prod() - 1; k = x.index.year != y.idxmax(); s = stat(x)
    return dict(yr=round(s["yr"], 1), sr=round(s["sr"], 2), dd=round(s["dd"], 1), wm=round(100 * m.min(), 1), exbest=round(100 * ((1 + x[k]).prod() ** (365 / max(k.sum(), 1)) - 1), 1), years=" ".join(f"{100*v:+.0f}" for v in y))


def plan_table(R):
    r = R[:END]; T = r.notna().sum() / 365; m = r.mean() * 365; r5 = r["2022":]; mu = np.minimum(m, r5.mean() * 365); vol = r5.rolling(5).sum().std() * 73 ** .5
    h = pd.Series({n: S[n][3] for n in N}); a = CASH + (mu - CASH) * T / (T + 2) * h; se = r.rolling(5).sum().std() * 73 ** .5 / T ** .5; b = m - 1.75 * se
    c = pd.Series({n: np.nan if S[n][6] is None else S[n][6] / 100 for n in N}); p = pd.concat([a.where(mu > CASH, mu), b, c], axis=1).min(axis=1)
    return pd.DataFrame(dict(place=PL, years=T, mean=mu, vol=vol, sr=mu / vol, a=a, b=b, c=c, plan=p, psr=(p - CASH) / vol))


# share of 1x lost if every coin sat at its worst price of 2025-10-10: reviewers' and labs' figures, s2_crash.py for lean; the last line is my guess from the same day's coin moves (-60% lows, +11% highs)
CRASH = dict(flow2=.27, listing2=.46, crashnet=.48, lean=.28,
             miner=.28, picker=.37, bounce=.46, teamexit=.08, kick=.03, upgrade=.14, prize=.14, carry=.05, asone=.10, wcoin=.55, rotcore=.55)
FLOOR = .08                                                             # no book counts as calmer than 8% a year when weights are set: gaps hide in quiet books
GMAX = 3.0


def alloc(R, year, menu, cap, fc=1., fu=1., size=50000, how="E"):
    """Units per dollar of the account and the money in each place, from data before 1 January of `year`."""
    h = R.loc[:f"{year-1}-12-31"]; live = lambda n: n in h and h[n].notna().sum() >= 364; ns = [n if live(n) else STAND.get(n) for n in menu if live(n) or live(STAND.get(n))]; h = h[ns]; C = cov(h); s = np.sqrt(np.diag(C)); k = np.maximum(s, FLOOR) / s; C = C * np.outer(k, k)
    w = pd.Series(erc(C) if how == "E" else 1 / len(ns), ns); w /= w.sum(); pl = PL[ns]; top = pd.Series(1., ns)
    if "kick" in ns: top["kick"] = 5000 / size                          # borrow caps: about $5,000 of account can be used, whatever the account
    for _ in range(100):
        w = np.minimum(w, top); m = w.groupby(pl).sum(); over = [p for p in m.index if m[p] > cap[p] + 1e-9]
        for p in over: w[pl == p] *= cap[p] / m[p]
        if w.sum() > 1 - 1e-6: break
        q = pl.map(lambda p: w[pl == p].sum() < cap[p] - 1e-9) & (w < top - 1e-9)
        if not q.any(): break
        w[q] *= 1 + (1 - w.sum()) / w[q].sum()
    m = w.groupby(pl).sum().reindex(PLACES).fillna(0); w[pl == "cr"] *= fc; w[pl == "us"] *= fu
    return w, m


def notional(w, m): c = w[PL[w.index] == "cr"]; return float((c * G[c.index]).sum() / m["cr"]) if m["cr"] > 0 else 0.


def pots(R, w, m, fu=1.):
    X = R[w.index].fillna(0).to_numpy(); P = np.column_stack([X @ (w * (PL[w.index] == p)).to_numpy() / m[p] if m[p] > 0 else np.zeros(len(X)) for p in PLACES]); P[:, 2] -= (fu - 1) * FIN / 365; return P


def chain(R, menu, cap, fc=1., fu=1., vt=None, years=range(2022, 2027), end=END, size=50000, how="E"):
    """Money moves between the places each January (0.5% for rupiah, 0.1% else). menu: list, or {year: list}. vt: most a place may be scaled up by the volatility target."""
    out, prev, tot = [], None, 1.
    for y in years:
        w, m = alloc(R, y, menu[y] if isinstance(menu, dict) else menu, cap, fc, fu, size, how); a, b = f"{y}-01-01", min(pd.Timestamp(f"{y}-12-31"), pd.Timestamp(end)); P = pd.DataFrame(pots(R, w, m, fu), R.index)
        if vt:
            q = P[:a].iloc[:-1].tail(365).std(); s = (q / P.rolling(60).std().shift(1)).clip(.4, vt)[a:b].fillna(1.); s[1] = s[1].clip(upper=1.); z = s.to_numpy().copy(); c = np.ones(3)
            for i in range(len(z)): c = np.where(abs(z[i] / c - 1) > .15, z[i], c); z[i] = c
            z[:, 2] = np.where(z[:, 2] > 1, z[:, 2], z[:, 2]); P = P[a:b] * z - np.maximum(z - 1, 0) * np.array([0, 0, FIN / 365])
        E = np.cumprod(1 + np.maximum(P[a:b].to_numpy(), -1), axis=0) * m.to_numpy(); t = E.sum(1) + 1 - m.sum()
        if prev is not None: t = t * (1 - (abs(m.to_numpy() - prev) * [.001, .005, .001]).sum())
        out.append(pd.Series(tot * t, P[a:b].index)); tot = out[-1].iloc[-1]; prev = E[-1] / t[-1]
    x = pd.concat(out); return x.pct_change().fillna(x.iloc[0] - 1)


def dense(R, start="2016-01-01", seed=20):
    """2016-26 without holes. Before 2022 all crypto books draw the same days of July 2024 to November 2026, so that their link stays; a later gap is filled from the book's own days."""
    rng = np.random.default_rng(seed); X = R[start:END].copy(); L = len(X)
    def blocks(n, k): new = rng.random(k) < 1 / 21; new[0] = True; s = rng.integers(0, n, k); at = np.maximum.accumulate(np.where(new, np.arange(k), 0)); return (s[at] + np.arange(k) - at) % n
    cr = [n for n in R if PL[n] == "cr"]; q = R.loc["2024-07-01":END, cr].bfill().fillna(0); k = int((X.index < "2022-01-01").sum()); X.iloc[:k, [X.columns.get_loc(c) for c in cr]] = q.to_numpy()[blocks(len(q), k)]
    for n in X:
        gap = X[n].isna().to_numpy()
        if gap.any(): own = R[n][:END].dropna().to_numpy(); X.loc[gap, n] = own[blocks(len(own), gap.sum())]
    return X


def forward(D, T, w, m, fu=1., case="plan", crash=.1, fail=.015, N=4000, days=1095, seed=7):
    """3-year paths. case: tested (history's own mean), plan, half (half of the planned edge over cash). The planned mean itself is uncertain: each path draws its own."""
    rng = np.random.default_rng(seed); b = list(w.index); pl = PL[b].to_numpy(); x = D[b].to_numpy(np.float32); x = x - x.mean(0); t = T.loc[b]
    mu = t["mean"].to_numpy() if case == "tested" else t["plan"].to_numpy() if case == "plan" else np.where(t["plan"] > CASH, CASH + (t["plan"] - CASH) / 2, t["plan"]).astype(float)
    new = rng.random((N, days)) < 1 / 21; new[:, 0] = True; s = rng.integers(0, len(x), (N, days)); at = np.maximum.accumulate(np.where(new, np.arange(days), 0), 1); i = (np.take_along_axis(s, at, 1) + np.arange(days) - at) % len(x)
    hit = rng.random((N, days)) < crash / 365; loss = -sum(w[n] * CRASH.get(n, .3) for n in b if PL[n] == "cr") / max(m["cr"], 1e-9); out = np.where(rng.random((N, 2)) < 1 - (1 - fail) ** 3, rng.integers(0, days, (N, 2)), days + 1)
    z = rng.standard_normal((N, len(b))) * .7 ** .5 + rng.standard_normal((N, 1)) * .3 ** .5; M = mu + (0 * z if case == "tested" else z * (t["vol"] / np.sqrt(t["years"] + 2)).to_numpy())
    R3 = []
    for p in PLACES:
        o = pl == p
        if m[p] <= 0: R3.append(None); continue
        ww = w.to_numpy()[o] / m[p]; r = (x[:, o] @ ww.astype(np.float32))[i] + (M[:, o] @ ww / 365)[:, None] - ((fu - 1) * FIN / 365 if p == "us" else 0)
        if p == "cr" and case != "tested": r = np.where(hit, loss, r)
        R3.append(np.maximum(r, -1))
    val = np.ones(N); P = np.empty((N, days), np.float32)
    for y in range(3):
        s = slice(y * 365, (y + 1) * 365); tot = np.full((N, 365), 1 - m.sum())
        for j, p in enumerate(PLACES):
            if R3[j] is None: continue
            e = m[p] * np.cumprod(1 + R3[j][:, s], 1)
            if p == "cr" and case != "tested":
                for k in (0, 1): e = e * np.where((out[:, k] // 365 == y)[:, None] & (np.arange(s.start, s.stop) >= out[:, k][:, None]), .5, 1.)
            tot = tot + e
        P[:, s] = val[:, None] * tot; val = P[:, s.stop - 1].astype(float)
    pk = np.maximum(np.maximum.accumulate(P, 1), 1); dd = 100 * (1 - P / pk).max(1); mo = np.column_stack([np.ones(N), P[:, 29::30]]); mr = 100 * (mo[:, 1:] / mo[:, :-1] - 1).min(1); g = 100 * (np.maximum(val, 1e-9) ** (1 / 3) - 1); q = lambda v, a: round(float(np.percentile(v, a)), 1)
    return dict(yr=q(g, 50), lo=q(g, 5), hi=q(g, 95), dd=q(dd, 50), dd_bad=q(dd, 95), wm=q(mr, 50), wm_bad=q(mr, 5), half=round(100 * float((dd >= 50).mean()), 1), half_start=round(100 * float((P.min(1) <= .5).mean()), 1), down=round(100 * float((val < 1).mean()), 1), crash_day=round(100 * loss * m["cr"], 1))

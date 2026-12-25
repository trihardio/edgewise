"""Commodity Mix and China Commodity Ranks together: beside the six books, as a seventh book with its own money and as futures on top of the money that is already at work. Round 22's portfolio simulator."""
import sys; from pathlib import Path
H = Path(__file__).resolve().parent; RS = H.parents[1]; sys.path.insert(0, str(RS / "round22/portfolio"))
import mix22 as M; from mix22 import *
R, R2, T0, D0 = data(); f = lambda p: day(pd.read_csv(R22 / p)); bill = .04
mix = f("review_refill/returns_commodity_mix_no_curve_one_account.csv"); cn = f("review_refill/returns_china_commodity_ranks_one_account.csv"); fund = f("review_picks_commodities/returns_mix_no_curve_17_funds.csv")
j = pd.concat([mix, cn], axis=1, keys=["m", "c"]).dropna()
B = dict(pair_half=(.5 * j.m + .5 * j.c, .45, .010), pair_full=(j.m + j.c, .45, .020), pair_10=((j.m + j.c) * .10 / ((j.m + j.c).std() * 365 ** .5), .45, .020), mix_only=(mix, .5, .012), china_only=(cn, .4, .008), mix_funds=(fund, .5, .010))
ex = {}
def add(n, s, h, drag):
    M.ALL[n] = (None, "us", 0, h, None, 0, None, "USD", "later"); M.PL.loc[n] = "us"; M.G.loc[n] = 0.; M.WHEN.loc[n] = "later"; R[n] = s.reindex(R.index); R2[n] = R[n] - drag / 365
for n, (s, h, dr) in B.items(): add(n, s + bill / 365, h, dr); add(n + "_top", s, h, dr)
E = {}; T = plan(R, [n for n in NAMES if n in R] + list(B)); 
for n in B: t = T.loc[n].copy(); t["mean"] -= bill; t["plan"] -= bill; T.loc[n + "_top"] = t
D = dense(R, [n for n in T.index]); print("cash in the model", CASH, "| books (own money, bills in): mean, swings, plan %"); print((T.loc[list(B), ["years", "mean", "vol", "a", "b", "plan"]] * [1, 100, 100, 100, 100, 100]).round(1).to_string())
W = R["2019-07":END].rolling(5).sum().iloc[::5]; print("weekly correlation with the six:"); print(W[N6 + list(B)].corr().loc[list(B), N6].round(2).to_string())
o_ = M.alloc; TOPX = {}
def alloc2(R_, year, menu, *a, **k):
    ov = [n for n in menu if n.endswith("_top")]; w, m = o_(R_, year, [n for n in menu if n not in ov], *a, **k)
    for n in ov: w[n] = TOPX[n] if year >= 2020 else 0.
    return w, m
M.alloc = alloc2
for fc in (1., 2.):
    base = M.row(R, R2, D, T, "six", N6, fc=fc); print(f"crypto {fc:.0f}x: six books: {base['yr']} a year, fall {base['dd']}, plan {base['plan']}, bad case {base['bad']}, 2x costs {base['x2']}", flush=True)
    for n in B:
        q = M.row(R, R2, D, T, n, N6 + [n], fc=fc); g = gain(q["x"], base["x"]); print(f"   own money  {n:11s} tested {q['yr']:5.1f} fall {q['dd']:4.1f} plan {q['plan']:5.1f} bad {q['bad']:4.1f} | added {added(q, base):+.1f} | tested gain at equal swings {g['gain']:+.1f} ({g['glo']} to {g['ghi']}) t {g['t']}", flush=True)
    for n in ("pair_half", "pair_full", "mix_only", "mix_funds"):
        for x in (.2, .4, .8): TOPX[n + "_top"] = x; q = M.row(R, R2, D, T, n, N6 + [n + "_top"], fc=fc); g = gain(q["x"], base["x"]); print(f"   on top {x:.1f} {n:11s} tested {q['yr']:5.1f} fall {q['dd']:4.1f} plan {q['plan']:5.1f} bad {q['bad']:4.1f} 2x {q['x2']} | added {added(q, base):+.1f} | gain {g['gain']:+.1f} ({g['glo']} to {g['ghi']}) t {g['t']}", flush=True)

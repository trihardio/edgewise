"""The rest beside the six books: the mix in whole small contracts, Trend-carry on fund prices, Chinese goods on Western shares at 10% risk, and the pair with those shares."""
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from pair import *
g = lambda s: day(pd.DataFrame(dict(d=s.index.astype(str), r=s.to_numpy()))); s0 = pd.read_csv(H / "returns_china_goods_western_shares.csv", index_col=0, parse_dates=True).ret
k = (.10 / (s0.rolling(60, min_periods=40).std() * 252 ** .5)).clip(upper=1).shift(2).fillna(.45); sh = g(s0 * k); tcx = g(pd.read_parquet(H / "data/tc_fundnc.parquet").vol10["2005":]); tco = g(pd.read_parquet(H / "data/tc_fund.parquet").vol10["2005":])
m = {K: g(pd.read_parquet(H / f"data/micro_{K}k.parquet").ret["1996":]) for K in (40, 100, 250)}
sh.rename("ret").rename_axis("date").to_csv(H / "returns_china_goods_western_shares_10risk.csv")
NEWB = {**{f"micro{K}": (y, .5, .010) for K, y in m.items()}, "shares": (sh, .35, .010), "trendcarry": (tco, .5, .012)}
for n, (s, h, dr) in NEWB.items(): add(n, s + bill / 365, h, dr); add(n + "_top", s, h, dr)
T = plan(R, [n for n in T.index if not n.endswith("_top")] + list(NEWB))
for n in list(B) + list(NEWB): t = T.loc[n].copy(); t["mean"] -= bill; t["plan"] -= bill; T.loc[n + "_top"] = t
D = dense(R, list(T.index)); print((T.loc[list(NEWB), ["years", "mean", "vol", "a", "b", "plan"]] * [1, 100, 100, 100, 100, 100]).round(1).to_string())
X = {**{n: 1 for n in NEWB}}; W = R["2012":END].rolling(5).sum().iloc[::5]; print(W[N6 + ["mix_only", "china_only", "shares", "trendcarry"]].corr().loc[["shares", "trendcarry", "mix_only", "china_only"]].round(2).to_string())
def one(lab, menu, fc, base): q = M.row(R, R2, D, T, lab, menu, fc=fc); a = gain(q["x"], base["x"]); print(f"   {lab:34s} tested {q['yr']:5.1f} fall {q['dd']:4.1f} plan {q['plan']:5.1f} bad {q['bad']:4.1f} 2x {q['x2']:5.1f} | added {added(q, base):+.1f} | gain {a['gain']:+.1f} ({a['glo']} to {a['ghi']}) t {a['t']}", flush=True); return q
for fc in (1., 2.):
    base = M.row(R, R2, D, T, "six", N6, fc=fc); print(f"crypto {fc:.0f}x: plan {base['plan']}, bad {base['bad']}")
    one("shares, own money", N6 + ["shares"], fc, base)
    for n in ("micro40", "micro100", "micro250", "shares", "trendcarry"): TOPX[n + "_top"] = .4 if n != "trendcarry" else .2; one(f"{n} on top {TOPX[n + '_top']}", N6 + [n + "_top"], fc, base)
    TOPX["mix_only_top"] = .3; TOPX["shares_top"] = .3; one("mix 0.3 and shares 0.3 on top", N6 + ["mix_only_top", "shares_top"], fc, base)

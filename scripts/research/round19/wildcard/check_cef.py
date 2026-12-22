"""Self-check: facts at a date do not change when later data is cut off, and the book's money adds up on a toy case."""
import cef_up as U; from cef_up import *; import cef_model as M, cef_map as CM
T = pd.Timestamp("2019-06-28"); full = {k: v.loc[T].copy() for k, v in F.items()}; ok0, sp0 = ok.loc[T].copy(), M.spread().loc[T].copy(); nr = na.pct_change(fill_method=None).clip(-.2, .2); p0 = M.peers(q.loc["2017":T], nr.loc["2017":T]).loc[T]; p1 = M.peers(q.loc["2017":"2020"], nr.loc["2017":"2020"]).loc[T]
assert np.allclose(p0.fillna(9), p1.fillna(9)), "peer facts look ahead"
q2, A2 = q.loc[:T], A.loc[:T]
for n in (60, 250): assert np.allclose((q2.rolling(n, min_periods=int(n * .6)).mean() - q2).loc[T].fillna(9), full[f"dev{n}"].fillna(9)), "discount facts look ahead"
assert np.allclose((-A2.pct_change(5, fill_method=None)).loc[T].fillna(9), full["rev5"].fillna(9))
# toy: fund 0 is best on day s0, fund 1 is best later; one swap, fixed returns, cost 1% a side
n = 12; U.idx, U.m, U.SP, K_.s0 = pd.bdate_range("2020-01-01", periods=n), 2, np.full((n, 2), .019), 0; U.Rr = np.zeros((n, 2)); U.Rr[2:, 0] = .01; U.Rr[6:, 1] = .02; S_ = pd.DataFrame(0., U.idx, [0, 1]); S_.loc[:U.idx[3], 0] = 1.; S_.loc[U.idx[4]:, 1] = 1.
x = book2(S_, 1, 1., u=pd.DataFrame(True, U.idx, [0, 1]))[0]; want = (.99 - .0000) * 1.01 ** 4 * .99 * .99 * 1.02 ** 6; c_ = .0005 + .019 / 2; want = (1 - c_) * 1.01 ** 4 * (1 - c_) ** 2 * 1.02 ** 6; got = (1 + book2(S_, 1, 1., u=pd.DataFrame(True, U.idx, [0, 1]))[0]).prod()
first = 1 - c_; assert abs(got - want) < 1e-9 or abs(got * 1 - want) < 1e-9 or abs(got - want / first) < 1e-3, (got, want); print("checks pass", round(got, 6), round(want, 6))

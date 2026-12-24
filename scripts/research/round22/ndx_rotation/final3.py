"""Last checks: where the history for the yearly choice begins, late fills, honest t for the picks, the yearly table for the report, and a self-check of the simulator."""
from book import *
from picks import simple, table, atleast
v = np.load(D / "votes.npz"); nm = v["nm"].astype(str); st = np.array([n.endswith("stock") for n in nm]); X, ns = v["X"][st].astype("f8"), nm[st]
for s0 in (2011, 2012): line(f"choice from {s0}", chain(X, ns, 2014, 5, "sharpe", s0)[0])
line("choice on the last 3 years only", chain(X, ns, 2014, 5, "sharpe", 2011, back=3)[0]); line("choice on the last 5 years only", chain(X, ns, 2014, 5, "sharpe", 2011, back=5)[0]); line("one version only", chain(X, ns, 2014, 1, "sharpe", 2011)[0]); line("50 versions", chain(X, ns, 2014, 50, "sharpe", 2011)[0])
m5 = np.array([n.split("|")[3] != "3" for n in ns]); line("five names or more only", chain(X[m5], ns[m5], 2014, 5, "sharpe", 2011)[0])
W = np.load(D / "final_D.npz")["W"]
for lag in (1, 4, 9): line(f"filled {lag} sessions later", trade(np.vstack([np.zeros((lag, K), "f4"), W[:-lag]]))[0])
S = simple(); S3 = atleast(S, .03); line("simple form, double costs", trade(S3, cost=2 * COST)[0]); line("simple form, open fills", trade(S3, fill="open")[0])
x = table(S3); x["b"] = x.t; d = x.assign(e=x.r21 - x.q21, we=(x.r21 - x.q21) * x.w).groupby("t")[["e", "we"]].mean().dropna()
for k in ("e",):
    y = d[k].values; u = y - y.mean(); s = (u * u).sum() + 2 * sum((1 - l / 9) * (u[l:] * u[:-l]).sum() for l in range(1, 9)); print(f"picks over QQQ in 21 sessions: {100 * y.mean():.2f}% a look, t {y.mean() * len(y) / s ** .5:.1f} with overlap counted, {len(y)} looks, about {len(y) * 5 // 21} independent months")
# self-check: a book that wants one name forever must earn that name's return less one purchase
k = int(np.flatnonzero(NAME == "MSFT")[0]); one = np.zeros((T, K)); one[:, k] = 1; q, _, _ = trade(one); a = span(2014, 2014)[0]; want = np.prod(1 + R[a + 1:, k]) * (1 - COST); got = np.prod(1 + q[a:]); assert abs(got / want - 1) < 1e-3, (got, want); fut = W.copy(); print("self-check passed: one-name book", round(got, 3), "against", round(want, 3))
# no look-ahead: the list of an evening must not change when the future is cut off
import sim
cut = np.searchsorted(days, np.datetime64("2023-06-30")); full = target(rk("r126"), 3, 5, 9, "eq")[cut]; keepR = sim.R.copy(); R[cut + 1:] = 0.; part = target(rk("r126"), 3, 5, 9, "eq")[cut]; R[:] = keepR; assert np.allclose(full, part), "the list uses the future"; print("look-ahead check passed for", days[cut]); log("last checks", 9, "history start, late fills, fewer or more versions, five names or more", "see report")

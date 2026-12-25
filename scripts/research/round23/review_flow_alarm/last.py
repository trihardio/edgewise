"""Why my planned numbers differ from the lab's (its alarm never sees the coin crash day), what the keep and drop rules can tell, and the corrected daily returns."""
import sys; sys.argv = [sys.argv[0], sys.argv[1], "cost"]
from planned import *
import real as RL
res = []
for seed in (1, 2, 3):
    z, hit, mu, u, out = world(seed); A = np.ones((N, DAYS, 6), bool)
    for rate in (0, .1, .2, .3):
        r, dead = returns(z, hit, mu, u, rate); blind, _ = returns(z, hit & False, mu, u, rate); base = account(r, A, out); on = stop(r, 1.25 * SW, .625 * SW); bl = stop(blind, 1.25 * SW, .625 * SW)
        a, t_ = account(r, on, out), account(r, stop(r, PERM, 0, True), out)
        res += [("alarm sees the crash", rate, seed, add(a, base)), ("alarm blind to the crash (lab)", rate, seed, add(account(r, bl, out), base)), ("today's stop sees the crash", rate, seed, add(t_, base)), ("today's stop blind (lab)", rate, seed, add(account(r, stop(blind, PERM, 0, True), out), base)), ("alarm over today's stop", rate, seed, add(a, t_))]
        off = ~on[:, :371]; tot = ((r[:, :371] - BILL) * off).sum((1, 2)); k = (off[:, 1:] & ~off[:, :-1]).any(1).sum(1) >= 3
        res += [("3+ books stopped by 31 Dec 2027, % of paths", rate, seed, 100 * k.mean()), ("then the keep rule keeps, %", rate, seed, 100 * (tot[k] < 0).mean()), ("then the drop rule drops, %", rate, seed, 100 * (tot[k] > .05).mean())]
d = pd.DataFrame(res, columns=["test", "rate", "seed", "v"]); print("coins", fc); print(d.pivot_table(index="test", columns="rate", values="v", sort=False).round(1).to_string())
base = RL.chain(1, RL.states(1, None), fc); x = RL.chain(1, RL.states(1, 1.25, lag=2), fc, True); x2 = RL.chain(2, RL.states(2, 1.25, lag=2), fc, True); print("corrected", stats(x), "2x costs", stats(x2), "| without", stats(base), "| gain", equal(x, base)); f = (1 + x).groupby([x.index.year]).prod()
for a, b in (("days", None), ("weeks", 7), ("months", "M")): g = x if b is None else (x.groupby(np.arange(len(x)) // 7) if b == 7 else x.groupby([x.index.year, x.index.month])).apply(lambda v: (1 + v).prod() - 1); print(a, round(100 * float((g > 0).mean()), 1), end="  ")
print("worst day", round(100 * x.min(), 1), x.idxmin().date())
if fc == 1: x.rename("ret").rename_axis("date").to_csv(H / "returns_fall_alarm_corrected.csv", float_format="%.8f"); base.rename("ret").rename_axis("date").to_csv(H / "returns_without_alarm_rebuilt.csv", float_format="%.8f")
R1 = RL.R[1]
for b, p in zip(B, PERM): v = R1[b]["2022":"2026-11-30"].dropna(); c = (1 + v).cumprod(); print(b, "worst tested fall 2022 on", round(100 * float((1 - c / c.cummax()).max()), 1), "today's stop", 100 * p, end=" | ")

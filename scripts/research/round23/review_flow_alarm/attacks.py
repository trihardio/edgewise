"""Attacks on planned paths, coins 1x: the check dates that already end books, plain living books, the keep rule's power, other meanings of 'dead', planned swings that are wrong."""
import sys; sys.argv = [sys.argv[0], sys.argv[1], "cost"]
from planned import *
import planned as PP
dates = np.array([96, 187, 371]); PD_ = pd.read_csv(H.parent / "paper_gap_2/pass_drop.csv").set_index("account"); ACC = ["crypto-flow-book-v2-ban", "crypto-big-money-lean-ban", "idx-vote-book-band", "idx-neural-three", "us-leveraged-engine-a", "us-filing-drift-fresh-hedged"]
ENDS = PD_.loc[ACC, ["ends_31mar27", "ends_30jun27", "ends_31dec27"]].astype(float).to_numpy().T / 100; print("ends", ENDS.round(3).tolist(), "fall", PD_.loc[ACC, "ends_at_once_fall_pct"].tolist())


def dated(r, on):
    c = np.cumprod(1 + r, 1); o = on.copy()
    for k, d in enumerate(dates): o[:, d:] &= (c[:, d - 1] - 1 > ENDS[k])[:, None]
    return o


res = []
for seed in (1, 2, 3):
    z, hit, mu, u, out = world(seed); A = np.ones((N, DAYS, 6), bool)
    for rate in (0, .1, .2, .3):
        r, dead = returns(z, hit, mu, u, rate); on = stop(r, 1.25 * SW, .625 * SW); td = stop(r, PERM, 0, True); base = account(r, A, out); D0 = account(r, dated(r, A), out); DT = account(r, dated(r, td), out); DA = account(r, dated(r, on), out)
        res += [("dates only", rate, seed, add(D0, base)), ("dates + today's stop", rate, seed, add(DT, base)), ("dates + alarm", rate, seed, add(DA, base)), ("alarm over today, both with dates", rate, seed, add(DA, DT))]
        for nm, k in (("planned swing 30% too small", .7), ("planned swing 30% too big", 1.3)): res.append((nm, rate, seed, add(account(r, stop(r, 1.25 * k * SW, .625 * k * SW), out), base)))
        off = ~on[:, :371]; ex = ((r[:, :371] - BILL) * off).sum(1); st = (off[:, 1:] & ~off[:, :-1]).any(1).sum(1); tot = ex.sum(1); q3 = st >= 2
        res += [("share of paths with a stop by 31 Dec 2027", rate, seed, 100 * (st > 0).mean()), ("keep rule says keep, given 2+ books stopped", rate, seed, 100 * (tot[q3] < 0).mean())]
        PP.dead_mean = np.where(pl == "cr", 0, .04) - drag; r2, _ = returns(z, hit, mu, u, rate); PP.dead_mean = -drag; res.append(("dead stock books still earn bills less costs", rate, seed, add(account(r2, stop(r2, 1.25 * SW, .625 * SW), out), account(r2, A, out))))
    if seed == 1:
        for nm, h_, m_ in (("plain planned mean, no crash", False, False), ("planned mean, crash days", True, False), ("uncertain mean, crash days", True, True)):
            r, _ = returns(z, hit & h_, mu if m_ else np.tile(plan, (N, 1)), u, 0); on = stop(r, 1.25 * SW, .625 * SW); print("living book stopped within 1 / 3 years, %", nm, [(round(100 * float((~on[:, :365, b]).any(1).mean())), round(100 * float((~on[:, :, b]).any(1).mean()))) for b in range(6)])
d = pd.DataFrame(res, columns=["test", "rate", "seed", "v"]); print(d.pivot_table(index="test", columns="rate", values="v", sort=False).round(1).to_string())

"""Keeping part of the crypto money off the exchanges, day by day 2022 to November 2026, netted book at L times. Two exchanges with half of the book each, share k of that half's money on it.
A top-up (or a sweep) moves the balance back to k when it leaves the band; it arrives `lag` days later and costs 0.1% of what moves. Inside a day the balance falls by the true 15-minute path (B: longs at the low, shorts at the high of the same quarter-hour). A balance under the upkeep margin (3% of positions) is a liquidation: the rest of that exchange's money is lost."""
from rules import *; from sims import flow_ret, lean_ret
R = pd.read_parquet(RS / "round22/portfolio/data/R.parquet", columns=["flowc", "lean_two"]); x = pd.read_parquet(D / "s2.parquet"); f = D / "netpath.parquet"
if not f.exists():
    n = AF * Wf0 + AL * Wl0; ts = list(range(DAYS.get_loc(pd.Timestamp("2022-01-01")), ND - 1)); o = stress(dict(net=n), ts)["net"]; pd.DataFrame(o, DAYS[ts], columns=list("ABCE")).assign(gross=np.abs(n[ts]).sum(1)).to_parquet(f)
p = pd.read_parquet(f); r = (AF * R.flowc + AL * R.lean_two.fillna(0)).reindex(p.index).fillna(0); print("worst quarter-hour readings at 1x: largest B", (100 * p.B.nlargest(6)).round(1).to_dict())
out = []
for L in (1., 2., 2.25, 2.5, 3.):
    for k in (1., .6, .5, .4, .35, .3, .25):
        for lag in (1, 3, 5):
            for y in (2022, 2024):
                bal, tot, moves, paid, liq, low, due = k, 1., 0, 0., 0, 9., []
                for t, (d, q) in enumerate(p[str(y):].iterrows()):
                    for a in [a for a in due if a[0] <= t]: bal += a[1]; due.remove(a)
                    room = bal - L * tot * (q.B + .03 * q.gross); low = min(low, room / tot)
                    if room < 0: liq += 1; tot -= bal; bal = 0.
                    g = L * r[d] * tot; bal += g; tot += g; want = k * tot; coming = sum(a[1] for a in due)
                    if abs(bal + coming - want) > .25 * want: v = want - bal - coming; fee = .001 * abs(v); paid += fee / tot; moves += 1; tot -= fee; (due.append((t + lag, v)) if v > 0 else None); bal += min(v, 0)
                n = len(p[str(y):]) / 365; out.append(dict(L=L, k=k, lag=lag, since=y, moves_yr=round(moves / n, 1), cost_yr=round(100 * paid / n, 2), liquidated=liq, least_room=round(100 * low, 1)))
q = pd.DataFrame(out); q.to_csv(H / "e3_off_exchange.csv", index=False); print(q[(q.since == 2022)].to_string())

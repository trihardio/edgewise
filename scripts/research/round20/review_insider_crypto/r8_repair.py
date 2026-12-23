"""Team & Fund Exit once RAVE (10 April 2026) is in the list: the lab's constant-weight account, a real account, and a real account with a stop. Then the rolling chain."""
import sys
sys.path.insert(1, __import__("os").path.abspath(__file__ + "/../../insider_crypto"))
from r6_team import *
import ev, evbook

A, B = (pd.read_parquet(H / f"data/{n}.parquet") for n in ("lab_events", "lab_events_hash_fixed"))
PA, PB, PM = prep(A), prep(B), prep(pd.read_parquet(H / "data/my_events.parquet"))
o, f, v = (x[x.index >= "2022-10-01"] for x in ev.panel())
S = evbook.Sim(o, f, v, 2e6)
for n, e in (("lab list", A), ("lab list, # fixed", B)):
    e = e[e.team & e.coin.isin(o.columns) & ~e.coin.isin(("BTC", "ETH", "SOL")) & (e.t < o.index[-2])].assign(side=-1)
    for h in (42, 84):
        d, t = S.run(e, h, detail=True)
        print("lab simulator (weight held at 10% every 4 hours)", n, h // 6, "days", stat(d[d.index >= "2022-12-01"]), "RAVE", round(float(d["2026-04-10":"2026-04-17"].add(1).prod() - 1), 3))
i, j = PB[PB.coin == "RAVE"].i.iloc[0], J["RAVE"]
print("RAVE: post", PB[PB.coin == "RAVE"].t.iloc[0], "fill", G[i], P[i, j], "average volume before $M", round(DV[i, j] / 1e6, 1), "price by day after", [round(float(P[i + 6 * k, j]), 2) for k in range(1, 15)])
for n, X in (("lab list", PA), ("lab list, # fixed", PB), ("my list", PM)):
    for hold in ((42,), (42, 84)):
        for stop in (.3, .5, 1.0):
            h, t = run(X[X.team], hold, stop=stop)
            print(n, [k // 6 for k in hold], "stop", stop, stat(daily(h, "2022-12-01")))
r = P[42:] / np.where(np.isfinite(O[:-42]) & (DV[:-42] > 2e6), P[:-42], np.nan) - 1
for y in (2023, 2024, 2025, 2026):
    x = r[(G[42:].year == y)][::42]
    print(y, "coin-weeks", int(np.isfinite(x).sum()), "over +200%", int((x > 2).sum()), "over +500%", int((x > 5).sum()), "over +900%", int((x > 9).sum()))

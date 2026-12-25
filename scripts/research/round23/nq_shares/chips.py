"""Does a third market (SMH, chips) lift the day half? Same January procedure, SMH joins once it has two earlier years. Then the same in whole shares: QQQ (with SPY's signals) and SMH as two order books at IBKR."""
from claim import *
from shares import sec
if __name__ == "__main__":
    ps, R, r, ws = setup(); s = shares.market("SMH"); s.g.cost = .02 + s.O * sec(s.days) / 2; z = {f"SMH.{k}": g - c for k, (g, c) in system.pieces(s).items() if k in ("band", "fade", "night")}
    R3 = R.join(pd.DataFrame(z)).fillna(0); d2 = [f"{t}.{k}" for t in ("NQ", "ES") for k in ("band", "fade")]; d3 = d2 + ["SMH.band", "SMH.fade"]
    a, wa = system.chain(R3, first=2022, use=d2); b, wb = system.chain(R3, first=2022, use=d3); print(wb.to_string())
    line("day half, QQQ + SPY, no lots", a); line("day half, QQQ + SPY + SMH, no lots", b); k = a.std() / b.std(); line("  the same at equal swings", b * k); d = b * k - a; print("  gain %.2f bp a day, t %.1f" % (d.mean() * 1e4, d.mean() / d.std() * len(d) ** .5))
    q, w1 = rule(ps, ws); q3, _ = rule(ps, wb.reindex(ws.index).fillna(0)); q3["SMH"] = parts(s, votes_end=74); w3 = w1.copy()
    for y in wb: 
        for c in ("band", "fade", "night", "orb"): w3.loc[f"SMH.{c}", y] = wb[y].get(f"SMH.{c}", 0.) if c in ("band", "fade") else 0.
    w3 = w3.fillna(0); sc = TODAY | {"SMH": float(s.O[-1])}; print("SMH price", sc["SMH"])
    for E in (13.5e3, 25e3, 1e5):
        for nm, Q, W in (("one fund", q, w1), ("with SMH", q3, w3)):
            for th in (.15, .25): line(f"{nm} ${E:,.0f}, orders from {th:.0%}", simulate(Q, W, E, first="2022-01-01", use=("day",), **(KW | dict(scale=sc, theta=th))))

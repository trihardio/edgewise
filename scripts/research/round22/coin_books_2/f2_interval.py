"""Funding-rule changes seen in the funding data itself: the hour a perp starts to settle more often (8 -> 4 -> 1 hours) or less often. Far more events than the notices, dead coins in.
Then what a short (or long) earns from the next hour on: price against the average coin, funding, costs."""
from sim import *
sys.path.insert(0, str(RR / "round21/coin_calendar"))
import cc
if __name__ == "__main__":
    E = []
    for i in range(cc.NC):
        f = np.asarray(cc.fu[i], np.float64); h = np.flatnonzero(np.nan_to_num(f) != 0)
        if len(h) < 40: continue
        g = np.diff(h); g = np.where(np.isin(g, (1, 2, 4, 8)), g, 0)
        for k in range(8, len(g) - 1):
            old = g[k - 6:k]
            if g[k] and (old == old[0]).all() and old[0] and g[k] != old[0] and g[k + 1] == g[k]: E.append((i, h[k + 1] + 1, old[0], g[k], f[h[k + 1]] / g[k] * 8, f[h[k]] / old[0] * 8))      # known once the first settlement on the new clock has printed; two in a row guard against a missing row, so act after the second
    E = pd.DataFrame(E, columns=["i", "h", "old", "new", "rate8", "rate_before"]); E["h"] = E.h + E.new; E["coin"] = cc.C.symbol.to_numpy()[E.i]; print(len(E), "changes"); print(E.groupby([cc.YR[E.h // 24], "old", "new"]).size().unstack([1, 2]).fillna(0).astype(int).to_string())
    P = cc.panel(E); P.to_parquet(ME / "data/f2_events.parquet"); post = (6, 24, 72, 168); q = (P.new < P.old)
    for nm, z in {"faster, all": P[q], "faster to 1h": P[q & (P.new == 1)], "faster, funding < -0.2% (8h)": P[q & (P.rate8 < -.002)], "faster, funding > +0.1%": P[q & (P.rate8 > .001)], "faster, between": P[q & P.rate8.between(-.002, .001)], "faster, coin up 30%+ in 72h": P[q & (P.p72 > .3)], "faster, coin down 20%+": P[q & (P.p72 < -.2)], "slower, all": P[~q]}.items():
        cc.line(z, nm, (168, 24), post); print("     funding a long pays, %:", {k: round(100 * z[f"f{k}"].mean(), 2) for k in post}, "| short after funding, gross:", {k: round(100 * (-z[f"r{k}"].map(np.exp).sub(1) + z[f"f{k}"]).mean(), 2) for k in post}, "| by year 72h", (100 * z.groupby("y").apply(lambda w: (-np.expm1(w.r72) + w.f72).mean())).round(1).to_dict())
    for nm, z in {"faster, all": P[q], "coin up 30%+": P[q & (P.p72 > .3)], "funding < -0.2%": P[q & (P.rate8 < -.002)]}.items():
        for side in (-1, 1):
            for H in (24, 72, 168):
                T = np.array([(h, t.sum()) for i, h in zip(z.i, z.h) if (t := cc.trade(i, h, H, side, stop=.5)) is not None]); cc.tline(T, f"{nm} {'long' if side > 0 else 'short'} {H}h, stop 50%, hedged")
    # the notices themselves (68 coin notices on 50 days, round 21's table); their live source is closed to scripts, so this only prices the lead
    n = pd.read_parquet(RR / "round21/coin_calendar/data/dated.parquet"); n = n[n.kind == "fund"].copy(); n["h"] = np.ceil((n["pub"] - cc.T0).dt.total_seconds() / 3600 + .02).astype(int); n = n.drop_duplicates(["i", "h"]); print("notices by year", n["pub"].dt.year.value_counts().sort_index().to_dict(), n.title.iloc[-1][:110])
    N = cc.panel(n); cc.line(N, "funding notices", (168, 24), post); print("     funding a long pays, %:", {k: round(100 * N[f"f{k}"].mean(), 2) for k in post})
    for H in (24, 72, 168):
        for stop in (None, .5):
            for hedge in ("majors", None): T = np.array([(h, t.sum()) for i, h in zip(N.i, N.h) if (t := cc.trade(i, h, H, -1, hedge=hedge, stop=stop)) is not None]); cc.tline(T, f"notice short {H}h stop {stop} hedge {hedge}")

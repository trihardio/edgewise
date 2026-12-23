"""Use index changes as a do-not-buy list for the strong-stock book: skip a stock for 60 sessions after it joins MSCI, LQ45 or IDX30, and leave MSCI deletions when they are announced."""
from ln import *
from msci_book import events
p = load("2006-01-01"); idx, pos, U = p["idx"], p["pos"], p["U"]; T, N = U.shape; C = pd.DataFrame(p["Cf"]); r = C.pct_change().clip(-.35, .35); sm = ((C / C.shift(252) - 1) / r.rolling(250, min_periods=200).std()).to_numpy(); hi = (C / C.rolling(250, min_periods=200).max()).to_numpy(); m50, m200 = C.rolling(50, min_periods=45).mean().to_numpy(), C.rolling(200, min_periods=180).mean().to_numpy(); rk = pct(np.where(U, sm, np.nan)); L = U & (rk > .9) & (hi > .95) & (p["Cf"] > m50) & (m50 > m200); S0 = np.where(L, sm, np.nan).astype("float32"); ex = trails(p, 2.5, 100); g = p["br"] > .4; a = int(idx.searchsorted(pd.Timestamp("2011-01-03")))
new, out = np.zeros((T, N), bool), np.zeros((T, N), bool)
for q in events().itertuples():
    j = pos.get(q.code); 
    if j is None: continue
    n0, e0 = idx.searchsorted(q.announce, "right"), idx.searchsorted(q.effective, "right") - 1
    if q.flow == "BUY": new[e0:e0 + 60, j] = True
    else: out[n0 - 1:e0, j] = True                                   # the list is public before the next open
loc = pd.read_parquet(D / "local_changes.parquet"); loc = loc[(loc.side == "add") & loc["index"].isin(["LQ45", "IDX30"])]
nl = np.zeros((T, N), bool)
for q in loc.itertuples():
    j = pos.get(q.code)
    if j is not None: e0 = idx.searchsorted(q.ym.start_time) - 1; nl[e0:e0 + 60, j] = True
print("strong-list stock-days hit: joined MSCI", (L & new).sum(), "joined LQ45/IDX30", (L & nl).sum(), "leaving MSCI", (L & out).sum(), "of", L.sum())
F20 = exc(p, np.clip(fwd(p, 20), -.8, 1.5)); [print(n, "next 20 sessions, excess", round(100 * np.nanmean(F20[L & m]), 1), "other strong stocks", round(100 * np.nanmean(F20[L & ~m]), 1)) for n, m in (("joined MSCI", new), ("joined LQ45/IDX30", nl))]
for nm, bn, bx in (("plain", None, None), ("skip MSCI joiners", new, None), ("skip local joiners", nl, None), ("leave MSCI leavers", out, out), ("all three", new | nl | out, out)):
    q = [met(sim(p, np.where(bn, np.nan, S0) if bn is not None else S0, a, T - 1, N=n, exit=ex if bx is None else ex | bx, gate=g)) for n in (5, 10, 15)]; print(f"{nm:<20}", " | ".join(f"N{n} {x[0]:.1f}%/y S{x[1]:.2f} dd{x[2]:.0f}" for n, x in zip((5, 10, 15), q)), flush=True)
log("i1_filter", 4, "index changes as a do-not-buy list")

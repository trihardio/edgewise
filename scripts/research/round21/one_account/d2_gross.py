"""Margin: gross exposure of the books whose holdings rebuild cleanly, added up and netted. The event books' exits are placed at the wrong hour in the rebuild and leave dust, so they are left out here."""
from engine import *
RT = pd.DataFrame({b: ret(b) for b in PERP}); A = RT.notna().astype(float); A = A.div(A.sum(axis=1), axis=0); YR = np.repeat(DAYS.year, 6); res = {}
for b in PERP:
    H = positions(trades(b)[0]); own = pd.Series((H * NET).sum(1).reshape(ND, 6).sum(1), DAYS); res[b] = [round(float(np.abs(H[YR == y]).sum(1).mean()), 2) for y in range(2022, 2027)]; print(b, "gross by year", res[b], "corr with saved", round(own.corr(RT[b]), 3), flush=True)
for nm, bk in (("daily books + lean", ["flow_v2", "flow_machine", "ml_book", "picker", "miner", "lean"]), ("daily books", ["flow_v2", "flow_machine", "ml_book", "picker", "miner"])):
    g = np.zeros(T); S = np.zeros((T, N), np.float32)
    for b in bk: H = positions(trades(b)[0]) / len(bk); g += np.abs(H).sum(1); S += H
    m = IX >= "2024"; n = np.abs(S).sum(1); print(nm, "2024 on: added up", round(g[m].mean(), 2), "netted", round(n[m].mean(), 2), "less margin", round(100 * (1 - n[m].mean() / g[m].mean())), "% | all years", round(g.mean(), 2), round(n.mean(), 2), "busiest 1%:", round(np.quantile(g, .99), 2), round(np.quantile(n, .99), 2))

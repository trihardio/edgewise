"""Small Coin Carry: the best version of each January against the best five, both as one account with real January changes."""
import sys
from cx import *
from fm import boot, weekly_t
G = pd.read_pickle(HERE / "data/grid_1_0.pkl"); tb = pd.Series(TB, DAYS).reindex(G.index)
def ranking(g, y):
    m = g.index.year < y; return list(g[m].sub(tb[m], axis=0).mean().sort_values(ascending=False, kind="stable").index)
RANK = {y: ranking(G, y) for y in range(2021, 2028)}
best = lambda n, r=RANK: {y: r[y][:n] for y in range(2021, 2027)}
show = lambda n, r: print(f"{n:30}", stats(r), "orders", round(r.attrs.get("orders", np.nan), 1), flush=True)
def compare(n, a, b):
    d = a - b; x = d[d.index.year != 2021]
    print(f"  {n}: a year {d.mean() * 36500:+.2f}, weekly t {weekly_t(d)}, boot {boot(d)}, without 2021 {x.mean() * 36500:+.2f} (t {weekly_t(x)})", (d.groupby(d.index.year).sum() * 100).round(1).to_dict(), flush=True)
if __name__ == "__main__":
    for y in RANK: print(y, RANK[y][:5])
    R = {}
    for n in (1, 5, 3, 10): R[n] = account(best(n), "2021-01-01"); show(f"best {n}", R[n])
    compare("best 5 minus live", R[5], R[1])
    glued = pd.concat([G.loc[G.index.year == y, RANK[y][0]] for y in range(2021, 2027)]); show("live, years glued (as round 20)", glued); compare("best 5 minus glued live", R[5], glued)
    for n, k in {"2x": dict(mult=2.), "late": dict(lag=1), "dead at last close": dict(dead="close")}.items():
        a, b = account(best(5), "2021-01-01", **k), account(best(1), "2021-01-01", **k); show("best 5 " + n, a); show("live " + n, b); compare(n, a, b)
    show("best 5, nothing netted", account(best(5), "2021-01-01", net=False))
    pd.DataFrame({"live": R[1], "five": R[5], "three": R[3], "ten": R[10]}).to_csv(HERE / "data/cx_a.csv")
    lab = pd.read_csv(ROOT / "scripts/research/round23/all_versions/returns_small_coin_carry_five.csv", index_col=0, parse_dates=True).iloc[:, 0]; lab.index = lab.index.tz_localize("UTC") if lab.index.tz is None else lab.index
    q = R[5].reindex(lab.index); print("against the lab: corr", round(q.corr(lab), 4), "sum", round(q.sum() * 100, 2), round(lab.sum() * 100, 2), "worst gap", (q - lab).abs().max(), lab.index[0].date(), lab.index[-1].date())

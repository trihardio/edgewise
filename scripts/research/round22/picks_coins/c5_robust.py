"""What carries the ranking (flow+floww, top 200, 10 a side, 7 days): legs, costs, delay, luck, the has-a-file trap, a few big coins, Bybit-only coins."""
import sys

from rank import *
from sim import P4F, book, picks

rng = np.random.default_rng(5)
A = "2022"
show = lambda n, r: print(f"{n:34s}", {k: v for k, v in st(r[A:]).items()}, flush=True)
sc = combined(COMBOS["flow+floww"], TOP[200])
W = picks(sc, 10)
base = book(W, 7)
show("base", base)
show("2x costs", book(W, 7, 2.))
show("one day late", book(np.vstack([W[:1] * 0, W[:-1]]), 7))
show("long leg only", book(picks(sc, 10, "long"), 7))
show("short leg only", book(picks(sc, 10, "short"), 7))
u = np.where(TOP[200], 1., 0)
mk = u / np.maximum(u.sum(1, keepdims=True), 1)
show("market: all coins equal, long", book(mk, 7))
show("long 10 minus market", book(picks(sc, 10, "long") / 2 - mk / 2, 7))
show("market minus short 10", book(picks(sc, 10, "short") / 2 + mk / 2, 7))
show("ban list on longs", book(picks(sc, 10, ban=BAN), 7))
# the trap: only facts every coin has (taker flow and funding), and only the causal top 100
for nm in (("tk",), ("tk", "carry")):
    show("no oi/crowd files: " + "+".join(nm), book(picks(combined(nm, TOP[200]), 10), 7))
show("flow+floww causal top 100", book(picks(combined(COMBOS["flow+floww"], TOP[100]), 10), 7))
S = scores("has_ls")
hs = TOP[200] & (np.nan_to_num(S["has_ls"]) > 0)
show("coins with a file, equal, - market", book(np.where(hs, 1., 0) / np.maximum(hs.sum(1, keepdims=True), 1) / 2 - mk / 2, 7))
no = TOP[200] & ~hs
show("coins without a file - market", book(np.where(no, 1., 0) / np.maximum(no.sum(1, keepdims=True), 1) / 2 - mk / 2, 7))
# big coins
gain = {}
ks = [j for j in np.flatnonzero((np.abs(W[days >= "2022"]) > 0).any(0))]
P = pd.DataFrame(P4F[1:] / P4F[:-1] - 1).shift(-1).fillna(0).to_numpy()
hw = pd.DataFrame(W).rolling(7, min_periods=1).mean().to_numpy()
g = pd.Series((hw * P[: len(days)])[days >= "2022"].sum(0), keys).sort_values(ascending=False)
print("coins used", len(ks), "gave most (sum of daily %)", (100 * g.head(6)).round(0).to_dict(), "took most", (100 * g.tail(4)).round(0).to_dict(), "| sum all", round(100 * g.sum()), "best 10", round(100 * g.head(10).sum()))
bad = np.isin(np.array(keys), g.index[:10])
s2 = np.where(bad, np.nan, sc)
show("without its 10 best coins", book(picks(s2, 10), 7))
nb = np.where(coins.cls.eq("meme").to_numpy(), np.nan, sc)
show("no memecoins", book(picks(nb, 10), 7))
q = []
for _ in range(int(sys.argv[1]) if len(sys.argv) > 1 else 40):
    q.append(st(book(picks(np.where(np.isfinite(sc), rng.random(sc.shape), np.nan), 10), 7)[A:]))
q = pd.DataFrame(q)
print("random picks, same slice and size: cagr mean %.1f 95%% %.1f | Sharpe mean %.2f 95%% %.2f max %.2f" % (q.cagr.mean(), q.cagr.quantile(.95), q.sharpe.mean(), q.sharpe.quantile(.95), q.sharpe.max()))
base.rename("ret").rename_axis("date").to_csv(H / "data/base_flowmix.csv")

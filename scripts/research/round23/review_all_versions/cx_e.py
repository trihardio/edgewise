"""Small Coin Carry with memecoin perps at 1% slippage a side (the brief's cost): the entry rule sees the cost, the yearly ranking is redone with it."""
import sys
import cx
from cx_a import *
sys.path.insert(0, str(ROOT / "scripts/research/round22/coin_books_2")); import sim
m = sim.sides([c + "USDT" for c in COINS]) > .01; print("memecoins", int(m.sum()), "of", len(COINS)); old = cx.one_way
cx.one_way = lambda k, mult: old(k, mult) + mult * .009 * m; cx.PRE.clear()
G2 = pd.DataFrame({v: account({y: [v] for y in range(2020, 2027)}, "2020-01-01") for v in SETTINGS}); r2 = {y: ranking(G2, y) for y in range(2021, 2028)}
a, b = account(best(5, r2), "2021-01-01"), account(best(1, r2), "2021-01-01"); show("best 5", a); show("live", b); compare("ranked with the cost", a, b)
c, d = account(best(5), "2021-01-01"), account(best(1), "2021-01-01"); show("best 5, old ranking", c); show("live, old ranking", d); compare("old ranking", c, d); print("2027", r2[2027][:5])
pd.DataFrame({"ret": a}).to_csv(HERE / "data/cx_e.csv")

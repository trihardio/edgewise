"""Block-bootstrap range of the yearly gain of the switch, by year, and the averaged form against a blind pick (the mean of single versions)."""
from common import *
rd = lambda p: pd.read_csv(p, index_col=0, parse_dates=True).ret
for n, a, b in (("flow machine", "returns_flow_machine_two_layers", "data/extra/returns_flow_machine_live"), ("carry", "returns_small_coin_carry_five", "data/extra/returns_small_coin_carry_live"), ("miner", "returns_miner_all_three_bands", "data/extra/returns_miner_all_live"), ("unlock", "data/extra/returns_unlock_short_five", "data/extra/returns_unlock_short_live")):
    x, y = rd(H / f"{a}.csv"), rd(H / f"{b}.csv"); d = (np.log1p(x) - np.log1p(y)).dropna().to_numpy(); g = np.random.default_rng(0); k = 42; m = len(d) // k + 1
    z = [100 * 365 * d[((g.integers(0, len(d), m)[:, None] + np.arange(k)) % len(d)).ravel()[:len(d)]].mean() for _ in range(4000)]
    e = (x - y).groupby(x.index.year).sum() * 100; print(n, "gain a year %.1f, 5 to 95%% %.1f to %.1f" % (100 * 365 * d.mean(), *np.percentile(z, [5, 95])), "by year", e.round(1).to_dict(), "at equal swings", round(100 * 365 * float((x * y.std() / x.std() - y).mean()), 1))

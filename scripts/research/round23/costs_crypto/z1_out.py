"""Hand-in: returns files (chain and fixed), and the last checks of the netted account: a day late, without the best year, green shares, days."""
from g1_final import *
from g0_runs import get, own, acct, parts, at, load, join, SH
sav = lambda x, nm: x.rename("ret").rename_axis("date").to_csv(ME / f"returns_{nm}.csv", float_format="%.8f")
def full(nm, x, o):
    y = x.groupby(x.index.year).sum().idxmax(); w = x[x.index.year != y]; gr = [100 * ((1 + x).resample(f).prod() > 1).mean() if f else 100 * (x > 0).mean() for f in (None, "W", "ME")]; s = st(x)
    print(f"{nm}: {s['y']:.1f}% Sharpe {s['sr']:.2f} fall {s['dd']:.1f}, {len(x)} days {x.index[0].date()} to {x.index[-1].date()} | green {gr[0]:.0f}/{gr[1]:.0f}/{gr[2]:.0f}, worst day {100 * x.min():.1f} | without {y} {st(w)['y']:.1f} |", " ".join(f"{q}:{100 * ((1 + v).prod() - 1):+.1f}" for q, v in x.groupby(x.index.year)), f"| gain {gain(x, o)[0]:+.1f} t {gain(x, o)[1]:.1f}", flush=True)
for b, nm in (("both", "flow_and_lean_one_account"), ("lean", "big_money_lean_cost_gap"), ("flow_list", "flow_v2_list_cost_gap"), ("lean_two", "both_leans_cost_gap"), ("miner", "miner_all_cost_gap"), ("gate", "gate_crowd_cost_gap"), ("ml", "ml_book_cost_gap"), ("picker", "winner_picker_cost_gap"), ("machine", "flow_machine_cost_gap")):
    for k in (1, 2):
        x, o, pk = chain(b, "1", k); full(f"{nm} chain {k}x", x, o); y, _, _ = chain(b, "1", k, F5); full(f"{nm} fixed 0.05 {k}x", y, o)
        if k == 1: sav(x, nm); (ME / "data").joinpath("x").exists(); y.rename("ret").rename_axis("date").to_csv(ME / f"data/fixed005_{nm}.csv", float_format="%.8f"); full(f"{nm} OLD", o, o)
B = get("both"); W = np.vstack([np.zeros((1, B["W"].shape[1])), B["W"][:-1]]); W = np.where(B["al"], W, 0); L = B | dict(W=W); o = acct(B, 0.)[0]; full("both, targets a day late, gap 0.05", acct(L, own(L, .05, size="now"), "edge")[0], o)
b = pd.Series(B["net"][:, B["cols"].index("BTCUSDT")], B["d"])["2024-07":]; x, _, _ = chain("both", "1", 1); full("bitcoin at the same swings", (b * x.std() / b.std()), o)
rng = np.random.default_rng(0); z = []
for _ in range(40):
    Y = np.zeros_like(B["W"])
    for t in range(len(Y)):
        if t % 5 == 0: pr = rng.random(Y.shape[1])
        i = np.flatnonzero(B["al"][t]); n = np.flatnonzero(B["W"][t]); q = i[np.argsort(pr[i])][:len(n)]; Y[t, q] = B["W"][t, n[:len(q)]]
    z.append(st(acct(B | dict(W=Y), 0., k=0.)[0])["sr"])
print(f"same weights on other coins, no costs: Sharpe {np.mean(z):.2f}, best of 40 {max(z):.2f}; the account without costs {st(acct(B, 0., k=0.)[0])['sr']:.2f}")

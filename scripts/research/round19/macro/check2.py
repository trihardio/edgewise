"""Data suspects, a causal luck test, contract rounding for small accounts."""
import numpy as np, pandas as pd, lib as L, warnings; warnings.filterwarnings("ignore")
m, p = L.load(ext=True); b = L.Book(m, p); q = pd.read_parquet(L.D / "pos_main.parquet"); S = pd.read_parquet(L.D / "S_main.parquet"); y = S.MAIN; lev = L.lever(y)
h = q.shift(2).fillna(0).mul(lev, axis=0); c = (h * b.z)["2000":]
tot = 25200 * c.sum() / len(c); srt = tot.sort_values(ascending=False); print("share of gross %/yr:", srt.head(12).round(2).to_dict(), "sum", tot.sum().round(1))
for i in ("TWD", "BONO", "PALLAD", "FED", "GASOIL", "BRE"):
    zz = b.z[i]["2000":].dropna(); print(i, "autocorr1", round(zz.autocorr(1), 3), "zero days", round((zz == 0).mean(), 2), "max|z|", round(zz.abs().max(), 1), "top5 days share", round(c[i].nlargest(5).sum() / c[i].sum(), 2), end="; ")
z = b.z["2000":]; ac = z.apply(lambda s: s.dropna().autocorr(1)); zero = (z == 0).sum() / z.notna().sum(); print("\nautocorr >.1:", ac[ac > .1].round(2).to_dict(), "| zero-move days >8%:", zero[zero > .08].round(2).to_dict())
bad = ac.index[(ac.abs() > .1) | (zero > .08)]; cost = ((S["MAIN gross"] - y) * lev)["2000":]
print("net Sharpe 2000-26 without those markets' pnl:", round(L.sr(c.drop(columns=bad).sum(axis=1) - cost), 2), "| without the best 10 markets:", round(L.sr(c.drop(columns=srt.index[:10]).sum(axis=1) - cost), 2))
# delay test: yesterday's positions held k days late, k from 2 to 14 years, no wrap, so nothing from the future
rng = np.random.default_rng(7); V = q.fillna(0).to_numpy(); Zb = b.z.fillna(0).to_numpy(); st = q.index.get_indexer([pd.Timestamp("2000-01-03")], method="bfill")[0]; lo = q.index.get_indexer([pd.Timestamp("1986-01-02")], method="bfill")[0]; R = []
for _ in range(200):
    k = rng.integers(504, st - lo); w = V[st - k - 2:len(V) - k - 2]; R.append(L.sr(pd.Series((w * Zb[st:]).sum(1))))
print("gross Sharpe real", round(L.sr(S["MAIN gross"]["2000":]), 2), "| delayed 2-14 years: median/95th/max", np.percentile(R, [50, 95, 100]).round(2))
# whole contracts: smallest listed size
cfg = pd.read_csv(L.D / "instrumentconfig.csv").set_index("Instrument"); size = m.notional.copy()
mini = dict(CORN="CORN_mini", SOYBEAN="SOYBEAN_mini", WHEAT="WHEAT_mini", COPPER="COPPER-mini", GOLD="GOLD_micro", CRUDE_W="CRUDE_W_mini", GAS_US="GAS_US_mini", NASDAQ="NASDAQ_micro", SP500="SP500_micro", KOSPI="KOSPI_mini", VIX="VIX_mini", JGB="JGB-mini", TWD="TWD-mini")
for a, k in mini.items():
    if k in cfg.index: size[a] = size[a] * cfg.Pointsize[k] / cfg.Pointsize[a]
N = h * (b.px.abs() / b.vol.shift(1)); last = b.px.apply(lambda s: s.dropna().iloc[-1]).abs(); cn = b.px.abs().div(last) * size      # contract value then
net = S.MAIN * lev
for eq in (1e5, 3e5, 1e6, 5e6):
    for vt in (1, 2):
        k = (N["2010":] * vt * eq / cn["2010":]).fillna(0).round(); NN = k * cn["2010":] / eq; ret = (NN * (b.chg / b.px.abs().shift(1))["2010":]).sum(axis=1); dc = (NN.diff().abs() * b.cv["2010":] * (b.vol / b.px.abs())["2010":]).sum(axis=1)
        x = ret - dc; print(f"${eq/1e3:.0f}k {10*vt}% target: Sharpe {L.sr(x):.2f} vol {100*x.std()*L.ANN:.0f}% markets held {(k != 0).sum(axis=1).mean():.0f}", end=" | ")
print("\nfractional 2010-26:", round(L.sr(net["2010":]), 2))

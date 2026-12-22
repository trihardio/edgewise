"""Attack the winner picker: random picks with the same exposure, simple picks, no-choice versus yearly choice, coins, size, one hour late."""
from pick2 import *
s = slice("2022", None); Z = pd.read_parquet(ME / "data/T_pick.parquet").astype(float); X = Z + MK; x = pnl(P, X); G1 = X / 2
y, tu = pnl(P, G1, parts=True); log("pick3", f"gross 1 (half long, half short) to{tu[s].mean():.3f}", y)
log("pick3", "gross 1, 2x costs", pnl(P, G1, 2)); log("pick3", "gross 1, 4x costs", pnl(P, G1, 4))
m = (1 + y[s]).resample("ME").prod() - 1; e = y[s]; e = e[e.index.year != 2026]; print("months up", round((m > 0).mean(), 2), "best/worst month", m.max().round(3), m.min().round(3), "worst days", y[s].nsmallest(3).round(3).to_dict(), "| without 2026 cagr", round(((1 + e).prod() ** (365 / len(e)) - 1) * 100, 1), "| without 10 best days", round(((1 + y[s].drop(y[s].nlargest(10).index)).prod() ** (365 / len(y[s])) - 1) * 100, 1))
for nm, w in (("long leg minus nothing", Z), ("short leg", MK)): c = (w.shift(1).fillna(0) * P.net)[s].sum().sum(); print(nm, "summed", round(c, 2), "funding", round((w.shift(1).fillna(0) * P.fp)[s].sum().sum(), 2))
print("average coins long", (Z[s] > 1e-4).sum(axis=1).mean().round(0), "median rank of longs", P.rank[s].where(Z[s] > 1e-3).stack().median(), "median daily volume $m", (P.med[s].where(Z[s] > 1e-3).stack().median() / 1e6).round(1), "max long weight", Z[s].max().max().round(3))
# simple rivals inside rank 101-300
sm = (P.rank > 100) & (P.rank <= 300) & (P.med >= 1e6) & (P.age >= 30); r30 = P.c / P.c.shift(30) - 1; hi90 = P.c / P.h.rolling(90, min_periods=30).max()
ew = sm.astype(float); ew = ew.div(ew.sum(axis=1).clip(lower=1), axis=0); log("pick3", "all of rank 101-300 vs top 100", pnl(P, (ew + MK) / 2))
for nm, f in (("highest volatility", P.vol), ("best 30-day return", r30), ("worst 30-day return", -r30), ("nearest 90-day high", hi90), ("furthest from 90-day high", -hi90), ("youngest", -P.age), ("lowest funding", -P.fund.rolling(7).mean()), ("volume shock", P.qv.rolling(3).mean() / P.med)):
    q = f.where(sm).rank(axis=1, ascending=False) <= 20; a = hold(q.astype(float).div(q.sum(axis=1).clip(lower=1), axis=0), 14); log("pick3", f"simple: {nm}, 20 coins", pnl(P, (a + MK) / 2))
rng = np.random.default_rng(5); R = []
for i in range(150):                                                                   # random picks, kept 14 days, from the same coins
    k = pd.DataFrame(rng.random(P.c.shape), P.idx, P.cols).where(sm); k = k.iloc[::14].reindex(P.idx).ffill(limit=13).where(sm); q = k.rank(axis=1) <= 20
    R.append(stat(pnl(P, (q.astype(float).div(q.sum(axis=1).clip(lower=1), axis=0) + MK) / 2)[s]))
R = pd.DataFrame(R); print("random 20 coins of rank 101-300 vs top 100: sharpe mean/sd/max", R.sr.mean().round(2), R.sr.std().round(2), R.sr.max().round(2), "cagr mean/max", R.cagr.mean().round(1), R.cagr.max().round(1))
C = {f"{sl} {k} N{N} H{H}": pnl(P, (base(f"{sl}_{k}", N, H) + MK) / 2) for sl in ("small", "all") for k in ("up30", "up100", "mean", "updn") for N in (10, 30) for H in (7, 14, 28)}; C = pd.DataFrame(C); C.to_parquet(ME / "data/pick_cells.parquet")
def ch(n): return pd.concat([C.loc[str(v), (lambda p: (p.mean() / p.std()).nlargest(n).index)(C["2021-07-20":f"{v - 1}-12-30"])].mean(axis=1) for v in range(2022, 2027)])
for n in (1, 5, 10): log("pick3", f"yearly best {n} of 48, gross 1", ch(n))
for f in ("returns_ml_chooser_gross1", "../flowbook/returns_flow_machine"):
    b = pd.read_csv(ME / f"{f}.csv", index_col=0, parse_dates=True).ret; b.index = b.index if b.index.tz else b.index.tz_localize("UTC"); b = b.reindex(y[s].index).fillna(0); log("pick3", f"half picker half {f[-14:]} corr {y[s].corr(b):.2f}", (y[s] + b) / 2)
z = np.load(ME / "data/p8.npz"); o = z["o1"][::3]; i0 = pd.date_range("2020-01-01", periods=len(o), freq="D", tz="UTC"); O1 = pd.DataFrame(o, i0, P.cols).reindex(P.idx); P.ret = (O1.shift(-1) / O1 - 1).astype(float); P.net = P.ret.fillna(0) - P.fp; log("pick3", "gross 1, filled at 01:00", pnl(P, G1))
a = y[s].to_numpy(); n = 1095
for lev in (1, 2, 3):
    for edge in (1, .5):
        d = a - a.mean() * (1 - edge); S = np.stack([np.concatenate([d[k:k + 20] for k in rng.integers(0, len(d) - 20, n // 20 + 1)])[:n] for _ in range(3000)]); q = np.cumprod(1 + lev * S, 1); dd = (1 - q / np.maximum.accumulate(q, 1)).max(1); print(f"gross {lev} edge {edge}: median cagr {(np.median(q[:, -1]) ** (1 / 3) - 1) * 100:.0f}% end<half {(q[:, -1] < .5).mean() * 100:.1f}% dd>50 {(dd > .5).mean() * 100:.1f}%")

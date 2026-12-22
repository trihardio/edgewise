"""Everything that could embarrass the all-cells book: costs, delay, coins, fills an hour late, overlap, risk, leverage, random books."""
from sdf import *
from core import band, vol_target
from menu import SL, slice_, wide_cols
P = Panel(); T = pd.read_parquet(ME / "data/T_all.parquet").astype(float); s22 = slice("2022", None)
g = T.abs().sum(axis=1)[s22].mean(); N1 = T / g; print("gross", round(g, 2), "names", int((T[s22].abs() > 1e-4).sum(axis=1).mean()), "max weight", round(T[s22].abs().max().max(), 3))
x, tu = pnl(P, N1, parts=True); log("chk", f"gross 1 book, to{tu[s22].mean():.3f}", x); x.rename("ret").rename_axis("date")[s22].to_csv(ME / "returns_ml_average_gross1.csv")
for k in (0, 2, 4): log("chk", f"costs x{k}", pnl(P, N1, k))
for l in (2, 4, 8): log("chk", f"{l - 1} days late", pnl(P, N1, lag=l))
A = vol_target(P, T, .15); B = band(P, A, .0015); print("gross at 15% target", round(B.abs().sum(axis=1)[s22].mean(), 2), "peak", round(B.abs().sum(axis=1)[s22].max(), 2))
log("chk", "vol target 15%, no band", pnl(P, A)); y, tu = pnl(P, B, parts=True); log("chk", f"FINAL vol target 15%, band 0.15%, to{tu[s22].mean():.3f}", y); log("chk", "FINAL 2x costs", pnl(P, B, 2)); log("chk", "FINAL 1 day late", pnl(P, B, lag=2))
B.astype(np.float32).to_parquet(ME / "data/T_final.parquet"); y[s22].rename("ret").rename_axis("date").to_csv(ME / "returns_ml_average_vol15.csv")
w = N1.shift(1).fillna(0)[s22]; c = w * P.net[s22]; q = c.sum(); q = q[q != 0].sort_values()
print("coins", len(q), "up", round((q > 0).mean(), 2), "long", round(c.where(w > 0).sum().sum(), 3), "short", round(c.where(w < 0).sum().sum(), 3), "funding received", round(-(w * P.fp[s22]).sum().sum(), 3), "best", list(q.index[-10:]))
Z = N1.copy(); Z[q.index[-10:]] = 0; log("chk", "without 10 best coins", pnl(P, Z)); Z = N1.copy(); Z[q.index[-30:]] = 0; log("chk", "without 30 best coins", pnl(P, Z))
log("chk", "long side only", pnl(P, N1.clip(lower=0) * 2)); log("chk", "short side only", pnl(P, N1.clip(upper=0) * 2))
u = P.net.where(P.uni(150)).mean(axis=1); log("chk", "long side minus market", pnl(P, N1.clip(lower=0) * 2) - u)
z = np.load(ME / "data/p8.npz"); o = z["o1"][::3]; f1 = z["f1"]; f1 = f1[: len(f1) // 3 * 3].reshape(-1, 3, f1.shape[1]).sum(1)      # fills at 01:00 instead of 00:00
i0 = pd.date_range("2020-01-01", periods=len(o), freq="D", tz="UTC"); O = pd.DataFrame(o, i0, P.cols).reindex(P.idx); F = pd.DataFrame(f1, i0[: len(f1)], P.cols).reindex(P.idx)
r0, n0 = P.ret, P.net; P.ret = (O.shift(-1) / O - 1).astype(float); P.net = P.ret.fillna(0) - F.fillna(0); log("chk", "filled at 01:00 UTC", pnl(P, N1)); P.ret, P.net = r0, n0
R = {}
for nm, f in (("machine", "returns_flow_machine"), ("v2", "returns_flow_v2"), ("grid10", "returns_flow_grid10")):
    m = pd.read_csv(ME.parent / f"flowbook/{f}.csv", index_col=0, parse_dates=True).ret; m.index = m.index if m.index.tz else m.index.tz_localize("UTC"); m = m.reindex(y[s22].index).fillna(0)
    a = y[s22]; e = a - a.cov(m) / m.var() * m; print(nm, "corr", round(a.corr(m), 2), "alpha a year %", round(e.mean() * 36500, 1), "t", round(e.mean() / e.std() * len(e) ** .5, 2)); log("chk", f"  {nm} alone", m); log("chk", f"  half {nm}, half ML", (a + m) / 2)
b = (P.o["binance:BTCUSDT"].shift(-1) / P.o["binance:BTCUSDT"] - 1); v = b.rolling(60).std().shift(1) * 365 ** .5; log("chk", "bitcoin at 15% vol", (b * (.15 / v).clip(upper=3)).dropna())
rng = np.random.default_rng(3); a = y[s22].to_numpy(); n = 3 * 365
for lev in (1, 2, 3, 5):
    for edge in (1, .5):
        d = a - a.mean() * (1 - edge); S = np.stack([np.concatenate([d[k:k + 20] for k in rng.integers(0, len(d) - 20, n // 20 + 1)])[:n] for _ in range(3000)])
        eq = np.cumprod(1 + lev * S, 1); dd = (1 - eq / np.maximum.accumulate(eq, 1)).max(1); print(f"lev {lev} edge {edge}: median cagr {(np.median(eq[:, -1]) ** (1 / 3) - 1) * 100:.0f}% end<half {(eq[:, -1] < .5).mean() * 100:.1f}% dd>50 {(dd > .5).mean() * 100:.1f}%")
    log("lev", f"FINAL x{lev}", y * lev)

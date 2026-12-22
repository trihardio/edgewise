"""Verdict numbers: the rolling chain, the Flow Book, the two together, luck checks, leverage, December."""
from common import *
import trades_book as T
import book as BK, audit_book as AU
pd.set_option("display.width", 220)
B = BK.Book(seal=None); W = AU.ens(B); fl, fl2 = B.pnl(W), B.pnl(W, 2)
ch = pd.read_pickle(DATA / "chain_s.pkl")[10]
S, P = pd.read_pickle(DATA / "grid_spot_s.pkl"), pd.read_pickle(DATA / "grid_perp_s.pkl"); M = pd.concat([S["2018":"2020-06-30"], P["2020-07-01":]]); A = M.xs(1, axis=1, level=4); A2 = M.xs(2, axis=1, level=4)
c2 = pd.concat([A2[(A[A.index.year < y].mean() / A[A.index.year < y].std()).nlargest(10).index][A.index.year == y].mean(axis=1) for y in range(2019, 2027)])
dec = pd.read_parquet(DATA / "dec_s.parquet")["ret"]; fd = pd.read_csv(RES / "round17/out/december.csv", index_col=0, parse_dates=True)["net"]["2026-12-01":] / 100
def show(nm, r, a): print(f"{nm:40s}", {k: v if isinstance(v, str) else round(float(v), 2) for k, v in T.stat(r, a).items()}, flush=True)
btc = pd.Series(T.btc, T.idx).resample("D").first().pct_change().shift(-1).fillna(0); sp = pd.read_parquet(DATA / "btcpairs/BTCUSDT.parquet")["open"].resample("D").first().pct_change().shift(-1)
bh = pd.concat([sp["2019":"2019-12-31"], btc]); show("bounce chain (rolling)", ch, "2019"); show("  2x costs", c2, "2019")
k = ch["2019":].std() / bh["2019":].std(); show("  BTC held at the same volatility", bh * k, "2019")
y = ch.groupby(ch.index.year).apply(lambda v: (1 + v).prod()); nb = y.drop(y.idxmax()); print("  without best year", round((nb.prod() ** (1 / (len(nb) - 1 / 12)) - 1) * 100, 1), "% a year | December frozen rule with stop", round(dec.sum() * 100, 2))
show("flow book (4 books)", fl, "2021"); show("  chain same days", ch, "2021"); print("  corr", round(ch["2021":].corr(fl["2021":]), 2), " 2024-26", round(ch["2024":].corr(fl["2024":]), 2))
# rolling blend: weights are inverse volatility over earlier years only
pr = pd.DataFrame({"b": ch, "f": fl["2020-10":]})["2020-10":]; pr2 = pd.DataFrame({"b": c2, "f": fl2["2020-10":]})["2020-10":]; o, o2 = [], []
for yy in range(2021, 2027):
    w = 1 / pr[pr.index.year < yy].std(); w /= w.sum(); z = pr.index.year == yy; o.append(pr[z] @ w); o2.append(pr2[z] @ w); print(yy, w.round(2).to_dict(), end=" ")
bl, bl2 = pd.concat(o), pd.concat(o2); print(); show("BLEND rolling", bl, "2021"); show("  2x costs", bl2, "2021"); show("  2024-26 only (Flow Book sealed there)", bl, "2024")
dB = (w["b"] * dec + w["f"] * fd.reindex(dec.index)).dropna(); print("  December blend", round(dB.sum() * 100, 2), "bounce", round(dec.sum() * 100, 2), "flow", round(fd.sum() * 100, 2), "days", len(dB))
blD, chD = pd.concat([bl, dB]), pd.concat([ch["2019":], dec]); show("BLEND with December", blD, "2021"); show("bounce chain with December", chD, "2019")
yb = blD.groupby(blD.index.year).apply(lambda v: (1 + v).prod()); print("  blend without best year", round((yb.drop(yb.idxmax()).prod() ** (1 / 5) - 1) * 100, 1))
rng = np.random.default_rng(0)
def ruin(r, L, n=2000, bl_=20, days=1095):
    v = r.to_numpy() * L; i = (rng.integers(0, len(v) - bl_, (n, days // bl_ + 1))[:, :, None] + np.arange(bl_)).reshape(n, -1)[:, :days]
    q = np.cumprod(np.maximum(1 + v[i], 1e-9), 1); peak = np.maximum.accumulate(q, 1); return (q.min(1) < .5).mean(), np.median(1 - (q / peak).min(1)), (q[:, -1] < 1).mean()
for nm, r in (("bounce", chD), ("blend", blD)):
    for L in (1, 2, 3, 4):
        s = T.stat(r * L, r.index[0]); u = ruin(r, L); print(f"{nm} {L}x CAGR {s['cagr']:.0f}% DD {s['dd']:.0f}% | 3 years: chance of falling under half {u[0]:.1%}, median worst drawdown {u[1]:.0%}, chance of a loss {u[2]:.1%}")
for nm, r in (("failed_bounce", chD),): r.rename("ret").rename_axis("date").pipe(lambda s: s.set_axis(s.index.date)).rename_axis("date").to_csv(HERE / f"returns_{nm}.csv", float_format="%.6f")

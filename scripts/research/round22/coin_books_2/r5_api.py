"""Do Binance's live answers (what Big Money Lean reads) equal its archive (what the test read) on the same days? And did the change arrive on one day or over months, coin by coin?"""
from sim import *
q = pd.read_parquet(ROOT / "data/cache/big_money_lean/ratios.parquet"); q["day"] = pd.to_datetime(q.day).dt.tz_localize(None); print(q.groupby("venue").agg(n=("sym", "nunique"), a=("day", "min"), b=("day", "max")).to_string())
V = ROOT / "data/cache/round11_positioning/binance_daily"; A = {}
for s in q[q.venue.str.contains("inance", case=False)].sym.unique():
    p = V / f"{s}.parquet"
    if p.exists(): x = pd.read_parquet(p, columns=["day", "ls_last", "tta_last", "ttp_last", "ls_mean"]); x["day"] = pd.to_datetime(x.day); A[s] = x.set_index("day")
b = q[q.venue.str.contains("inance", case=False)]
for k in ("ls", "tta", "ttp"):
    for sh in (-1, 0, 1):
        g = []
        for s, w in b.groupby("sym"):
            if s in A: y = A[s][k + "_last"].reindex(w.day + pd.Timedelta(days=sh)).to_numpy(float); g.append(np.log(w[k].to_numpy(float) / y))
        g = np.concatenate(g); g = g[np.isfinite(g)]; print(f"{k}: live day D against archive day D{sh:+d}: values {len(g)}, median gap {np.median(np.abs(g)):.4f}, 95th {np.quantile(np.abs(g), .95):.4f}" if len(g) else f"{k} {sh}: no common days")
# coin by coin: 60-day correlation of the ratio's change with the price change of the same row; the day it first stays above -0.2
F = {}
for p in V.glob("*USDT.parquet"):
    x = pd.read_parquet(p, columns=["day", "oi_last", "oiv_last", "ls_last"]); x.index = pd.to_datetime(x.day); x = x.asfreq("D"); r = np.log(x.oiv_last / x.oi_last).diff(); l = np.log(x.ls_last.where(x.ls_last > 0)).diff()
    if r["2024-07":"2024-12"].count() > 150 and r["2025-10":"2026-03"].count() > 150: F[p.stem] = r.where(r.abs() < 1).rolling(60, min_periods=40).corr(l)
F = pd.DataFrame(F); print("coins followed", F.shape[1]); m = F["2024-10":"2026-10"].resample("MS").median(); print("median coin's 60-day correlation by month", dict(zip(m.index.strftime("%y-%m"), m.median(axis=1).round(2))))
f = {}
for c in F: v = F[c]["2025-01":]; k = (v > -.2); f[c] = next((t for t in v.index[k] if (v[t:t + pd.Timedelta(days=60)] > -.2).mean() > .9), pd.NaT)
f = pd.Series(f); print("month in which it left for good:", f.dropna().dt.strftime("%y-%m").value_counts().sort_index().to_dict(), "never", int(f.isna().sum()), sorted(f[f.isna()].index)[:20])

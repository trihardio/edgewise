"""The frozen weekend rule on data no test of this lab had read: MEXC, Hyperliquid, and the non-US names of Binance."""
from t01b_weekend import *
import warnings, duckdb; warnings.filterwarnings("ignore")
W = Path(__file__).parent / "data"; H = pd.Timedelta(hours=1)
US = set(duckdb.sql(f"select distinct regexp_replace(tk,'[^A-Z]','','g') t from '{R0}/round19/us_factory/data/tk.parquet' where b>='2025-06-01'").df().t) | {k[:-4] for k, m in META.items() if m["underlyingType"] == "EQUITY"}
def fix(o, c):
    j = np.log(o / c.shift(1)); f = pd.Series(1.0, o.index)
    for q in j.index[j.abs() > .28]: f.loc[f.index < q] *= float(np.exp(j[q]))
    return o * f
def run(O, v, off=(0, 46, 47, 54), hr=21, lo=1e6, thr=.01, n0=8):
    a, s, e, x = off; out, tr = [], []
    for f in O.index:
        if f.dayofweek != 4 or f.hour != hr or f + x * H > O.index[-1]: continue
        m = O.loc[f + s * H] / O.loc[f] - 1; g = O.loc[f + x * H] / O.loc[f + e * H] - 1; k = (v.loc[f] > lo) & m.notna() & g.notna(); m, g = m[k], g[k]
        if len(m) < n0: continue
        md = m.median(); q = (m - md).abs() > thr
        if q.sum() < 2: continue
        r = -(np.sign(m - md) * (g - g.median()))[q]; raw = -(np.sign(m - md) * g)[q]; out.append((f, len(m), q.sum(), r.mean(), raw.mean(), md, g.median())); tr += [(f, n, m[n] - md, r[n], raw[n]) for n in r.index]
    return pd.DataFrame(out, columns="f n k r raw md gm".split()), pd.DataFrame(tr, columns="f s m r raw".split())
def say(lab, d, tr, a=None, b=None):
    d = d[(d.f >= (a or "2000")) & (d.f < (b or "2100"))]; tr = tr[(tr.f >= (a or "2000")) & (tr.f < (b or "2100"))]
    if len(d) < 3: print(lab, "weekends", len(d)); return
    print(f"{lab}: {d.f.min().date()} to {d.f.max().date()} weekends {len(d)}, names {d.n.mean():.0f}, signals {d.k.mean():.0f} | mean {d.r.mean()*1e4:+.0f}bp t {t(d.r):.1f}, weekends won {(d.r>0).mean():.0%} | trades {len(tr)} won {(tr.r>0).mean():.0%} median {tr.r.median()*1e4:+.0f}bp worst {tr.r.min()*100:.0f}% | without the median hedge {d.raw.mean()*1e4:+.0f}bp t {t(d.raw):.1f}", flush=True)
if __name__ == "__main__":
    O, V, _ = load(); O, V = O.asfreq("h"), V.asfreq("h"); v = V.fillna(0).rolling(336, min_periods=72).mean() * 24; d, tr = run(O, v); say("Binance US (design)", d, tr); d.to_parquet(W / "t20_bin.parquet"); tr.to_parquet(W / "t20_bin_tr.parquet")
    for k in (("KR_EQUITY", "HK_EQUITY", "CN_EQUITY", "TW_EQUITY"), ("COMMODITY", "FX")):
        O2, V2, _ = load(k); O2, V2 = O2.asfreq("h"), V2.asfreq("h"); d, tr = run(O2, V2.fillna(0).rolling(336, min_periods=72).mean() * 24, n0=5); say("Binance " + k[0], d, tr)
    P, Q = {}, {}
    for f in sorted((W / "mexc").glob("*.parquet")):
        if f.stem not in US: continue
        x = pd.read_parquet(f).sort_values("time"); x.index = pd.to_datetime(x.time, unit="s"); P[f.stem] = fix(x.open.astype(float), x.close.astype(float)); Q[f.stem] = x.amount.astype(float)
    O3, V3 = pd.DataFrame(P).asfreq("h"), pd.DataFrame(Q).asfreq("h"); v3 = V3.fillna(0).rolling(336, min_periods=72).mean() * 24; print("MEXC US names", O3.shape[1], O3.index[0], O3.index[-1], "flat hours in weekends", round(float((O3.diff() == 0)[O3.index.dayofweek >= 5].where(O3.notna()).mean().mean()), 2))
    for lo in (1e6, 2e5): d, tr = run(O3, v3, lo=lo); d.to_parquet(W / f"t20_mexc_{int(lo)}.parquet"); tr.to_parquet(W / f"t20_mexc_tr_{int(lo)}.parquet"); [say(f"MEXC over ${lo:.0e} {nm}", d, tr, a, b) for nm, a, b in (("FRESH weekends", None, "2026-01-28"), ("later", "2026-01-28", None))]
    P, Q = {}, {}
    for f in sorted((W / "hl4").glob("*.parquet")):
        n = f.stem.split("_", 1)
        if n[-1] not in US: continue
        x = pd.read_parquet(f); x.index = pd.to_datetime(x.t, unit="ms"); P[f.stem] = fix(x.o, x.c); Q[f.stem] = x.v * x.c
    O4, V4 = pd.DataFrame(P).asfreq("4h"), pd.DataFrame(Q).asfreq("4h"); v4 = V4.fillna(0).rolling(84, min_periods=18).mean() * 6; print("Hyperliquid US contracts", O4.shape[1], O4.index[0], O4.index[-1])
    for lo in (1e6, 2e5): d, tr = run(O4, v4, off=(0, 44, 48, 56), hr=20, lo=lo); d.to_parquet(W / f"t20_hl_{int(lo)}.parquet"); [say(f"Hyperliquid over ${lo:.0e} {nm}", d, tr, a, b) for nm, a, b in (("FRESH weekends", None, "2026-01-28"), ("later", "2026-01-28", None))]

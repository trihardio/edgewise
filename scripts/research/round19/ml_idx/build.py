"""Long table (session x tradable stock) of facts known at the close, 2003 to 2026-12-21, one float32 row a stock-day.
Prices: round19/idx52w/data/panel.pkl (Yahoo survivors before 2020, every listed stock after). The price level and tick size are never facts:
before 2020 prices are split-adjusted, so a low price there reveals a later split."""
import sys, pathlib, glob, warnings
sys.dont_write_bytecode = True; warnings.filterwarnings("ignore")
RES = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RES / "round17/idx"))
from book import prep  # noqa
import numpy as np, pandas as pd
ME = pathlib.Path(__file__).resolve().parent; D = ME / "data"; D.mkdir(exist_ok=True)


def sectors(cols):
    s = {}
    for f in sorted(glob.glob(str(RES / "round18/idx_new/cache/ratio_2*.parquet"))):
        t = pd.read_parquet(f)
        if "sectorCode" in t: s |= dict(zip("IDX:" + t.code.astype(str), t.sectorCode))
    return np.array([str(s.get(c, "?") or "?") for c in cols])


def main(cut=None, out="long.parquet"):
    m = pd.read_pickle(RES / "round19/idx52w/data/panel.pkl")
    if cut is not None: m = {k: v[v.index <= cut] for k, v in m.items()}
    P = prep(m); C, H, L, V, R = (m[k] for k in "CHLVR"); idx = C.index; tr = C.notna(); Cf = C.ffill(limit=60); ret = Cf / Cf.shift(1) - 1; val = (R * V).fillna(0); X = m["X"]; xr = X.pct_change()
    v20 = val.rolling(20, min_periods=20).mean(); act = tr.rolling(20, min_periods=20).mean(); age = tr.cumsum(); U = tr & (act >= .9) & (age >= 60) & (R >= 60) & (v20 >= 1e9)
    ii, jj = np.where(U.to_numpy() & np.asarray(idx >= "2003-01-01")[:, None]); T = {"i": ii.astype("int32"), "j": jj.astype("int32")}

    def put(n, d, rank=True):
        d = d.where(U).replace([np.inf, -np.inf], np.nan); T[n] = (d.rank(axis=1, pct=True) if rank else d).to_numpy("float32")[ii, jj]
    lg = np.log(Cf)
    for n in (1, 5, 10, 21, 63, 126, 252, 500): put(f"mom{n}", lg - lg.shift(n))
    put("mom12_1", lg.shift(21) - lg.shift(252)); put("mom6_1", lg.shift(21) - lg.shift(126)); put("mom12_7", lg.shift(126) - lg.shift(252))
    for n in (20, 60, 250, 750): put(f"hi{n}", Cf / Cf.rolling(n, min_periods=int(.8 * min(n, 250))).max())
    put("lo60", Cf / Cf.rolling(60, min_periods=48).min()); put("lo250", Cf / Cf.rolling(250, min_periods=200).min())
    for n in (20, 50, 100, 200): put(f"ma{n}", Cf / Cf.rolling(n, min_periods=int(.9 * n)).mean())
    vol = {n: ret.rolling(n, min_periods=int(.75 * n)).std() for n in (20, 60, 250)}
    for n in vol: put(f"vol{n}", vol[n])
    mom252 = Cf / Cf.shift(252) - 1; put("volr", vol[20] / vol[250]); put("smooth", mom252 / vol[250]); put("smooth6", (Cf / Cf.shift(126) - 1) / vol[60])
    up = (ret > 0).astype("float32"); dn = (ret < 0).astype("float32")
    put("fip", (up - dn).rolling(250, min_periods=200).mean()); put("fip60", (up - dn).rolling(60, min_periods=50).mean()); put("flat60", ((ret == 0) & tr).astype("float32").rolling(60, min_periods=50).mean())
    put("max21", ret.rolling(21, min_periods=15).max()); put("min21", ret.rolling(21, min_periods=15).min()); put("skew60", ret.rolling(60, min_periods=50).skew())
    mu = ret.rolling(250, min_periods=200).mean(); xm = xr.rolling(250, min_periods=200).mean()
    beta = (ret.mul(xr, axis=0).rolling(250, min_periods=200).mean() - mu.mul(xm, axis=0)).div(xr.rolling(250, min_periods=200).var(), axis=0); put("beta", beta)
    put("resmom", (ret - beta.mul(xr, axis=0)).rolling(231, min_periods=180).sum().shift(21) / vol[250].shift(21)); del beta, mu
    put("val20", v20); put("valtr", v20 / val.rolling(250, min_periods=200).mean()); put("volshock", val.rolling(5).mean() / val.shift(5).rolling(60, min_periods=50).mean()); put("vshock1", val / v20.shift(1))
    put("upval", (val * up).rolling(20).sum() / val.rolling(20).sum()); put("upval60", (val * up).rolling(60).sum() / val.rolling(60).sum())
    put("illiq", (ret.abs() / (val / 1e9).where(val > 0)).rolling(20, min_periods=15).mean()); cl = ((C - L) / (H - L).where(H > L)).fillna(.5); put("cloc", cl); put("cloc20", cl.rolling(20, min_periods=15).mean())
    rg = (H - L) / C; put("range", rg.rolling(10, min_periods=8).mean() / rg.rolling(100, min_periods=80).mean()); del rg, cl
    f32 = lambda a: pd.DataFrame(np.asarray(a), idx, C.columns).astype("float32")
    for nm, a, n in (("nup20", ret >= .095, 20), ("nup120", ret >= .095, 120), ("ndn20", ret <= -.065, 20), ("ndn120", ret <= -.065, 120), ("lockup60", P["ara"], 60), ("lockdn60", P["nosell"], 60), ("lockhi20", (C == H) & (ret >= .095), 20)):
        put(nm, f32(a).rolling(n).sum(), False)
    put("dy", m["D"].rolling(250, min_periods=200).sum() / R)
    hh = Cf.rolling(250, min_periods=200).max(); n = np.arange(len(idx), dtype="float32"); last = f32(np.where((Cf >= hh).to_numpy(), n[:, None], np.nan)).ffill(); put("since_hi", (-last).add(n, axis=0).clip(upper=500), False)
    sec = sectors(C.columns); s1 = (Cf / Cf.shift(63) - 1).where(U); s2 = mom252.where(U); above = (Cf > Cf.rolling(50, min_periods=45).mean()).astype("float32").where(U); sm1 = f32(np.full(C.shape, np.nan)); sm2, sb = sm1.copy(), sm1.copy()
    for g in np.unique(sec):
        k = sec == g
        for dst, src, fn in ((sm1, s1, "median"), (sm2, s2, "median"), (sb, above, "mean")): dst.loc[:, k] = np.repeat(getattr(src.loc[:, k], fn)(axis=1).to_numpy("float32")[:, None], k.sum(), 1)
    put("sec63", sm1); put("sec252", sm2); put("secbr", sb, False); put("rel63", s1 - sm1); put("rel252", s2 - sm2)
    m2 = Cf.rolling(50, min_periods=45).mean(); ok = tr & m2.notna(); br = ((Cf > m2) & ok).sum(axis=1) / ok.sum(axis=1).clip(lower=1); hi = ((Cf >= .95 * hh) & U).sum(axis=1) / U.sum(axis=1).clip(lower=1); tv = val.sum(axis=1)
    S = pd.DataFrame(dict(br=br, x200=X / X.rolling(200).mean() - 1, x50=X / X.rolling(50).mean() - 1, xvol=xr.rolling(60).std() * 243 ** .5, x63=X / X.shift(63) - 1, xdd=X / X.rolling(250).max() - 1, umed63=s1.median(axis=1), udisp=s1.std(axis=1), nhi=hi, uval=np.log(tv.rolling(20).mean() / tv.rolling(250).mean()))).astype("float32")
    for k in S: T["m_" + k] = S[k].to_numpy()[ii]
    pd.DataFrame(T).to_parquet(D / out); print(out, len(ii), "rows", len(T) - 2, "facts; names a day", U.sum(axis=1).groupby(idx.year).mean().round(0).astype(int).to_dict())
    if cut is None:
        np.savez(D / "px.npz", idx=idx.to_numpy().astype("datetime64[ns]").astype("int64"), cols=C.columns.to_numpy().astype(str), O=m["O"].to_numpy("float32"), Cf=P["Cf"].astype("float32"), H=m["H"].to_numpy("float32"), L=m["L"].to_numpy("float32"), R=R.to_numpy("float32"),
            tick=P["tick"].astype("float32"), ara=P["ara"], nosell=P["nosell"], v20=v20.to_numpy("float32"), tr=tr.to_numpy(), U=U.to_numpy(), X=X.to_numpy(float), br=br.to_numpy(float), sec=sec)


if __name__ == "__main__": main()

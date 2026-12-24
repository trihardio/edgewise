"""Crash Net rebuild, step 1: daily coin list and v from hourly bars, then every 15-minute bar that trades through open[t-1]*(1-m*v).
Usage: cn_build.py [THROUGH]   Own code from the rule text. Output: data/cn_days.parquet, data/cn_ev_<through>.npz"""
import os, re, sys, json, numpy as np, pandas as pd
from pathlib import Path
H = Path(__file__).parent; R = H.parents[1]; P = R / "round16/p2_data/binance"; D = H / "data"
THR = float(sys.argv[1]) if Path(sys.argv[0]).name == "cn_build.py" and len(sys.argv) > 1 else .001
DEC = os.environ.get("CN_DEC")                        # set: build December from data/dec instead of the panel
if DEC: P, THR = D / "dec", "dec"
CUT = .001 if DEC else THR
MS = (5, 7, 10, 14, 20); HOLD = (4, 16, 48, 96); L = 98                      # L bars kept from the fill bar on
if __name__ == "__main__":
    c = pd.read_csv(R / "round20/statarb/data/coins.csv"); known = set(c.symbol); memes = set(c[c.cls == "meme"].symbol)
    cg = {x["symbol"].upper() for x in json.load(open(R / "round16/p2_crypto/data/coingecko/meme_p1.json"))}
    b = lambda s: re.sub(r"^1(0{3,8}|M)", "", s[:-4])
    F = sorted((P / "1h").glob("*USDT.parquet")); rows = []
    for f in F:
        s = f.stem
        if s in memes or (s not in known and b(s) in cg): continue
        d = pd.read_parquet(f, columns=["close", "quote_volume"]); tr = d.index[d.quote_volume > 0]; d = d.loc[tr[0]:tr[-1]]
        q = d.quote_volume.resample("D").sum(); med = q.rolling(14).median(); v = np.log(d.close).diff().rolling(720).std()
        v = v.groupby(v.index.normalize()).last()                             # all of the day; used from the next day on
        x = pd.DataFrame({"med": med, "v": v}).shift(1, freq="D"); x["age"] = (x.index - d.index[0]).days
        x = x[(x.age >= 30) & (x.med >= 2e6) & x.v.notna()]; rows.append(x.assign(sym=s))
    U = pd.concat(rows).rename_axis("day").reset_index(); U["rk"] = U.groupby("day").med.rank(ascending=False, method="first").astype(int)
    U = U[(U.rk <= 100) & (U.day >= "2020-02-01") & (U.day <= ("2026-12-23" if DEC else "2026-11-30"))]; U = U[U.day >= "2026-12-01"] if DEC else U; U.to_parquet(D / ("cn_days_dec.parquet" if DEC else "cn_days.parquet"))
    print(len(F), "perps;", U.sym.nunique(), "ever in the top 100; coins a day by year", U.groupby([U.day.dt.year, "day"]).size().groupby(level=0).mean().round(0).to_dict())
    meta = []; PX = []; HI = []; LO = []; FC = []
    for s, g in U.groupby("sym"):
        d = pd.read_parquet(P / f"15m/{s}.parquet", columns=["open", "high", "low", "close", "quote_volume"]); tr = d.index[d.quote_volume > 0]
        d = d.loc[max(tr[0], g.day.min() - pd.Timedelta(hours=1)):tr[-1]]
        if d.empty: print("dead before its first listed day", s, tr[-1]); continue
        idx = pd.date_range(d.index[0], d.index[-1], freq="15min"); live = d.quote_volume.reindex(idx).fillna(0).to_numpy() > 0; d = d.reindex(idx)
        o, h, l, cl = (d[k].to_numpy(float) for k in ("open", "high", "low", "close"))
        day = idx.normalize(); gi = g.set_index("day"); v = gi.v.reindex(day).to_numpy(); rk = gi.rk.reindex(day).to_numpy()
        ref = np.r_[np.nan, o[:-1]]
        ff = P / f"funding/{s}.parquet"; fr = np.zeros(len(idx))
        if ff.exists():
            r = pd.read_parquet(ff).rate; t = r.index.round("s").floor("15min"); r = r.groupby(t).sum().reindex(idx).fillna(0); fr = r.to_numpy()
        cf = np.cumsum(fr)
        for m in MS:
            with np.errstate(invalid="ignore"): lim = ref * (1 - m * v); hit = np.flatnonzero((l <= lim * (1 - CUT)) & live & (lim > 0))
            for i in hit:
                e = min(i + L, len(o)); pad = L - (e - i); px = np.r_[o[i:e], np.full(pad, cl[-1])]
                meta.append((s, m, int(rk[i]), idx[i].value, v[i], ref[i], lim[i], min(lim[i], o[i]), pad))
                PX.append(px.astype(np.float32)); HI.append(np.r_[h[i:e], np.full(pad, np.nan)].astype(np.float32)); LO.append(np.r_[l[i:e], np.full(pad, np.nan)].astype(np.float32)); FC.append(np.r_[cf[i:e], np.full(pad, cf[-1])].astype(np.float32) - cf[i])
    M = pd.DataFrame(meta, columns="sym m rk t v ref lim fill pad".split()); M["t"] = pd.to_datetime(M.t, utc=True, unit="ns" if M.t.iloc[0] > 1e17 else "us"); M.to_parquet(D / f"cn_ev_{THR}.parquet")
    np.savez(D / f"cn_ev_{THR}.npz", px=np.vstack(PX), hi=np.vstack(HI), lo=np.vstack(LO), fc=np.vstack(FC)); print(len(M), "fills", M.groupby("m").size().to_dict(), M.groupby(M.t.dt.year).size().to_dict())

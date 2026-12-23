"""Quarter Opener rebuilt with separate code from the raw files (exchange summaries, KSEI zips): price returns from the exchange's own previous price, no dividends,
filled at the volume-weighted price or the close of the first session, sold the same way in session 16. No Yahoo price anywhere."""
import io, zipfile, sys, numpy as np, pandas as pd, pathlib
H = pathlib.Path(__file__).parent; ROOT = H.parents[3]; sys.path.insert(0, str(H)); import lib
col = ["date", "code", "prev", "close", "value", "volume", "high", "low"]
x = pd.concat([pd.read_parquet(f, columns=col) for f in sorted((H.parents[1] / "round18/idx_new/cache").glob("ss_2*.parquet"))] + [pd.read_parquet(ROOT / "data/cache/brief/idx_official.parquet", columns=col)])
x["date"] = pd.to_datetime(x.date).astype("datetime64[ns]"); x = x[x.code.str.len() == 4].drop_duplicates(["date", "code"], keep="last"); P = {c: x.pivot(index="date", columns="code", values=c).astype("float64") for c in col[2:]}; del x
ok = (P["volume"].fillna(0) > 0).sum(axis=1) > 100; P = {k: v[ok] for k, v in P.items()}; days = P["close"].index; c = P["close"].where(P["close"] > 0).ffill(); ret = (c / P["prev"].where(P["prev"] > 0) - 1).clip(-.5, 1).fillna(0); idx = (1 + ret).cumprod().where(c.notna())
val = P["value"].fillna(0).rolling(20).median(); vwap = (P["value"] / P["volume"]).where(P["volume"] > 0); lock = (P["high"] == P["low"]) & (ret > .05)
def fib(month):   # foreign bank + custodian shares / listed shares, straight from the zip
    f = sorted((H / "data/ksei").glob(f"Bal*{month:%Y%m}*.zip"))
    if not f: return None
    z = zipfile.ZipFile(f[0]); d = pd.read_csv(io.StringIO(z.read(z.namelist()[0]).decode("latin1")), sep="|", dtype=str); d.columns = [k.strip() for k in d.columns]; d = d[d["Type"].str.strip().str.upper() == "EQUITY"]
    n = lambda s: pd.to_numeric(s.astype(str).str.replace(",", ""), errors="coerce"); return pd.Series((n(d["Foreign IB"]) / n(d["Sec. Num"])).values, d["Code"].str.strip()).groupby(level=0).last()
Q = pd.Series(days.to_period("Q"), days); ends = [d for d, n in zip(days[:-1], days[1:]) if Q[d] != Q[n] and d >= pd.Timestamp("2020-12-01")]; R = []
for d in ends:
    i = days.get_loc(d); a, b = i + 1, i + 16
    if b >= len(days): continue
    u = (val.loc[d] >= 5e9) & (P["volume"].loc[d] > 0); m = sum((idx.loc[d] / idx.iloc[i - k] - 1)[u].rank(pct=True) for k in (60, 120, 240)) / 3; w = fib(d.to_period("M") - 1)
    if w is None: print(d.date(), "no KSEI file for the month before"); w = fib(d.to_period("M") - 2)
    s = (m + w.reindex(m.index).rank(pct=True)).dropna().sort_values(ascending=False); pick = [k for k in s.index if not lock.at[days[a], k] and P["volume"].at[days[a], k] > 0][:10]
    def leg(names, e, z): 
        o = []
        for k in names:
            g = idx[k].iloc[b] / idx[k].iloc[a] * (z.iloc[b][k] / c.iloc[b][k] if np.isfinite(z.iloc[b][k]) else 1) / (e.iloc[a][k] / c.iloc[a][k]); t = float(lib.tick(np.array([c.iloc[a][k]]))[0]) / c.iloc[a][k]; o.append(g * (1 - .0025) / (1 + .0015) - 1 - 2 * t)
        return np.mean(o) * 100
    al = list(m.index[c.iloc[a][m.index].notna()]); R.append((str(Q[days[a]]), leg(pick, vwap, vwap), leg(pick, c, c), leg(al, vwap, vwap), leg(list(m.sort_values(ascending=False).index[:10]), vwap, vwap), len(al), " ".join(pick)))
r = pd.DataFrame(R, columns=["q", "vwap", "close", "all", "mom", "n", "picks"]).set_index("q"); print(r.round(1).to_string())
for k in ("vwap", "close", "all", "mom"): y = r[k]; print(k, "mean %.1f%% t %.1f up %d of %d" % (y.mean(), y.mean() / y.std() * len(y) ** .5, (y > 0).sum(), len(y)), "a year", round(((1 + y / 100).prod() ** (4 / len(y)) - 1) * 100, 1), ((1 + y / 100).groupby(y.index.str[:4]).prod().sub(1) * 100).round(0).to_dict())
print("excess over all: mean %.1f t %.1f" % ((r.vwap - r["all"]).mean(), (r.vwap - r["all"]).mean() / (r.vwap - r["all"]).std() * len(r) ** .5)); lib.log("check", "v1 rebuild from raw files", "vwap and close fills", f"mean {r.vwap.mean():.1f}% a quarter")

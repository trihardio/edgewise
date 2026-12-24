"""Where a coin trades: share of Binance's volume on dYdX, Hyperliquid, Kraken Futures, Coinbase, Bybit and Gate. 30-day sums, no other choice."""
import json, time, urllib.parse, urllib.request
from base import *
f = D / "dydx_daily.parquet"
def g(u):
    for k in range(6):
        try: return json.load(urllib.request.urlopen(urllib.request.Request("https://indexer.dydx.trade/v4/" + u, headers={"User-Agent": "paper-research-reader"}), timeout=40))
        except OSError: time.sleep(6 * (k + 1))
if not f.exists():
    r = []
    for m in g("perpetualMarkets")["markets"]:
        end = ""
        while True:
            c = (g(f"candles/perpetualMarkets/{urllib.parse.quote(m)}?resolution=1DAY&limit=1000{end}") or {}).get("candles", []); r += [(a["startedAt"][:10], m.split("-")[0].split(",")[0], float(a["usdVolume"]), a["trades"]) for a in c]; time.sleep(.25)
            if len(c) < 1000: break
            end = "&toISO=" + c[-1]["startedAt"]
    pd.DataFrame(r, columns="t coin usd n".split()).assign(t=lambda d: pd.to_datetime(d.t)).drop_duplicates(["t", "coin"]).to_parquet(f)
P = Pan("2020-06-01"); U = P.uni(100); bq = pd.DataFrame(P.qv, P.idx, P.coin); bq = bq.loc[:, ~bq.columns.duplicated()]; px = pd.DataFrame(P.c, P.idx, P.coin); px = px.loc[:, ~px.columns.duplicated()]; V = {}
for nm, file in (("dydx", "dydx_daily"), ("hyperliquid", "hl_daily")): x = pd.read_parquet(D / f"{file}.parquet"); V[nm] = x.pivot_table(index="t", columns="coin", values="usd", aggfunc="sum")
k = {p.stem: pd.read_parquet(p, columns=["vol"]).vol for p in (D / "kr").glob("*.parquet")}; k = pd.DataFrame(k); V["kraken"] = k * px.reindex(index=k.index, columns=k.columns)
c = {}
for d in (D / "cb", RS / "round19/trend/data/cb"):
    for p in d.glob("*.parquet"):
        if p.stem in px.columns and p.stem not in c:
            x = pd.read_parquet(p)
            if len(x): x.index = pd.DatetimeIndex(pd.to_datetime(x["ts"], unit="s") if "ts" in x else pd.to_datetime(x.index)).tz_localize(None).normalize(); x = x[~x.index.duplicated()]; c[p.stem] = x.close.astype(float) * x.vol.astype(float)
V["coinbase"] = pd.DataFrame(c)
y = {p.stem: (lambda x: (x.long_taker_size + x.short_taker_size) * x.open_interest_usd / x.open_interest.where(x.open_interest > 0))(pd.read_parquet(p).set_index("t")) for p in (D / "gate_all").glob("*.parquet")}; V["gate"] = pd.DataFrame(y)
q = pd.read_parquet(RS / "round17/data/qv.parquet"); q = q[[c for c in q.columns if str(c).startswith("bybit:")]]; q.columns = [strip(c.split(":")[1]) for c in q.columns]; q = q.loc[:, ~q.columns.duplicated()]; q.index = pd.DatetimeIndex(q.index).tz_localize(None); V["bybit"] = q
s = lambda v: v.rolling(30, min_periods=15).sum(); F = {}; sz = np.log(np.where(P.med1 > 0, P.med1, np.nan))
for nm, v in V.items():
    v = v[(v.index >= "2020-06-01") & (v.index < "2026-12-24")]; v = v.reindex(columns=[c for c in v.columns if c in bq.columns]); b = bq.reindex(index=v.index, columns=v.columns); F[nm] = P.fact(np.log(s(v).where(lambda a: a > 0) / s(b).where(lambda a: a > 0)))
    W = sleeves(F[nm], U, 14); r = line(P, W, f"{nm} share"); mm = (U & ~np.isnan(F[nm])).sum(1); print("     coins", {int(a): int(b) for a, b in pd.Series(mm, P.idx).groupby(P.idx.year).mean().items() if b > 5}); S = st(r); log([["venue_share", nm, round(S["cagr"], 1), round(S["sh"], 2), round(S["dd"], 1), "", ""]])
np.savez_compressed(D / "venue_share.npz", **{k: v.astype("float32") for k, v in F.items()})
rk = lambda x: (lambda r: r.sub(r.mean(axis=1), axis=0).div(r.std(axis=1), axis=0))(pd.DataFrame(np.where(U, x, np.nan)).rank(axis=1)); Z = {k: rk(v) for k, v in F.items()}; print("rank corr", pd.DataFrame({k: v.to_numpy()[1300:].ravel() for k, v in Z.items()}).corr().round(2).to_string())
for nm, ks in (("dex: hyperliquid+dydx", ("hyperliquid", "dydx")), ("american: kraken+coinbase", ("kraken", "coinbase")), ("all four", ("hyperliquid", "dydx", "kraken", "coinbase")), ("four less gate and bybit", None)):
    A = sum(Z[k].fillna(0) for k in (ks or ("hyperliquid", "dydx", "kraken", "coinbase"))); A = A - (Z["gate"].fillna(0) + Z["bybit"].fillna(0) if ks is None else 0); A = np.where(U, A, np.nan); r = line(P, sleeves(A, U, 14), nm, "2021-01-01"); S = st(r); log([["venue_share", nm, round(S["cagr"], 1), round(S["sh"], 2), round(S["dd"], 1), "", ""]])

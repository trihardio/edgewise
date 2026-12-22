"""Fresh read C: December 2026 from Binance's public futures API, 4h bars and funding, frozen rule. Also November as a check."""
import json, time, urllib.parse, urllib.request
import rally as Q
from common import *
import trades_book as T
from edgewise.ta import indicators as ind
P = DATA / "dec"; P.mkdir(exist_ok=True)
def get(u):
    r = urllib.request.urlopen("https://fapi.binance.com" + urllib.parse.quote(u, safe="/?=&"), timeout=20)
    if int(r.headers.get("X-MBX-USED-WEIGHT-1M", 0)) > 1500: time.sleep(20)
    return json.loads(r.read())
info = [s["symbol"] for s in get("/fapi/v1/exchangeInfo")["symbols"] if s["quoteAsset"] == "USDT" and s["contractType"] == "PERPETUAL"]
ok = {k.split(":")[1] for k in T.KEYS}; sy = [s for s in info if s in ok]
raw = {}
for s in sy:
    f = P / f"{s}.json"
    if not f.exists(): f.write_text(json.dumps(get(f"/fapi/v1/klines?symbol={s}&interval=4h&limit=1000"))); time.sleep(.05)
    raw[s] = json.loads(f.read_text())
idx = pd.date_range("2026-07-01", "2026-12-31 23:00", freq="h", tz="UTC"); g4 = idx[::4]
D = {f"binance:{s}": pd.DataFrame([[r[0], *map(float, (r[1], r[4], r[7]))] for r in v], columns=["t", "open", "close", "q"]).pipe(lambda d: d.set_index(pd.to_datetime(d.t, unit="ms", utc=True))) for s, v in raw.items() if v}
now = max(d.index[-1] for d in D.values()); D = {k: d[d.index < now] for k, d in D.items()}        # drop the bar still open
KEYS = list(D); qd = pd.DataFrame({k: d.q.groupby(d.index.floor("D")).sum() for k, d in D.items()}); med = qd.rolling(30, min_periods=15).median()
rank = med.rank(axis=1, ascending=False).where(med >= 2e6); N = len(idx); px = np.full((len(KEYS), N), np.nan, np.float32); BARS, end = {}, []
last = int((now - idx[0]).total_seconds() // 3600) - 1
for j, (k, d) in enumerate(D.items()):
    p = d.open.reindex(g4).ffill().to_numpy(copy=True); p[last // 4 + 1:] = d.close.iloc[-1]; px[j] = np.repeat(p, 4)[:N]; end.append(last)
    e = ((d.index - idx[0]).total_seconds() // 3600).astype(int).to_numpy() + 4
    BARS[k] = dict(e=e, rk=rank[k].reindex((d.index + pd.Timedelta(hours=4)).floor("D") - pd.Timedelta(days=1)).to_numpy(np.float32), rsi=ind.rsi(d.close, 14).to_numpy(np.float32), dist={200: (d.close / ind.ema(d.close, 200) - 1).to_numpy(np.float32)})
b = px[KEYS.index("binance:BTCUSDT")]
T.px, T.cf, T.end, T.idx, T.N, T.KEYS, T.KI = px, np.zeros((len(KEYS), N + 1), np.float32), np.array(end), idx, N, KEYS, {k: i for i, k in enumerate(KEYS)}
T.btc, T.days, T.ND = b / b[np.isfinite(b)][0], pd.date_range(idx[0], idx[-1].floor("D"), freq="D"), N // 24; Q.N, Q.BARS = N, BARS
x = Q.hold(Q.signals(60, 200, 40), 336); x = x[x.e >= 24 * 92]; y = T.slots(x, 20)                  # from October, so every slot is warm by November
for k in {KEYS[j] for j in y.k}:
    f = P / f"fund_{k.split(':')[1]}.json"
    if not f.exists():
        out, t0 = [], int(pd.Timestamp("2026-10-01", tz="UTC").timestamp() * 1000)
        while True:
            g = get(f"/fapi/v1/fundingRate?symbol={k.split(':')[1]}&startTime={t0}&limit=1000"); out += g; time.sleep(.3)
            if len(g) < 1000: break
            t0 = g[-1]["fundingTime"] + 1
        f.write_text(json.dumps(out))
    s = pd.Series({pd.Timestamp(r["fundingTime"], unit="ms", tz="UTC").round("h"): float(r["fundingRate"]) for r in json.loads(f.read_text())}); T.cf[KEYS.index(k), 1:] = np.cumsum(s.reindex(idx).fillna(0).to_numpy())
r = T.account(y, 20, -1, 1) * .5; r2 = T.account(y, 20, -1, 1, 2) * .5
old = pd.read_pickle(DATA / "rally_R.pkl")[60, 200, 40, 336] * .5
print("bars to", now, "| coins", len(KEYS), "| BTC Dec", round((b[last] / b[(pd.Timestamp('2026-12-01', tz='UTC') - idx[0]).days * 24] - 1) * 100, 1))
print("November, this feed", round(r["2026-11"].sum() * 100, 2), "panel", round(old["2026-11"].sum() * 100, 2), "corr", round(r["2026-11"].corr(old["2026-11"]), 2))
d = r["2026-12-01":str(now.date())]; print("DECEMBER", round(d.sum() * 100, 2), "% at 2x costs", round(r2["2026-12-01":str(now.date())].sum() * 100, 2), "| days up", (d > 0).sum(), "of", len(d))
d.to_frame("ret").to_parquet(DATA / "dec.parquet")
from stops import stopped
ys = stopped(Q.signals(60, 200, 40), .5); ys = T.slots(ys[ys.e >= 24 * 92], 20); ds = (T.account(ys, 20, -1, 1) * .5)[d.index]
print("with the 50% stop", round(ds.sum() * 100, 2)); ds.to_frame("ret").to_parquet(DATA / "dec_s.parquet")
h = T.account(y, 20, -1, 0, 0) * .5; g = T.account(y, 20, -1, 1, 0) * .5
z = y[(y.w > (pd.Timestamp("2026-12-01", tz="UTC") - idx[0]).days * 24)].copy(); z["coin"] = [KEYS[j].split(":")[1] for j in z.k]; z["t"] = idx[z.e]
z["pnl%"] = -(z.ret - (T.btc[np.minimum(z.w, last)] / T.btc[z.e] - 1)) * 2.5
print("Dec short leg", round(h["2026-12"].sum() * 100, 2), "BTC leg", round((g - h)["2026-12"].sum() * 100, 2))
print(z.sort_values("pnl%")[["coin", "t", "rank", "ret", "pnl%"]].round(2).head(8).to_string(index=False)); print("trades", len(z), "won", round((z["pnl%"] > 0).mean(), 2))
print("daily", d.mul(100).round(1).tolist())

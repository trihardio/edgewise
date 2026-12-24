"""Venue Fade on December 2026, after the test's data end: own lists, own candles. Entries 1 to 24 December, marked at the last full hour."""
import json, time, re, urllib.request, urllib.error, urllib.parse, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
import vf_sim as V
from vf_sim import *
def get(u):
    for n in range(6):
        time.sleep(.2 + 5 * n)
        try: return json.load(urllib.request.urlopen(urllib.request.Request(urllib.parse.quote(u, safe=":/?&=%"), headers={"User-Agent": "paper-research-reader", "Accept": "application/json"}), timeout=30))
        except urllib.error.HTTPError: raise
        except Exception as e: err = e                    # the line drops now and then
    raise err
UT = lambda s: pd.Timestamp(s, tz="UTC"); ms = lambda t: int(t.timestamp() * 1000)
F = pd.read_csv(R / "round19/events/data/venue_first.csv", parse_dates=["first"]); have = {(v, c) for v, c in zip(F.venue, F.coin)}
ev = [(v, c, f.normalize()) for v, c, f in F.itertuples(index=False) if f >= pd.Timestamp("2026-11-28")]
live = [("upbit", x["market"][4:]) for x in get("https://api.upbit.com/v1/market/all") if x["market"].startswith("KRW-")] + [("bithumb", x["market"][4:]) for x in get("https://api.bithumb.com/v1/market/all") if x["market"].startswith("KRW-")] + [("coinbase", x["base_currency"]) for x in get("https://api.exchange.coinbase.com/products") if x["quote_currency"] in ("USD", "USDC")]
new = sorted(set(live) - have); print("coins on the venues now that the 22 December list lacks:", new)
for v, c in new:
    try:
        if v == "coinbase": k = get(f"https://api.exchange.coinbase.com/products/{c}-USD/candles?granularity=86400"); d = min(pd.Timestamp(x[0], unit="s") for x in k) if k else None
        else: k = get(f"https://api.{v}.com/v1/candles/days?market=KRW-{c}&count=200"); d = pd.Timestamp(k[-1]["candle_date_time_utc"]).normalize() if k else None
        if d is not None and d >= pd.Timestamp("2026-11-28"): ev.append((v, c, d))
    except urllib.error.HTTPError as e: print("  no candles", v, c, e.code)
info = {x["symbol"]: x for x in get("https://fapi.binance.com/fapi/v1/exchangeInfo")["symbols"] if x["contractType"] == "PERPETUAL" and x["quoteAsset"] == "USDT"}
bs = {}
for s, x in info.items():
    if x.get("underlyingType", "COIN") == "COIN": bs.setdefault(re.sub(r"^(1000000|1000|1M)(?=[A-Z])", "", x["baseAsset"]), []).append(s)
now = pd.Timestamp.now("UTC").floor("h"); last = now.normalize()
def hours(s, a):
    k = get(f"https://fapi.binance.com/fapi/v1/klines?symbol={s}&interval=1h&startTime={ms(a)}&limit=1000"); return pd.DataFrame([[float(z) for z in (b[1], b[2], b[4], b[7])] for b in k], index=pd.to_datetime([b[0] for b in k], unit="ms", utc=True), columns=["open", "high", "close", "qv"])
rows = []; paths = {}
for v, c, f in sorted(ev, key=lambda z: z[2]):
    t = UT(f) + pd.Timedelta(days=2 if v == "bithumb" else 1)
    if not UT("2026-12-01") <= t <= last: continue
    for s in bs.get(c, []):
        age = (t - pd.Timestamp(info[s]["onboardDate"], unit="ms", tz="UTC")).days; d = hours(s, t - pd.Timedelta(hours=72)); w = d[d.index < t]
        if age < 21 or w.qv.sum() < 3e6 or t not in d.index: rows.append((v, c, str(t.date()), "skipped: age %d, $%.1fm" % (age, w.qv.sum() / 1e6))); continue
        x = d.loc[t:].reindex(pd.date_range(t, periods=721, freq="h")); fr = get(f"https://fapi.binance.com/fapi/v1/fundingRate?symbol={s}&startTime={ms(t)}&limit=1000"); fu = pd.Series({pd.Timestamp(z["fundingTime"], unit="ms", tz="UTC").round("s").floor("h"): float(z["fundingRate"]) for z in fr}, dtype=float)
        paths[len(rows)] = (np.vstack([x.open, x.high, x.close, fu.reindex(x.index).fillna(0)]).astype(float), v[0].upper(), s, t, float(w.close.iloc[-1] / w.open.iloc[0] - 1), w.qv.sum()); rows.append((v, c, str(t.date()), "short"))
V.PATH = {k: p[0] for k, p in paths.items()}; V.E = pd.DataFrame({k: dict(ven=p[1], sym=p[2], t=p[3], jump=p[4], qv=p[5]) for k, p in paths.items()}).T
mem = [S[j] for j in MEM[UT("2026-12-01")]]; Bk = pd.DataFrame({s: hours(s, UT("2026-12-01")).open for s in mem if s in info}); print("hedge coins", Bk.shape[1], "of", len(mem))
def basket(t):
    x = Bk.loc[t:]; x = x.loc[:, x.iloc[0].notna()].ffill(); v = (x / x.iloc[0]).mean(axis=1).to_numpy(); return np.concatenate([v, np.full(max(0, 721 - len(v)), v[-1])])
V.basket = basket; V.DAYS = pd.date_range(UT("2026-12-01"), last + pd.Timedelta(days=1), freq="D"); V.N = len(V.DAYS)
M, tr = V.allv(); a = M.mean(axis=1); print("entries", len(paths), "| average of 128: %+.2f%%" % (100 * float((1 + a).prod() - 1)), "| versions above zero", int(((1 + M).prod() > 1).sum()), "| range %.1f to %.1f" % tuple(100 * ((1 + M).prod() - 1).agg(["min", "max"])))
tr["p"] = tr.ret * tr["size"] / 128; print({V.E.sym[k][:-4] + " " + str(V.E.t[k].date())[5:]: round(100 * float(p), 2) for k, p in tr.groupby("k").p.sum().items()}); print([r for r in rows if r[3] != "short"][:12])
pick = json.loads((R.parents[1] / "config/round19/venue_fade.json").read_text(encoding="utf-8")); print("config:", str(pick)[:300])

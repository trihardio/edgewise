"""December 2026 (unread by the r17/r18 fits): daily bars, funding, and Nov-Dec positioning files for the top 110 coins."""
import io, json, time, urllib.error, urllib.parse, urllib.request, zipfile
from concurrent.futures import ThreadPoolExecutor
from lib import *
A, B = pd.Timestamp("2026-12-01", tz="UTC"), pd.Timestamp("2026-12-22", tz="UTC")


def get(u):
    for k in range(4):
        try:
            return json.loads(urllib.request.urlopen(u, timeout=30).read())
        except urllib.error.HTTPError as e:
            if e.code in (418, 429):
                time.sleep(30)
        except Exception:
            time.sleep(1)


info = get("https://fapi.binance.com/fapi/v1/exchangeInfo")
c = pd.read_parquet(R17 / "close.parquet"); q = pd.read_parquet(R17 / "qv.parquet")
have = [k.split(":")[1] for k in c if k.startswith("binance:")]
live = {s["symbol"] for s in info["symbols"] if s["status"] == "TRADING" and s["contractType"] == "PERPETUAL"}
print("known coins still trading", len(live & set(have)), "of alive at Nov 30", int(c.iloc[-1][[f'binance:{s}' for s in have]].notna().sum()))


def kl(s):
    r = get(f"https://fapi.binance.com/fapi/v1/klines?symbol={urllib.parse.quote(s)}&interval=1d&startTime={int(A.timestamp()*1000)}&limit=30")
    if not r:
        return None
    d = pd.DataFrame(r).astype(float); d.index = pd.to_datetime(d[0].to_numpy(), unit="ms", utc=True)
    return pd.DataFrame({"open": d[1], "high": d[2], "low": d[3], "close": d[4], "qv": d[7], "n": d[8], "taker": d[10] / d[7]})[lambda x: x.index < B]


syms = sorted(live & set(have))
with ThreadPoolExecutor(8) as ex:
    K = {s: r for s, r in zip(syms, ex.map(kl, syms)) if r is not None}
bars = pd.concat(K, names=["sym", "d"]); bars.to_parquet(HERE / "data/dec_bars.parquet"); print("bars", len(K), bars.index.get_level_values(1).max())
qq = pd.concat([q[[f"binance:{s}" for s in K]].iloc[-40:].set_axis(list(K), axis=1), bars["qv"].unstack(0)])
r = qq.rolling(30, min_periods=15).median().rank(axis=1, ascending=False).iloc[-60:]
top = list(r.columns[(r <= 110).any()]); print("coins", len(top))


def fu(s):
    time.sleep(.7)
    r = get(f"https://fapi.binance.com/fapi/v1/fundingRate?symbol={urllib.parse.quote(s)}&startTime={int((A - pd.Timedelta(days=1)).timestamp()*1000)}&limit=1000")
    return None if not r else pd.Series([float(x["fundingRate"]) for x in r], pd.to_datetime([x["fundingTime"] for x in r], unit="ms", utc=True))


with ThreadPoolExecutor(2) as ex:
    F = {s: x for s, x in zip(top, ex.map(fu, top)) if x is not None}
pd.concat(F, names=["sym", "t"]).to_frame("f").to_parquet(HERE / "data/dec_fund.parquet"); print("funding", len(F))


def met(a):
    s, d = a; e = urllib.parse.quote(s)
    u = f"https://data.binance.vision/data/futures/um/daily/metrics/{e}/{e}-metrics-{d}.zip"
    for _ in range(4):
        try:
            z = zipfile.ZipFile(io.BytesIO(urllib.request.urlopen(u, timeout=30).read())); m = pd.read_csv(z.open(z.namelist()[0]))
            m = m.sort_values("create_time")
            return dict(sym=s, d=d, oi_last=m.sum_open_interest.iloc[-1], oiv_last=m.sum_open_interest_value.iloc[-1],
                        ls_mean=pd.to_numeric(m.count_long_short_ratio, errors="coerce").mean(), tta_mean=pd.to_numeric(m.count_toptrader_long_short_ratio, errors="coerce").mean(), n=len(m))
        except urllib.error.HTTPError as x:
            if x.code == 404:
                return None
        except Exception:
            pass


with ThreadPoolExecutor(24) as ex:
    m = [x for x in ex.map(met, [(s, str(d.date())) for s in top for d in pd.date_range("2026-11-01", "2026-12-21")]) if x]
m = pd.DataFrame(m); m.to_parquet(HERE / "data/dec_metrics.parquet"); print("metrics", len(m), m.d.min(), m.d.max(), m.groupby("d").size().tail(3).to_dict())

"""December 1-21, 2026 for every known coin in the top 420: hourly perp bars, hourly premium, funding, daily spot. Public endpoints only."""
import json, time, urllib.error, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
from base import *
A, B = pd.Timestamp("2026-12-01", tz="UTC"), pd.Timestamp("2026-12-22", tz="UTC"); ms = lambda t: int(t.timestamp() * 1000)  # noqa: E731


def get(u):
    for _ in range(5):
        try:
            return json.loads(urllib.request.urlopen(u, timeout=30).read())
        except urllib.error.HTTPError as e:
            if e.code in (418, 429):
                time.sleep(45)
            elif e.code == 400:
                return None
        except Exception:
            time.sleep(1)


P = Panel(); r = P.rank.iloc[-1]; syms = [k.split(":")[1] for k in r[r <= 420].index]; q = urllib.parse.quote
def kl(u, s, cols):
    x = get(u)
    if not x: return None
    d = pd.DataFrame(x).astype(float); d.index = pd.to_datetime(d[0].to_numpy(), unit="ms", utc=True)
    return pd.DataFrame({n: d[i] for n, i in cols.items()})[lambda z: z.index < B]
F = "https://fapi.binance.com/fapi/v1/"; tail = f"&startTime={ms(A)}&endTime={ms(B) - 1}&limit=600"
jobs = {"h": lambda s: kl(f"{F}klines?symbol={q(s)}&interval=1h{tail}", s, dict(open=1, high=2, low=3, close=4, qv=7, tb=10)),
        "p": lambda s: kl(f"{F}premiumIndexKlines?symbol={q(s)}&interval=1h{tail}", s, dict(p=4)),
        "s": lambda s: next((d for n in dict.fromkeys((s, s.replace("1000000", "", 1), s.replace("1000", "", 1))) if (d := kl(f"https://data-api.binance.vision/api/v3/klines?symbol={q(n)}&interval=1d{tail}", n, dict(close=4, qv=7, n=8, tbq=10))) is not None), None)}
for k, f in jobs.items():
    with ThreadPoolExecutor(6) as ex:
        D = {s: d for s, d in zip(syms, ex.map(f, syms)) if d is not None and len(d)}
    pd.concat(D, names=["sym", "t"]).to_parquet(ME / f"data/dec_{k}.parquet"); print(k, len(D), "of", len(syms), flush=True)
def fu(s):
    time.sleep(.75); x = get(f"{F}fundingRate?symbol={q(s)}&startTime={ms(A - pd.Timedelta(hours=1))}&endTime={ms(B) + 60000}&limit=1000")
    return pd.Series([float(i["fundingRate"]) for i in x], pd.to_datetime([i["fundingTime"] for i in x], unit="ms", utc=True).round("min")) if x else None
D = {s: x for s in syms if (x := fu(s)) is not None}; pd.concat(D, names=["sym", "t"]).to_frame("f").to_parquet(ME / "data/dec_f.parquet"); print("f", len(D))

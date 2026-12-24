"""Ask the three venues again for the first daily candle of every coin behind a 2022-26 entry. One slow request each."""
import json, time, urllib.request, pandas as pd
from vf_build import D, R
E = pd.read_parquet(D / "vf_events.parquet"); E = E[(E.t >= "2022-01-01") & (E.src == "list")]
F = pd.read_csv(R / "round19/events/data/venue_first.csv", parse_dates=["first"]); F["ven"] = F.venue.str[0].str.upper(); F = F.set_index(["ven", "coin"])["first"]
def get(u): return json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "paper-research-reader", "Accept": "application/json"}), timeout=20))
bad = []; ok = 0; err = []; price = []
for r in E.itertuples():
    f = F[r.ven, r.coin].normalize()
    try:
        if r.ven == "C":
            ds = []
            for q in ("USD", "USDC"):
                try: ds += [pd.Timestamp(k[0], unit="s") for k in get(f"https://api.exchange.coinbase.com/products/{r.coin}-{q}/candles?granularity=86400&start={(f - pd.Timedelta(days=100)).date()}T00:00:00Z&end={(f + pd.Timedelta(days=3)).date()}T00:00:00Z")]
                except urllib.error.HTTPError as e:
                    if e.code != 404: raise
        else:
            host = "https://api.upbit.com" if r.ven == "U" else "https://api.bithumb.com"
            k = get(f"{host}/v1/candles/days?market=KRW-{r.coin}&to={(f + pd.Timedelta(days=3)).date()}T00:00:00Z&count=60".replace("T00:00:00Z", "T00:00:00Z" if r.ven == "U" else "T00:00:00")); ds = [pd.Timestamp(x["candle_date_time_utc"]) for x in k]
        g = min(ds).normalize() if ds else pd.NaT
        if g == f: ok += 1
        else: bad.append((r.ven, r.coin, str(f.date()), str(g)[:10]))
    except Exception as e: err.append((r.ven, r.coin, str(e)[:40]))
    time.sleep(.2)
print(len(E), "asked; same date", ok, "| different", len(bad), bad[:15], "| no answer", len(err), err[:6])

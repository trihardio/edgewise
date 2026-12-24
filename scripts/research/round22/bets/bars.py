"""Binance one-minute bars by API. bars.py perp|spot FROM(YYYY-MM-DD) SYM.."""
import sys, time, requests, pandas as pd, pathlib
D = pathlib.Path(__file__).parent / "data"; S = requests.Session(); S.headers["User-Agent"] = "paper-research-reader"
U = {"perp": ("https://fapi.binance.com/fapi/v1/klines", 1500), "spot": ("https://data-api.binance.vision/api/v3/klines", 1000)}

def bars(kind, sym, a, z=None):
    u, n = U[kind]; z = z or int(time.time() // 60 * 60000); R = []
    while a < z:
        for k in range(6):
            try:
                r = S.get(u, params=dict(symbol=sym, interval="1m", startTime=a, endTime=z - 1, limit=n), timeout=30)
                if r.status_code == 200: break
                print(sym, r.status_code, r.text[:100], flush=True)
            except requests.RequestException as e: print("retry", type(e).__name__, flush=True)
            time.sleep(3 * 2 ** k)
        j = r.json()
        if not j: break
        R += [(q[0], *map(float, q[1:5]), float(q[7]), float(q[10])) for q in j]; a = j[-1][0] + 60000; time.sleep(.35)
    x = pd.DataFrame(R, columns="time open high low close qv tb".split()); x["time"] = pd.to_datetime(x.time, unit="ms"); return x.drop_duplicates("time").set_index("time")

if __name__ == "__main__":
    kind, a = sys.argv[1], int(pd.Timestamp(sys.argv[2]).timestamp() * 1000)
    for s in sys.argv[3:]:
        x = bars(kind, s, a); x.to_parquet(D / f"{kind}_{s}.parquet"); print(kind, s, len(x), x.index[0], x.index[-1], "flat", round((x.high == x.low).mean(), 3), "missing", int((x.index[-1] - x.index[0]).total_seconds() / 60 + 1 - len(x)), flush=True)

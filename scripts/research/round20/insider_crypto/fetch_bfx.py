"""Bitfinex, public API, no key: (1) the 3-hourly leaderboard of open profit in BTCUSD (names and dollars as shown that hour),
(2) margin longs and shorts in BTC and ETH, minute history kept once an hour. Newest first, resumes. About 15 requests a minute."""
import gzip, json, sys, time, urllib.request
from pathlib import Path

import pandas as pd

D = Path(__file__).resolve().parent / "data" / "bfx"
D.mkdir(parents=True, exist_ok=True)
START = int(pd.Timestamp("2020-01-01").timestamp() * 1000)


def get(path):
    for n in range(8):
        try:
            r = urllib.request.urlopen(urllib.request.Request("https://api-pub.bitfinex.com/v2/" + path, headers={"User-Agent": "paper-research-reader", "Accept-Encoding": "gzip"}), timeout=60)
            b = r.read()
            time.sleep(3.6)
            return json.loads(gzip.decompress(b) if r.headers.get("Content-Encoding") == "gzip" else b)
        except OSError as e:
            print("retry", path[:60], e, flush=True)
            time.sleep(10 * 2 ** min(n, 4))
    raise SystemExit("gave up")


def run(name, path, slim):
    f = D / f"{name}.parquet"
    have = [pd.read_parquet(f)] if f.exists() else []
    end = int(have[0].t.min()) - 1 if have else int(time.time() * 1000)
    k = 0
    while end > START:
        r = get(f"{path}/hist?limit=10000&end={end}")
        if not r:
            break
        d = slim(r)
        lo = min(x[0] for x in r)
        full = len(r) == 10000
        if full and name.startswith("board"):
            d = d[d.t > lo]  # the oldest snapshot may be cut: read it again
            end = lo
        else:
            end = lo - 1
        have.append(d)
        k += 1
        if k % 20 == 0 or not full or end <= START:
            x = pd.concat(have).drop_duplicates()
            x.to_parquet(f.with_suffix(".part"))
            f.with_suffix(".part").rename(f)
            have = [x]
            print(name, k, len(x), pd.Timestamp(end, unit="ms"), flush=True)
        if not full:
            break


def board(r):
    return pd.DataFrame([(x[0], x[2], x[3], x[6]) for x in r], columns=["t", "user", "rank", "v"])


def hourly(r):
    d = pd.DataFrame(r, columns=["t", "v"])
    d["h"] = d.t // 3600000
    return d.sort_values("t").groupby("h").tail(1)[["t", "v"]]


run("board_btc", "rankings/plu:3h:tBTCUSD", board)
for s in ("tBTCUSD:long", "tBTCUSD:short", "tETHUSD:long", "tETHUSD:short"):
    run("pos_" + s[1:].replace(":", "_"), f"stats1/pos.size:1m:{s}", hourly)
print("done", flush=True)

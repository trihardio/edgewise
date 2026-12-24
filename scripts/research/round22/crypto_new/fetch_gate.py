"""Gate.io daily contract statistics, ALL fields (round 20 kept only some): taker sizes, liquidations, heads, open interest. One request a coin; delisted coins answer too."""
import json, sys, time, urllib.error, urllib.parse, urllib.request
sys.dont_write_bytecode = True
from base import *
O = D / "gate_all"; O.mkdir(exist_ok=True); names = sorted({f.stem for f in (RS / "round20/insider_crypto/data/gate").glob("*.parquet")} | {f.stem for f in (RS / "round21/more_venues/data/gstat").glob("*.parquet")}); print(len(names), flush=True)
for i, c in enumerate(names):
    f = O / f"{c}.parquet"
    if f.exists(): continue
    for k in range(6):
        try: r = json.load(urllib.request.urlopen(urllib.request.Request(f"https://api.gateio.ws/api/v4/futures/usdt/contract_stats?contract={urllib.parse.quote(c)}_USDT&interval=1d&limit=2000", headers={"User-Agent": "paper-research-reader"}), timeout=60)); break
        except urllib.error.HTTPError as e:
            if e.code in (400, 404): r = []; break
            time.sleep(8 * (k + 1))
        except OSError: time.sleep(8 * (k + 1))
    if r: x = pd.DataFrame(r).apply(pd.to_numeric, errors="coerce"); x["t"] = pd.to_datetime(x.time, unit="s"); x.drop(columns="time").to_parquet(f)
    time.sleep(.3)
    if i % 50 == 0: print(i, c, len(r), flush=True)
print("done", len(list(O.glob("*.parquet"))), flush=True)

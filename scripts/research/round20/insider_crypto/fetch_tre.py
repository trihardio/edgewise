"""Own-token holdings of protocol treasuries, day by day (DefiLlama, free, no key). One small file per protocol with a Binance perp."""
import gzip, json, re, sys, time, urllib.error, urllib.request
from pathlib import Path

import pandas as pd
import pyarrow.parquet as pq

H = Path(__file__).resolve().parent
sys.path.insert(0, str(H.parent))
from net import get  # noqa: E402

T = H / "data" / "tre"
T.mkdir(parents=True, exist_ok=True)
P = json.loads(Path(get("https://api.llama.fi/protocols", H / "data/llama_protocols.json", timeout=200)).read_text())
names = pq.ParquetFile(H.parents[1] / "round19/trend/data/p4_open.parquet").schema_arrow.names
perps = {re.sub(r"^1(?:000)+", "", c.split(":")[1][:-4]) for c in names if c.startswith("binance:") and c.endswith("USDT")}
L = {}
for p in P:
    if p.get("treasury") and (p.get("symbol") or "-").upper() in perps:
        L.setdefault(p["treasury"], p)  # one treasury file can serve several versions of a protocol
print(len(L), "treasuries with a perp", flush=True)
rows = []
for k, (tr, p) in enumerate(L.items()):
    f = T / f"{p['slug']}.json"
    if not f.exists():
        try:
            r = urllib.request.urlopen(urllib.request.Request(f"https://api.llama.fi/treasury/{p['slug']}", headers={"User-Agent": "paper-research-reader", "Accept-Encoding": "gzip"}), timeout=60)
            b = r.read()
            f.write_bytes(gzip.decompress(b) if r.headers.get("Content-Encoding") == "gzip" else b)
        except (OSError, urllib.error.HTTPError) as e:
            print(p["slug"], e, flush=True)
            continue
        time.sleep(0.6)
    own = json.loads(f.read_text()).get("chainTvls", {}).get("OwnTokens", {}).get("tokens", [])
    for x in own:
        q = {a.upper(): v for a, v in x["tokens"].items()}
        s = p["symbol"].upper()
        if s in q:
            rows.append((x["date"], s, p["slug"], q[s]))
R = pd.DataFrame(rows, columns=["t", "coin", "slug", "qty"])
R.to_parquet(H / "data/treasury_own.parquet")
print(len(R), R.coin.nunique(), "coins with own-token history", pd.to_datetime(R.t.min(), unit="s"), R.groupby(pd.to_datetime(R.t, unit="s").dt.year).coin.nunique().to_dict())

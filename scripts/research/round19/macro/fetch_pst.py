"""Download pysystemtrade's futures CSVs (contracts, curve, roll calendars), keep one daily row per instrument, drop the raw file."""
import io, json, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import pandas as pd
D = Path(__file__).parent / "data"
RAW = "https://raw.githubusercontent.com/pst-group/pysystemtrade/develop/"
tree = [x["path"] for x in json.load(open(D / "tree.json"))["tree"] if x["type"] == "blob"]
def get(p):
    for k in range(4):
        try: return urllib.request.urlopen(RAW + p, timeout=120).read()
        except Exception as e:
            err = e; time.sleep(2 + 3 * k)
    raise err
(D / "mult").mkdir(exist_ok=True)
for p in tree:
    if "csvconfig/" in p or "fx_prices_csv/" in p: (D / Path(p).name).write_bytes(get(p))
def one(p):
    out = D / "mult" / (Path(p).stem + ".pq")
    if out.exists(): return
    d = pd.read_csv(io.BytesIO(get(p)), index_col=0)
    d.index = pd.to_datetime(d.index, format="mixed")
    d = d.sort_index()
    # daily bar = last snapshot of the calendar day where the priced contract traded
    d = d[d["PRICE"].notna()]
    c = d[["CARRY", "FORWARD"]]
    g = d.groupby(d.index.normalize()).last()
    g["n"] = d.groupby(d.index.normalize()).size()
    g.to_parquet(out)
    return Path(p).stem
with ThreadPoolExecutor(3) as ex:
    done = list(ex.map(one, [p for p in tree if "multiple_prices_csv/" in p]))
print(len(done), len(list((D / "mult").glob("*.pq"))))

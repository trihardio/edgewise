"""Every EDGAR filing (form, filing date) of the panel's issuers up to December 2026, from the public open-edgar-sec/filing-catalog copy -> data/cat.parquet"""
import duckdb, numpy as np, pandas as pd, urllib.request, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
D = Path(__file__).parent / "data"; (D / "cat").mkdir(exist_ok=True); k = pd.DataFrame({"cik": np.load(D / "meta.npz")["ciks"]})
def get(i):
    t = D / "cat" / f"{i}.tmp"
    for n in range(5):
        try:
            u = f"https://huggingface.co/datasets/open-edgar-sec/filing-catalog/resolve/main/filing_targets/part-{i:05d}.parquet"
            t.write_bytes(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "research-client/1.0"}), timeout=90).read()); return i, t
        except Exception as e: err = e; time.sleep(5 * (n + 1))
    raise err
todo = [i for i in range(996) if not (D / "cat" / f"{i:03d}.parquet").exists()]; c = duckdb.connect(); c.execute("set threads=2; set memory_limit='700MB'"); c.register("k", k)
with ThreadPoolExecutor(4) as ex:
    for a in range(0, len(todo), 24):
        for i, t in ex.map(get, todo[a:a + 24]):
            c.execute(f"copy (select distinct source_cik cik, form, filing_date fd, accession an from read_parquet('{t}') x where x.source_cik in (select cik from k) and filing_date>='2009-06-01') to '{D}/cat/{i:03d}.parquet' (compression zstd)"); t.unlink()
        print(a, flush=True)
c.execute(f"copy (select * from '{D}/cat/*.parquet' order by cik,fd) to '{D}/cat.parquet' (compression zstd)"); print(c.execute(f"select count(*),count(distinct cik),min(fd),max(fd) from '{D}/cat.parquet'").fetchone()); print(c.execute(f"select substr(fd,1,4) y,count(*) filter (where form='EFFECT'),count(*) filter (where form='424B3'),count(*) filter (where form='4') from '{D}/cat.parquet' group by 1 order by 1").fetchall())

"""EDGAR filing index (public copy: alea-institute/kl3m-index-edgar-filings, CC-BY) for the issuers in the panel, 2009 on -> data/idx.parquet"""
import subprocess, duckdb, numpy as np, pandas as pd
from pathlib import Path
D = Path(__file__).parent / "data"; (D / "idx").mkdir(exist_ok=True); c = duckdb.connect(); c.execute("set memory_limit='1200MB'; set threads=3")
k = pd.DataFrame({"cik": [str(int(x)) for x in np.load(D / "meta.npz")["ciks"]]}); c.register("k", k)
for i in range(16):
    o = D / "idx" / f"{i:02d}.parquet"
    if o.exists(): continue
    u = f"https://huggingface.co/datasets/alea-institute/kl3m-index-edgar-filings/resolve/main/data/train-{i:05d}-of-00016.parquet"
    t = D / "idx" / "part.tmp"; subprocess.run(["curl", "-sfL", "--retry", "5", "-o", str(t), u], check=True)
    c.execute(f"copy (select lpad(x.cik,10,'0') cik, form, acceptanceDateTime acc, filingDate fd, items, size, sic, accessionNumber an from read_parquet('{t}') x join k on ltrim(x.cik,'0')=k.cik where filingDate>='2009-06-01') to '{o}' (compression zstd)"); print(i, c.execute(f"select count(*) from '{o}'").fetchone(), flush=True); t.unlink()
c.execute(f"copy (select * from '{D}/idx/*.parquet' order by cik,acc) to '{D}/idx.parquet' (compression zstd)")
print(c.execute(f"select count(*),count(distinct cik),min(fd),max(fd) from '{D}/idx.parquet'").fetchone())
print(c.execute(f"select form,count(*) n from '{D}/idx.parquet' group by 1 order by 2 desc limit 90").fetchall())
print(c.execute(f"""select median(date_diff('minute', b.kd, i.acc::timestamptz)), quantile_cont(date_diff('minute', b.kd, i.acc::timestamptz),[.05,.95]), count(*) from '{D}/idx.parquet' i join '{D}/buys.parquet' b on b.acc=i.an where b.kd>='2010-01-01'""").fetchone())

"""Earnings releases before 2026: the documents of every eighth part of the public 8-K text set (each part is a random eighth of its two years) -> data/tok/NNN.parquet, only EX-99 documents of the releases in data/releases.parquet.
get_tok.py <shard> ..."""
import fcntl, os, tempfile
import pyarrow as pa, pyarrow.compute as pc
from hf import *
O = D / "tok"; O.mkdir(exist_ok=True); want = pa.array([str(x).replace("-", "") for x in pq.read_table(D / "releases.parquet", columns=["an"])["an"].to_pylist()])
if not (D / "tokenizer.json").exists(): net.get("https://huggingface.co/alea-institute/kl3m-004-128k-cased/resolve/main/tokenizer.json", D / "tokenizer.json")
def fetch(u, f, tries=30):
    """to disk in pieces of 40 MB, the network lock of the labs is given back between pieces"""
    size = rng(u, 0, 3)[1]
    with f.open("ab") as o:
        while o.tell() < size:
            with net.LOCK.open("w") as l: fcntl.flock(l, fcntl.LOCK_EX); o.write(rng(u, o.tell(), min(o.tell() + 40_000_000, size) - 1)[0])
for i in map(int, sys.argv[1:]):
    p = O / f"{i:03d}.parquet"
    if p.exists(): continue
    f = Path(tempfile.gettempdir()) / f"kl3m_{i}.bin"; fetch(U % i, f); r = pq.ParquetFile(f); out = []; docs = 0
    for g in range(r.metadata.num_row_groups):
        h = r.read_row_group(g, columns=["accession", "document_type"]); docs += h.num_rows
        m = pc.and_(pc.is_in(pc.replace_substring(h["accession"], "-", ""), want), pc.starts_with(h["document_type"], "EX-99"))
        if pc.any(m).as_py(): out.append(r.read_row_group(g, columns=["accession", "document_type", "filing_date", "sequence", "tokens"]).filter(m))
    t = pa.concat_tables(out); q = p.with_suffix(".tmp"); pq.write_table(t, q, compression="zstd"); q.rename(p); os.remove(f); print(i, docs, "documents", t.num_rows, "kept", t["filing_date"][0], t["filing_date"][-1], time.strftime("%H:%M:%S"), flush=True)

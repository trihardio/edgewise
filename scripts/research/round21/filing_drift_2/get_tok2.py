"""Earnings releases of small companies, 2016 on, from the public 8-K text set: 112 parts, every part a random eighth of its two years. One eighth of all years after another, so whatever is on disk is a random share
of the filings. Of each part only the blocks of 1,000 documents that hold a release we need are fetched. -> data/tok/NNN.parquet"""
import fcntl, os, tempfile
import numpy as np, pyarrow as pa, pyarrow.compute as pc
from hf import *
O = D / "tok"; O.mkdir(exist_ok=True); STOP = sys.argv[1] if len(sys.argv) > 1 else "10:05"
e = np.load(D / "ev_po.npz"); ok = (e["row"] >= 0) & (e["mc"] > 4e7) & (e["mc"] < 3.7e8) & (e["px"] > 1.8) & (e["hs"] < .015); t = pq.read_table(D / "releases.parquet", columns=["an", "r", "et"]).to_pandas().set_index("r"); t = t.loc[np.unique(e["row"][ok])]; t = t[t.et >= "2015-12-20"]
want = pa.array(t.an.str.replace("-", "").tolist()); print(len(want), "releases wanted", flush=True)
def locked(u, a, z):
    with net.LOCK.open("w") as l: fcntl.flock(l, fcntl.LOCK_EX); return rng(u, a, z)[0]
for r in range(8):
    for k in (11, 9, 8, 10, 12, 13, 7):
        i = k + 14 * r; p = O / f"{i:03d}.parquet"; u = U % i
        if p.exists() or time.strftime("%H:%M") > STOP: continue
        size, m = footer(i); f = Path(tempfile.gettempdir()) / f"kl3m_{i}.sparse"; out = []; hit = 0; names = [m.row_group(0).column(q).path_in_schema for q in range(m.num_columns)]; T_ = next(q for q, n in enumerate(names) if n.startswith("tokens"))
        with f.open("wb") as o: o.truncate(size); raw = (D / f"foot/{i:03d}.bin").read_bytes()[12:]; o.seek(size - len(raw)); o.write(raw)
        off = lambda c: (c.dictionary_page_offset if c.dictionary_page_offset else c.data_page_offset)
        for g in range(m.num_row_groups):
            rg = m.row_group(g); dt = rg.column(names.index("filing_date")).statistics
            if str(dt.max) < "2015-12-20": continue
            c0, c1 = rg.column(names.index("accession")), rg.column(names.index("document_type")); a, z = off(c0), off(c1) + c1.total_compressed_size
            with f.open("r+b") as o: o.seek(a); o.write(locked(u, a, z - 1))
            h = pq.ParquetFile(f).read_row_group(g, columns=["accession", "document_type"]); w = pc.and_(pc.is_in(pc.replace_substring(h["accession"], "-", ""), want), pc.starts_with(h["document_type"], "EX-99"))
            if not pc.any(w).as_py(): continue
            c = rg.column(T_); a = off(c)
            with f.open("r+b") as o: o.seek(a); o.write(locked(u, a, a + c.total_compressed_size - 1))
            hit += 1; out.append(pq.ParquetFile(f).read_row_group(g, columns=["accession", "document_type", "filing_date", "sequence", "tokens"]).filter(w))
        os.remove(f)
        if out: x = pa.concat_tables(out); q = p.with_suffix(".tmp"); pq.write_table(x, q, compression="zstd"); q.rename(p); print(i, m.num_row_groups, "blocks", hit, "read", x.num_rows, "documents", x["filing_date"][0], x["filing_date"][-1], time.strftime("%H:%M:%S"), flush=True)
